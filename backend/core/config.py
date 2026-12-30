from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application settings and configuration.
    Loads from environment variables or .env file.
    """
    # Application
    APP_NAME: str = "Dental Appointment API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/dental_appointments"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    # Agent API Key (for agent authentication)
    AGENT_API_KEY: Optional[str] = "agent-secret-key-change-this"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
