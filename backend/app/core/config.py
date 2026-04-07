from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Refael"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "refael-dev-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DATABASE_URL: str = "postgresql+asyncpg://refael:refael@localhost:5432/refael"
    CORS_ORIGINS: list[str] = ["*"]  # Set to frontend domain in production
    model_config = {"env_file": ".env", "case_sensitive": True}


settings = Settings()
