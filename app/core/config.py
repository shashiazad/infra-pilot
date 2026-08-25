from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "InfraPilot"
    app_version: str = "0.1.0"
    environment: str = "development"

    database_url: str = (
        "postgresql+asyncpg://infra_pilot:infra_pilot@localhost:5432/infra_pilot"
    )

    groq_api_key: SecretStr = SecretStr("")
    llm_model: str = "openai/gpt-oss-120b"
    llm_fallback_model: str = "openai/gpt-oss-20b"
    llm_structured_model: str = "openai/gpt-oss-120b"
    llm_structured_fallback_model: str = "openai/gpt-oss-20b"
    llm_timeout_seconds: float = 45.0
    llm_max_retries: int = 2

    prometheus_url: str = "http://localhost:9090"
    kubernetes_context: str = "kind-prod-demo-cluster"
    kubernetes_namespace: str = "prod-demo"
    kubernetes_host_alias: str | None = None
    kubernetes_tls_server_name: str | None = None
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
