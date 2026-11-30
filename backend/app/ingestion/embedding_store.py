
"""Embedding persistence with text and model version tracking.

Database reads, model inference, and writes use separate transaction
boundaries. Document row locks protect the final embedding upsert.
"""

import hashlib

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.ingestion.collector import NON_TEXT_SOURCES
from app.intelligence.embeddings import embed_texts, model_name
from app.models import Document, DocumentEmbedding, Source


def _text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def embed_pending(db: Session, batch_size: int = 256) -> int:
    """Embed missing or stale documents without holding DB connections during inference.

    `db` remains in the signature for compatibility with existing callers.
    Independent sessions own the short read and write transactions.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be greater than zero")

    total = 0
    current_model = model_name()
    last_id = None

    while True:
        # Phase 1: Read a bounded batch and release the connection.
        query = (
            select(
                Document.id,
                Document.normalized_text,
                DocumentEmbedding.text_hash,
                DocumentEmbedding.model,
            )
            .join(Source, Source.id == Document.source_id)
            .outerjoin(
                DocumentEmbedding,
                DocumentEmbedding.document_id == Document.id,
            )
            .where(Source.key.notin_(NON_TEXT_SOURCES))
            .order_by(Document.id)
            .limit(batch_size)
        )

        if last_id is not None:
            query = query.where(Document.id > last_id)

        with SessionLocal() as read_db:
            rows = read_db.execute(query).all()

        if not rows:
            break

        last_id = rows[-1][0]
        stale_documents = []

        for document_id, text, existing_hash, existing_model in rows:
            text = text or ""
            fingerprint = _text_hash(text)

            if (
                existing_hash != fingerprint
                or existing_model != current_model
            ):
                stale_documents.append(
                    (document_id, text, fingerprint)
                )

        if not stale_documents:
            continue

        # Phase 2: Run model inference with no database transaction open.
        vectors = embed_texts(
            [text for _, text, _ in stale_documents]
        )

        if len(vectors) != len(stale_documents):
            raise ValueError(
                "Embedding count does not match document count"
            )

        # Phase 3: Lock each document and conditionally upsert its embedding.
        # The row lock prevents its text from changing between verification
        # and the embedding write.
        with SessionLocal.begin() as write_db:
            for (document_id, text, fingerprint), vector in zip(
                stale_documents, vectors
            ):
                current_document_id = write_db.scalar(
                    select(Document.id)
                    .where(
                        Document.id == document_id,
                        Document.normalized_text == text,
                    )
                    .with_for_update()
                )

                if current_document_id is None:
                    continue

                statement = insert(DocumentEmbedding).values(
                    document_id=document_id,
                    embedding=vector.tolist(),
                    model=current_model,
                    text_hash=fingerprint,
                )

                statement = statement.on_conflict_do_update(
                    index_elements=[DocumentEmbedding.document_id],
                    set_={
                        "embedding": statement.excluded.embedding,
                        "model": statement.excluded.model,
                        "text_hash": statement.excluded.text_hash,
                    },
                )

                result = write_db.execute(statement)
                total += result.rowcount or 0

    return total
