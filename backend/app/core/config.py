"""Application settings, loaded from environment variables (or a .env file)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration. Every field can be overridden with an env variable."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Event Ticket Booking API"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "event_booking"

    jwt_secret: str = "change-me-to-a-long-random-string"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    bcrypt_rounds: int = 12

    # Comma separated lists are kept as plain strings so they are easy to set in env vars.
    admin_emails: str = ""
    cors_origins: str = "http://localhost:5173"

    @property
    def admin_email_set(self) -> frozenset[str]:
        """Normalised set of e-mails that are granted the admin role on registration."""
        return frozenset(e.strip().lower() for e in self.admin_emails.split(",") if e.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
