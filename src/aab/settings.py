"""Runtime settings. Secrets come only from the environment or a local, gitignored .env file."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # `GEMINI_API_KEY=` copied from .env.example counts as unset
        extra="ignore",
    )

    gemini_api_key: SecretStr | None = None
    hf_token: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
