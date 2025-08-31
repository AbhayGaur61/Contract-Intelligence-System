# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Contract Intelligence"
    API_V1_STR: str = "/api/v1"
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "contracts_db"
    MONGO_COLLECTION: str = "contracts"
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"
        extra = "ignore"  # avoids errors if extra vars exist


settings = Settings()