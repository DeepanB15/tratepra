
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Resolve the project root (Tratepra/) regardless of the terminal's working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        extra="ignore",
    )

    # Application
    app_env: str = "development"  # development | production
    auto_create_tables: bool = True  # set False in production and use `alembic upgrade head`

    # Database
    database_url: str = "postgresql+psycopg2://tratepra:tratepra@localhost:5432/tratepra"
    db_pool_size: int = 5
    db_max_overflow: int = 5

    # LLM
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3.5:4b"
    ollama_timeout_seconds: float = 120.0

    # Embeddings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384

    # Data connectors
    youtube_api_key: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "tratepra/1.0"
    google_trends_api_key: str = ""

    # No public endpoint is documented for the alpha; set the one given with your access.
    google_trends_api_endpoint: str = ""
    google_trends_allow_fallback: bool = False

    # Security
    internal_api_token: str = "change-me"
    cors_origins: str = "http://localhost:5173"

    # Connector behaviour
    http_timeout_seconds: float = 15.0
    http_max_retries: int = 2

    # Research ranking weights R = 0.45S + 0.25K + 0.20F + 0.10Q
    rank_normalize_semantic: bool = True
    rank_w_semantic: float = 0.45
    rank_w_keyword: float = 0.25
    rank_w_freshness: float = 0.20
    rank_w_quality: float = 0.10

    # Trend score weights T = 0.30G + 0.20M + 0.15E + 0.15N + 0.10S + 0.10C
    trend_w_growth: float = 0.30
    trend_w_momentum: float = 0.20
    trend_w_engagement: float = 0.15
    trend_w_novelty: float = 0.15
    trend_w_search: float = 0.10
    trend_w_cross_source: float = 0.10
    trend_min_coverage: float = 0.50
    trend_window_days: int = 7
    trend_topic_match_threshold: float = 0.80
    lifecycle_min_abs_increase: int = 3
    trend_formula_version: str = "v1.0"
    trend_n_windows: int = 6

    # Topic identity across runs
    trend_identity_floor: float = 0.65

    # Operational activity state
    trend_stale_after_missed_runs: int = 1
    trend_inactive_after_missed_runs: int = 4
    trend_stale_after_days: float = 14.0
    trend_inactive_after_days: float = 45.0
    trend_analysis_overdue_days: float = 3.0
    trend_running_timeout_minutes: int = 60
    trend_new_topic_days: float = 14.0

    # Topic-model quality guards
    topic_broad_share: float = 0.40
    topic_name_min_coverage: float = 0.50
    topic_high_noise_share: float = 0.60

    # Lifecycle thresholds
    lifecycle_emerging_min_growth: float = 25.0
    lifecycle_growing_min_growth: float = 10.0
    lifecycle_declining_max_growth: float = -10.0
    lifecycle_min_documents: int = 5

    # Phase 2: research dossiers
    dossier_inline_execution: bool = False
    dossier_workers: int = 2
    dossier_running_timeout_minutes: int = 30
    dossier_max_evidence: int = 12
    dossier_retrieval_limit: int = 80
    dossier_article_refresh_max: int = 5
    dossier_support_overlap: float = 0.6

    # Phase 3: monitoring
    monitoring_scheduler_enabled: bool = False
    monitoring_interval_minutes: int = 360
    monitoring_tick_seconds: int = 30
    monitoring_inline_execution: bool = False
    monitoring_job_max_attempts: int = 2
    monitoring_job_retry_delay_seconds: float = 5.0
    monitoring_running_timeout_minutes: int = 120
    monitoring_collection_queries: str = ""
    monitoring_collection_max_queries: int = 8
    monitoring_collection_time_range: str = "7d"
    monitoring_min_observations: int = 2
    monitoring_min_documents: int = 8
    monitoring_min_sources: int = 2
    monitoring_min_growth_change_pp: float = 15.0
    monitoring_min_volume_change: int = 5
    monitoring_decline_pct: float = 30.0
    monitoring_spike_baseline_window: int = 5
    monitoring_spike_z: float = 3.0
    monitoring_spike_min_ratio: float = 1.5
    monitoring_critical_spike_ratio: float = 3.0
    monitoring_new_documents_min: int = 3
    monitoring_related_similarity: float = 0.75
    monitoring_emerging_min_score: float = 0.0
    monitoring_emerging_important_score: float = 70.0
    monitoring_cooldown_hours: float = 24.0
    monitoring_window_tolerance_days: float = 1.0
    monitoring_llm_explanations: bool = False

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() != "development"

    def security_problems(self) -> list[str]:
        """Configuration issues that must block startup outside development."""
        problems = []

        if self.internal_api_token in ("", "change-me") or len(self.internal_api_token) < 16:
            problems.append(
                "INTERNAL_API_TOKEN must be set to a random value of at least 16 characters"
            )

        if "*" in self.cors_origin_list:
            problems.append("CORS_ORIGINS must not contain '*'")

        return problems

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
