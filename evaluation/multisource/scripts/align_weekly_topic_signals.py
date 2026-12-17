"""Join validated Trends and authorised, covered Reddit observations on topic/week keys.

Missing-source values remain null. A zero Reddit count is emitted only when a supplied
coverage table confirms that the entire subreddit/topic/week sampling frame was retrieved.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TOPICS = ["Generative AI", "AI agents", "Large language models", "Retrieval-augmented generation", "Multimodal AI"]
OUTPUT_COLUMNS = ["week_start_utc", "week_end_utc", "topic", "reddit_post_count", "reddit_comment_count",
                  "reddit_score_median", "reddit_comment_count_per_post_mean", "google_trends_relative_interest",
                  "google_news_activity_count", "reddit_coverage_complete", "trends_observed", "news_observed",
                  "source_coverage", "eligible_for_two_source_fusion"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--trends-csv", required=True)
    p.add_argument("--reddit-csv", required=True)
    p.add_argument("--reddit-coverage-csv", required=True, help="week_start_utc,topic,complete fields; complete=true certifies full retrieval")
    p.add_argument("--news-weekly-csv", help="Optional verified week_start_utc,topic,news_activity_count table")
    args = p.parse_args()
    trends = pd.read_csv(args.trends_csv, encoding="utf-8-sig")
    reddit = pd.read_csv(args.reddit_csv, encoding="utf-8-sig", keep_default_na=False)
    coverage = pd.read_csv(args.reddit_coverage_csv, encoding="utf-8-sig")
    tc = next((c for c in ("week_start", "Week", "week") if c in trends.columns), None)
    if tc is None or any(t not in trends.columns for t in TOPICS):
        p.error("Trends CSV needs a week column and each of the five exact topic columns.")
    if not {"post_id", "created_at_utc", "topic_category", "comment_count", "score"}.issubset(reddit.columns):
        p.error("Reddit input needs minimized post fields and an independently assigned topic_category.")
    if not {"week_start_utc", "topic", "complete"}.issubset(coverage.columns):
        p.error("Coverage CSV must certify completeness per week and topic.")

    trend_long = trends.melt(id_vars=[tc], value_vars=TOPICS, var_name="topic", value_name="google_trends_relative_interest")
    trend_long["week_start_utc"] = pd.to_datetime(trend_long[tc], utc=True, errors="coerce").dt.floor("D")
    trend_long["google_trends_relative_interest"] = pd.to_numeric(trend_long.google_trends_relative_interest, errors="coerce")
    trend_long = trend_long.drop(columns=[tc])
    reddit["created_at_utc"] = pd.to_datetime(reddit.created_at_utc, utc=True, errors="coerce")
    # The declared Google Trends export starts weeks on Sunday; bucket UTC Reddit
    # timestamps into the same Sunday-through-Saturday windows.
    reddit["week_start_utc"] = reddit.created_at_utc.dt.floor("D") - pd.to_timedelta((reddit.created_at_utc.dt.weekday + 1) % 7, unit="D")
    # Apply an explicit topic/week label, never infer a category from date alone.
    reddit = reddit[reddit.topic_category.isin(TOPICS)]
    reddit["score_num"] = pd.to_numeric(reddit.score, errors="coerce")
    reddit["comments_num"] = pd.to_numeric(reddit.comment_count, errors="coerce")
    reddit_agg = reddit.groupby(["week_start_utc", "topic"], as_index=False).agg(
        reddit_post_count=("post_id", "nunique"), reddit_comment_count=("comments_num", lambda x: x.sum(min_count=1)),
        reddit_score_median=("score_num", "median"), reddit_comment_count_per_post_mean=("comments_num", "mean"))
    coverage["week_start_utc"] = pd.to_datetime(coverage.week_start_utc, utc=True, errors="coerce")
    coverage["complete"] = coverage.complete.astype(str).str.lower().isin({"true", "1", "yes"})
    coverage = coverage[coverage.topic.isin(TOPICS)]
    if coverage.duplicated(["week_start_utc", "topic"]).any():
        p.error("Duplicate coverage keys found; resolve them before alignment.")
    keys = pd.concat([trend_long[["week_start_utc", "topic"]], coverage[["week_start_utc", "topic"]]], ignore_index=True).dropna().drop_duplicates()
    aligned = keys.merge(trend_long, on=["week_start_utc", "topic"], how="left", validate="one_to_one")
    aligned = aligned.merge(coverage.rename(columns={"complete": "reddit_coverage_complete"})[["week_start_utc", "topic", "reddit_coverage_complete"]], on=["week_start_utc", "topic"], how="left", validate="one_to_one")
    aligned = aligned.merge(reddit_agg, on=["week_start_utc", "topic"], how="left", validate="one_to_one")
    complete = aligned.reddit_coverage_complete.eq(True)
    aligned.loc[complete & aligned.reddit_post_count.isna(), "reddit_post_count"] = 0
    aligned.loc[complete & aligned.reddit_comment_count.isna(), "reddit_comment_count"] = 0
    if args.news_weekly_csv:
        news = pd.read_csv(args.news_weekly_csv, encoding="utf-8-sig")
        if not {"week_start_utc", "topic", "news_activity_count"}.issubset(news.columns):
            p.error("News weekly file needs verified week_start_utc, topic, and news_activity_count columns.")
        news["week_start_utc"] = pd.to_datetime(news.week_start_utc, utc=True, errors="coerce")
        aligned = aligned.merge(news, on=["week_start_utc", "topic"], how="left", validate="one_to_one")
    else:
        aligned["news_activity_count"] = pd.NA
    aligned["week_end_utc"] = aligned.week_start_utc + pd.Timedelta(days=7) - pd.Timedelta(microseconds=1)
    aligned["trends_observed"] = aligned.google_trends_relative_interest.notna()
    aligned["news_observed"] = aligned.news_activity_count.notna()
    aligned["reddit_coverage_complete"] = aligned.reddit_coverage_complete.fillna(False).astype(bool)
    aligned["source_coverage"] = aligned.apply(lambda r: ";".join(s for s, ok in [("reddit", r.reddit_coverage_complete), ("google_trends", r.trends_observed), ("google_news", r.news_observed)] if ok), axis=1)
    aligned["eligible_for_two_source_fusion"] = aligned.reddit_coverage_complete & aligned.trends_observed
    aligned = aligned.rename(columns={"news_activity_count": "google_news_activity_count"})
    aligned = aligned.reindex(columns=OUTPUT_COLUMNS).sort_values(["week_start_utc", "topic"])
    out = ROOT / "evaluation/multisource/outputs/aligned_weekly_topic_signals.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    aligned.to_csv(out, index=False, encoding="utf-8-sig")
    print({"aligned_topic_week_rows": len(aligned), "two_source_eligible": int(aligned.eligible_for_two_source_fusion.sum()), "path": out.relative_to(ROOT).as_posix()})


if __name__ == "__main__":
    main()
