
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Twiggy Genie API"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = "sqlite:///./twiggy_genie.db"
    SECRET_KEY: str = "change-this-secret-key"

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
