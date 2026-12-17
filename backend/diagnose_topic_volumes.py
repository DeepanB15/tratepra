
from datetime import datetime, timezone

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.services.trend_run_service import recompute
from app.intelligence.run_key import analysis_anchor
from app.intelligence.growth import growth_pct
from app.intelligence.momentum import momentum

settings = get_settings()
anchor = analysis_anchor(datetime.now(timezone.utc))

print("Analysis anchor:", anchor)
print("Window days:", settings.trend_window_days)
print("Number of windows:", settings.trend_n_windows)

with SessionLocal() as db:
    result = recompute(db, dry_run=True)

print("\nRun status:", result["status"])
print("Eligible documents:", result["documents"])
print("Topics:", result["topics"])

for i, topic in enumerate(result.get("topic_details", []), 1):
    volumes = topic["volumes"]

    growth = (
        growth_pct(volumes[-1], volumes[-2])
        if len(volumes) >= 2
        else None
    )
    mom = momentum(volumes)

    print(f"\n--- Topic {i}: {topic['name']} ---")
    print("Topic size:", topic["size"])
    print("Weekly volumes:", volumes)
    print("Latest growth:", growth)
    print("Momentum:", mom)
    print("Available signals:", topic["available_signals"])
    print("Missing signals:", topic["missing_signals"])
    print("Score coverage:", topic["score_coverage"])
    print("Score withheld:", topic["score_withheld"])
