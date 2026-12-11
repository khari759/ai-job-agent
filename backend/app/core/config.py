
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "AI Job Hunting Agent"

    APP_ENV: str = "development"

    DEBUG: bool = True

    DATABASE_URL: str

    GEMINI_API_KEY: str = ""

    GEMINI_MODEL: str = "gemini-2.5-flash-lite"
    
    REDIS_URL: str = "redis://localhost:6379/0"

    CELERY_BROKER_URL: str = "redis://localhost:6379/0"

    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    
    GREENHOUSE_BOARDS: str = ""
    LEVER_SITES: str = ""
    ASHBY_BOARDS: str = ""
    COMPANY_NAMES_JSON: str = "{}"


settings = Settings()
