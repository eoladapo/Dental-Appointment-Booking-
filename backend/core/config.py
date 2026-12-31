from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, Union
from pydantic import field_validator


class Settings(BaseSettings):
    """
    Application settings and configuration.
    Loads from environment variables or .env file.
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )
    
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
    OTP_EXPIRY_MINUTES: int = 5
    OTP_MAX_ATTEMPTS: int = 3
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS - can be comma-separated string or list
    BACKEND_CORS_ORIGINS: Union[str, list] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Agent API Key (for agent authentication)
    AGENT_API_KEY: Optional[str] = "agent-secret-key-change-this"
    
    # Email Configuration
    EMAIL_ENABLED: bool = False  # Set to True in production
    EMAIL_PROVIDER: str = "sendgrid"  # Options: "sendgrid", "smtp"
    
    # SendGrid (Recommended)
    SENDGRID_API_KEY: Optional[str] = None
    
    # SMTP (Alternative)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    
    # Sender Information (must be verified in email provider)
    FROM_EMAIL: str = "noreply@dental.com"
    FROM_NAME: str = "Dental Appointment System"
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


settings = Settings()
