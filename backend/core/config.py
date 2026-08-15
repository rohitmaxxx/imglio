"""Environment-driven application settings — single source of truth for env vars."""

import os


class Settings:
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "dev-jwt-secret-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.environ.get("JWT_EXPIRE_MINUTES", 60 * 24 * 7))

    # Comma-separated list. Defaults to production; override with FRONTEND_ORIGIN
    # (e.g. "http://localhost,http://localhost:3000") for local Docker dev.
    FRONTEND_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.environ.get("FRONTEND_ORIGIN", "https://pixanzo.com,https://www.pixanzo.com").split(",")
        if origin.strip()
    ]

    DATABASE_URL: str = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/pixanzo")

    SMTP_HOST: str = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.environ.get("SMTP_PORT", 587))
    SMTP_USER: str = os.environ.get("SMTP_USER")
    SMTP_PASS: str = os.environ.get("SMTP_PASS")


settings = Settings()
