
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock
import uuid

import numpy as np
import pytest
from sqlalchemy.dialects import postgresql

from app.ingestion import embedding_store


def make_row(text="Original document text", existing_hash=None,
             existing_model="test-model"):
    return (
        uuid.uuid4(),
        text,
        existing_hash,
        existing_model if existing_hash else None,
    )


def make_session_factory(monkeypatch, rows, model="test-model",
                         document_exists=True):
    read_calls = []
    write_calls = []
    upserts = []
    locked_texts = []

    read_session = MagicMock()
    read_session.execute.return_value.all.side_effect = [
        rows,
        [],
    ]

    write_session = MagicMock()

    def write_execute(statement):
        compiled = statement.compile(
            dialect=postgresql.dialect()
        )
        sql = str(compiled).upper()

        if "INSERT INTO DOCUMENT_EMBEDDINGS" in sql:
            upserts.append((statement, compiled, sql))
            result = MagicMock()
            result.rowcount = 1
            return result

        locked_texts.append(compiled.params)
        result = MagicMock()
        result.scalar.return_value = (
            rows[0][0] if document_exists else None
        )
        return result

    write_session.execute.side_effect = write_execute
    write_session.scalar.return_value = (
        rows[0][0] if document_exists and rows else None
    )

    @contextmanager
    def read_context():
        read_calls.append(True)
        yield read_session

    @contextmanager
    def write_context():
        write_calls.append(True)
        yield write_session

    class SessionFactory:
        def __call__(self):
            return read_context()

        def begin(self):
            return write_context()

    monkeypatch.setattr(
        embedding_store, "SessionLocal", SessionFactory()
    )
    monkeypatch.setattr(
        embedding_store, "model_name", lambda: model
    )
    monkeypatch.setattr(
        embedding_store,
        "embed_texts",
        lambda texts: np.array(
            [[0.4, 0.5, 0.6] for _ in texts]
        ),
    )

    return {
        "read_calls": read_calls,
        "write_calls": write_calls,
        "read_session": read_session,
        "write_session": write_session,
        "upserts": upserts,
        "locked_texts": locked_texts,
    }


def test_text_hash_is_deterministic():
    assert (
        embedding_store._text_hash("hello")
        == embedding_store._text_hash("hello")
    )
    assert (
        embedding_store._text_hash("hello")
        != embedding_store._text_hash("world")
    )


def test_new_document_gets_embedding(monkeypatch):
    row = make_row()
    mocks = make_session_factory(monkeypatch, [row])

    count = embedding_store.embed_pending(MagicMock())

    assert count == 1
    assert len(mocks["upserts"]) == 1
    assert len(mocks["read_calls"]) == 2
    assert len(mocks["write_calls"]) == 1


def test_unchanged_document_is_skipped(monkeypatch):
    text = "Original document text"
    fingerprint = embedding_store._text_hash(text)
    row = make_row(text, fingerprint)

    mocks = make_session_factory(monkeypatch, [row])

    count = embedding_store.embed_pending(MagicMock())

    assert count == 0
    assert mocks["upserts"] == []
    assert mocks["write_calls"] == []


def test_changed_text_refreshes_embedding(monkeypatch):
    text = "Updated document text"
    old_hash = embedding_store._text_hash(
        "Original document text"
    )
    row = make_row(text, old_hash)

    mocks = make_session_factory(monkeypatch, [row])

    count = embedding_store.embed_pending(MagicMock())

    assert count == 1
    assert len(mocks["upserts"]) == 1


def test_changed_model_refreshes_embedding(monkeypatch):
    text = "Original document text"
    fingerprint = embedding_store._text_hash(text)
    row = make_row(
        text,
        fingerprint,
        existing_model="old-model",
    )

    mocks = make_session_factory(
        monkeypatch,
        [row],
        model="new-model",
    )

    count = embedding_store.embed_pending(MagicMock())

    assert count == 1
    assert len(mocks["upserts"]) == 1


def test_invalid_batch_size():
    with pytest.raises(ValueError):
        embedding_store.embed_pending(
            MagicMock(),
            batch_size=0,
        )


def test_changed_document_is_not_upserted(monkeypatch):
    row = make_row()
    mocks = make_session_factory(
        monkeypatch,
        [row],
        document_exists=False,
    )

    count = embedding_store.embed_pending(MagicMock())

    assert count == 0
    assert mocks["upserts"] == []
    assert len(mocks["write_calls"]) == 1


def test_upsert_uses_postgresql_conflict_handling(monkeypatch):
    row = make_row()
    mocks = make_session_factory(monkeypatch, [row])

    embedding_store.embed_pending(MagicMock())

    assert len(mocks["upserts"]) == 1
    _, _, sql = mocks["upserts"][0]
    assert "ON CONFLICT" in sql
    assert "DO UPDATE" in sql
