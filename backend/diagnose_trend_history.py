
from sqlalchemy import select, func
from app.core.database import SessionLocal
from app.models.entities import (
    Topic, TrendObservation, Document, Source
)

with SessionLocal() as db:
    print("\n=== TOPIC HISTORY ===")
    print("Total topics:", db.scalar(select(func.count()).select_from(Topic)))
    print(
        "Topics with embeddings:",
        db.scalar(
            select(func.count()).select_from(Topic)
            .where(Topic.embedding.is_not(None))
        )
    )

    print("\n=== TREND OBSERVATIONS ===")
    print(
        "Total observations:",
        db.scalar(select(func.count()).select_from(TrendObservation))
    )

    observations = db.execute(
        select(
            TrendObservation.window_end,
            TrendObservation.document_volume,
            TrendObservation.growth,
            TrendObservation.momentum,
            TrendObservation.trend_score,
            TrendObservation.coverage,
        ).order_by(TrendObservation.window_end.desc()).limit(10)
    ).all()

    for row in observations:
        print(row)

    print("\n=== SOURCE DISTRIBUTION ===")
    sources = db.execute(
        select(Source.key, func.count(Document.id))
        .join(Document, Document.source_id == Source.id)
        .group_by(Source.key)
    ).all()

    for row in sources:
        print(row)

    print("\n=== GOOGLE TRENDS RECORDS ===")
    trends = db.execute(
        select(func.count())
        .select_from(Document)
        .join(Source, Document.source_id == Source.id)
        .where(Source.key == "google_trends")
    ).scalar()

    print("Google Trends documents:", trends)
