"""Application configuration.

Settings are loaded from environment variables (and an optional `.env`
file) using pydantic-settings. Import `get_settings()` anywhere a
configuration value is needed; it is cached so the environment is only
parsed once per process.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings.

    Every field has a sane default so the app can run without a `.env`
    file, but production deployments should set these explicitly.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application identity
    app_name: str = "Atlas"
    app_env: str = "development"
    app_version: str = "0.1.0"
    app_debug: bool = True

    # Logging
    log_level: str = "INFO"

    # API server
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # CORS
    cors_origins: str = "*"

    @property
    def cors_origins_list(self) -> list[str]:
        """Return CORS origins as a list.

        `*` means "allow all origins". Otherwise the value is treated as
        a comma-separated list, e.g. "http://localhost:3000,https://app.example.com".
        """
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() in {"prod", "production"}


@lru_cache
def get_settings() -> Settings:
    """Return the cached application settings instance."""
    return Settings()
