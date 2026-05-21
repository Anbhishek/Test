import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    """
    Application settings and environment variables.
    Pydantic will automatically look for these keys in your .env file.
    """
    # Gemini AI Configuration
    GEMINI_API_KEY: str
    
    # SMTP Configuration (Gmail)
    SMTP_EMAIL: str
    SMTP_PASSWORD: str
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 465
    
    # Project Metadata
    PROJECT_NAME: str = "AI Email Automation Agent"
    DEBUG_MODE: bool = True

    # RAG Settings
    VECTOR_DB_PATH: str = "data/faiss_index"
    EMBEDDING_MODEL: str = "models/embedding-001"

    # Tell Pydantic to read from the .env file
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# Initialize the settings object
settings = Settings()