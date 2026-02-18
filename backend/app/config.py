from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str | None = None
    gemini_api_key: str | None = None
    mistral_api_key: str | None = None
    deepseek_api_key: str | None = None

    openai_model: str = "gpt-4o-mini"
    gemini_model: str = "gemini-1.5-flash"
    mistral_model: str = "mistral-small-latest"
    deepseek_model: str = "deepseek-chat"

    request_timeout_seconds: int = 25
    max_concurrent_requests: int = 3
    max_retries: int = 2

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
