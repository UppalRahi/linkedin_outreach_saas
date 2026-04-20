from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env.local", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    linkedin_provider_base_url: str | None = None
    linkedin_provider_api_key: str | None = None
    campaign_db_api_base_url: str | None = None
    campaign_db_api_key: str | None = None


def get_settings() -> Settings:
    return Settings()
