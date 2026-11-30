
from contextlib import contextmanager

import numpy as np
import pytest
from sqlalchemy import func, select

from app.ingestion import embedding_store
from app.models import Document, DocumentEmbedding, Source


MODEL_NAME = "integration-test-model"


@pytest.fixture
def embedding_model(monkeypatch):
    """Use deterministic vectors without loading a real embedding model."""
    monkeypatch.setattr(
        embedding_store, "model_name", lambda: MODEL_NAME
    )

    def fake_embed_texts(texts):
        return np.array(
            [
                np.full(384, (index + 1) / 384, dtype=np.float32)
                for index, _ in enumerate(texts)
            ]
        )

    monkeypatch.setattr(
        embedding_store, "embed_texts", fake_embed_texts
    )


@pytest.fixture
def make_document(db):
    """Create a document associated with an existing source."""
    sources = {
        source.key: source
        for source in db.scalars(select(Source)).all()
    }

    def create(text, source_key="google_news"):
        source = sources[source_key]
        document = Document(
            source_id=source.id,
            external_id=f"test-{Document.__tablename__}-{text}-{id(text)}",
            title="Integration test document",
            normalized_text=text,
            content_hash="test-content-hash",
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    return create


def embedding_count(db):
    return db.scalar(
        select(func.count()).select_from(DocumentEmbedding)
    )


def test_new_document_gets_embedding(db, embedding_model, make_document):
    document = make_document("A new research document")

    count = embedding_store.embed_pending(db)

    db.expire_all()
    saved = db.get(DocumentEmbedding, document.id)

    assert count == 1
    assert saved is not None
    assert saved.model == MODEL_NAME
    assert saved.text_hash == embedding_store._text_hash(
        document.normalized_text
    )
    assert len(saved.embedding) == 384


def test_unchanged_document_is_skipped(
    db, embedding_model, make_document
):
    document = make_document("An unchanged research document")

    first_count = embedding_store.embed_pending(db)
    second_count = embedding_store.embed_pending(db)

    assert first_count == 1
    assert second_count == 0
    assert embedding_count(db) == 1


def test_changed_text_refreshes_embedding(
    db, embedding_model, make_document
):
    document = make_document("Original research text")
    embedding_store.embed_pending(db)

    document.normalized_text = "Updated research text"
    db.commit()

    count = embedding_store.embed_pending(db)

    db.expire_all()
    saved = db.get(DocumentEmbedding, document.id)

    assert count == 1
    assert saved.text_hash == embedding_store._text_hash(
        "Updated research text"
    )


def test_changed_model_refreshes_embedding(
    db, embedding_model, make_document, monkeypatch
):
    document = make_document("Research text for model refresh")
    embedding_store.embed_pending(db)

    monkeypatch.setattr(
        embedding_store, "model_name", lambda: "second-test-model"
    )

    count = embedding_store.embed_pending(db)

    db.expire_all()
    saved = db.get(DocumentEmbedding, document.id)

    assert count == 1
    assert saved.model == "second-test-model"



def test_document_changed_during_inference_is_not_upserted(
    db, embedding_model, make_document, monkeypatch
):
    from sqlalchemy.orm import sessionmaker

    document = make_document("Text before inference")
    independent_session = sessionmaker(bind=db.get_bind())

    def change_text_during_inference(texts):
        with independent_session.begin() as concurrent_db:
            current = concurrent_db.get(Document, document.id)
            current.normalized_text = "Text changed during inference"

        return np.ones((len(texts), 384), dtype=np.float32)

    monkeypatch.setattr(
        embedding_store, "embed_texts", change_text_during_inference
    )

    count = embedding_store.embed_pending(db)

    db.expire_all()
    saved = db.get(DocumentEmbedding, document.id)

    assert count == 0
    assert saved is None



def test_non_text_source_is_excluded(
    db, embedding_model, make_document, monkeypatch
):
    from app.ingestion.collector import NON_TEXT_SOURCES

    if not NON_TEXT_SOURCES:
        pytest.skip("No non-text sources are configured")

    source_key = next(iter(NON_TEXT_SOURCES))
    if source_key not in {s.key for s in db.scalars(select(Source)).all()}:
        db.add(
            Source(
                key=source_key,
                name=source_key,
                quality_weight=70.0,
            )
        )
        db.commit()

    document = make_document(
        "This document should not be embedded",
        source_key=source_key,
    )

    count = embedding_store.embed_pending(db)

    assert count == 0
    assert db.get(DocumentEmbedding, document.id) is None


def test_invalid_embedding_count_writes_nothing(
    db, embedding_model, make_document, monkeypatch
):
    document = make_document("Document with invalid vector count")

    monkeypatch.setattr(
        embedding_store,
        "embed_texts",
        lambda texts: np.empty((0, 384), dtype=np.float32),
    )

    with pytest.raises(
        ValueError, match="Embedding count does not match"
    ):
        embedding_store.embed_pending(db)

    assert db.get(DocumentEmbedding, document.id) is None



def test_database_write_failure_rolls_back_batch(
    db, embedding_model, make_document, monkeypatch
):
    first = make_document("First document in batch")
    second = make_document("Second document in batch")

    real_factory = embedding_store.SessionLocal

    class FailingSessionFactory:
        def __call__(self):
            return real_factory()

        @contextmanager
        def begin(self):
            with real_factory.begin() as write_db:
                original_execute = write_db.execute
                calls = 0

                def failing_execute(statement, *args, **kwargs):
                    nonlocal calls

                    sql = str(
                        statement.compile(
                            dialect=write_db.bind.dialect
                        )
                    ).lower()

                    if "insert into document_embeddings" in sql:
                        calls += 1

                        if calls == 2:
                            raise RuntimeError(
                                "simulated database failure"
                            )

                    return original_execute(
                        statement, *args, **kwargs
                    )

                write_db.execute = failing_execute
                yield write_db

    monkeypatch.setattr(
        embedding_store,
        "SessionLocal",
        FailingSessionFactory(),
    )

    with pytest.raises(
        RuntimeError,
        match="simulated database failure",
    ):
        embedding_store.embed_pending(db, batch_size=10)

    db.expire_all()

    assert db.get(DocumentEmbedding, first.id) is None
    assert db.get(DocumentEmbedding, second.id) is None

def test_multiple_batches_are_processed(
    db, embedding_model, make_document
):
    documents = [
        make_document(f"Batch document {index}")
        for index in range(3)
    ]

    count = embedding_store.embed_pending(db, batch_size=2)

    assert count == 3
    assert embedding_count(db) == 3


def test_repeated_execution_is_idempotent(
    db, embedding_model, make_document
):
    document = make_document("Idempotency verification document")

    first = embedding_store.embed_pending(db)
    second = embedding_store.embed_pending(db)

    assert first == 1
    assert second == 0
    assert embedding_count(db) == 1
