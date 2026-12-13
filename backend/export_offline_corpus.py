import os
import csv
import json
import numpy as np
from app.core.database import SessionLocal
from app.models import Document, DocumentEmbedding, Source

OUT = "evaluation_data"
os.makedirs(OUT, exist_ok=True)

db = SessionLocal()

try:
    documents = db.query(Document).order_by(Document.published_at.asc()).all()
    embeddings = db.query(DocumentEmbedding).all()
    sources = {s.id: s.key for s in db.query(Source).all()}

    embedding_map = {e.document_id: e for e in embeddings}

    rows = []
    vectors = []
    missing_embeddings = []

    for doc in documents:
        emb = embedding_map.get(doc.id)
        if emb is None or emb.embedding is None:
            missing_embeddings.append(str(doc.id))
            continue

        vector = np.asarray(emb.embedding, dtype=np.float32).reshape(-1)

        rows.append({
            "document_id": str(doc.id),
            "source": sources.get(doc.source_id, "unknown"),
            "title": doc.title or "",
            "description": doc.description or "",
            "normalized_text": doc.normalized_text or "",
            "published_at": doc.published_at.isoformat() if doc.published_at else "",
            "collected_at": doc.collected_at.isoformat() if doc.collected_at else "",
            "article_status": doc.article_status or "",
            "article_method": doc.article_method or "",
            "content_hash": doc.content_hash or "",
            "embedding_model": emb.model or "",
            "embedding_text_hash": emb.text_hash or "",
            "url": doc.url or ""
        })
        vectors.append(vector)

    if vectors:
        dimensions = {len(v) for v in vectors}
        if len(dimensions) != 1:
            raise ValueError(f"Inconsistent embedding dimensions: {dimensions}")
        matrix = np.stack(vectors)
    else:
        matrix = np.empty((0, 0), dtype=np.float32)

    csv_path = os.path.join(OUT, "corpus.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        if rows:
            writer.writeheader()
            writer.writerows(rows)

    np.savez_compressed(
        os.path.join(OUT, "embeddings.npz"),
        document_ids=np.array([r["document_id"] for r in rows]),
        embeddings=matrix
    )

    report = {
        "database_documents": len(documents),
        "exported_documents": len(rows),
        "exported_embeddings": len(vectors),
        "missing_embeddings": missing_embeddings,
        "embedding_dimensions": int(matrix.shape[1]) if matrix.ndim == 2 and matrix.shape[0] else None,
        "embedding_models": sorted(set(r["embedding_model"] for r in rows)),
        "sources": sorted(set(r["source"] for r in rows)),
        "article_statuses": sorted(set(r["article_status"] for r in rows)),
        "date_min": min((r["published_at"] for r in rows if r["published_at"]), default=None),
        "date_max": max((r["published_at"] for r in rows if r["published_at"]), default=None)
    }

    with open(os.path.join(OUT, "export_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    print("\nExport location:", os.path.abspath(OUT))

finally:
    db.close()
