"""
Application configuration.
Reads from environment variables (see .env.example).
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Ignition Auth Kit"
    SECRET_KEY: str = "CHANGE-THIS-TO-A-RANDOM-SECRET-IN-PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    DATABASE_URL: str = "sqlite:///./ignition.db"

    class Config:
        env_file = ".env"


settings = Settings()
