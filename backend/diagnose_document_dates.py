
from sqlalchemy import text
from app.core.database import SessionLocal

query = text("""
SELECT
    DATE_TRUNC('week', d.published_at) AS week_start,
    COUNT(*) AS document_count,
    MIN(d.published_at) AS earliest,
    MAX(d.published_at) AS latest,
    COUNT(*) FILTER (
        WHERE d.collected_at IS NOT NULL
    ) AS collected_count
FROM documents d
JOIN sources s ON s.id = d.source_id
JOIN document_embeddings e ON e.document_id = d.id
WHERE s.key = 'google_news'
  AND d.published_at IS NOT NULL
GROUP BY DATE_TRUNC('week', d.published_at)
ORDER BY week_start;
""")

summary_query = text("""
SELECT
    COUNT(*) AS total_documents,
    MIN(d.published_at) AS oldest_published,
    MAX(d.published_at) AS latest_published,
    MAX(d.collected_at) AS latest_collected,
    COUNT(*) FILTER (
        WHERE d.published_at IS NULL
    ) AS undated_documents,
    COUNT(*) FILTER (
        WHERE e.document_id IS NULL
    ) AS documents_without_embeddings
FROM documents d
JOIN sources s ON s.id = d.source_id
LEFT JOIN document_embeddings e ON e.document_id = d.id
WHERE s.key = 'google_news';
""")

with SessionLocal() as db:
    print("\n=== WEEKLY DOCUMENT DISTRIBUTION ===")
    for row in db.execute(query):
        print(row)

    print("\n=== OVERALL DOCUMENT SUMMARY ===")
    print(db.execute(summary_query).fetchone())
