from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Postgres settings
    postgres_host: str = "localhost"
    postgres_port: int = 5433
    postgres_db: str = "deals_db"
    postgres_user: str = "deals_user"
    postgres_password: str = "deals_pass"

    # Phoenix Telemetry settings
    phoenix_host: str = "localhost"
    phoenix_port: int = 4317
    phoenix_ui_port: int = 6006

    # Cross-encoder reranker settings
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Entity grounding thresholds
    reranker_confidence_threshold: float = 0.35
    trigram_similarity_threshold: float = 0.3
    candidate_limit: int = 10

    @property
    def postgres_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def phoenix_url(self) -> str:
        return f"http://{self.phoenix_host}:{self.phoenix_port}"

    @property
    def phoenix_ui_url(self) -> str:
        return f"http://{self.phoenix_host}:{self.phoenix_ui_port}"


settings = Settings()
