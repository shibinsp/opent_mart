"""
Application configuration using Pydantic Settings.
"""
from typing import List, Optional

from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings."""
    
    # App Settings
    APP_NAME: str = Field(default="Opent Marketplace", description="Application name")
    DEBUG: bool = Field(default=False, description="Debug mode")
    ENVIRONMENT: str = Field(default="development", description="Environment (development/staging/production)")
    SECRET_KEY: str = Field(..., description="Secret key for JWT and encryption")
    
    # Database Settings
    DATABASE_URL: str = Field(..., description="Async PostgreSQL database URL")
    DATABASE_URL_SYNC: str = Field(..., description="Sync PostgreSQL database URL for migrations")
    
    # JWT Settings
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Access token expiry in minutes")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiry in days")
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = Field(default=["http://localhost:3000"], description="List of allowed origins")
    
    # AWS S3 Settings (Optional)
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None, description="AWS Access Key ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None, description="AWS Secret Access Key")
    AWS_BUCKET_NAME: Optional[str] = Field(default=None, description="AWS S3 Bucket Name")
    AWS_REGION: str = Field(default="us-east-1", description="AWS Region")
    
    # Redis Settings (Optional)
    REDIS_URL: Optional[str] = Field(default=None, description="Redis connection URL")
    
    # SMS Settings (Optional)
    SMS_API_KEY: Optional[str] = Field(default=None, description="SMS API Key")
    SMS_API_SECRET: Optional[str] = Field(default=None, description="SMS API Secret")
    
    # Email Settings (Optional)
    SMTP_HOST: Optional[str] = Field(default=None, description="SMTP Host")
    SMTP_PORT: int = Field(default=587, description="SMTP Port")
    SMTP_USER: Optional[str] = Field(default=None, description="SMTP Username")
    SMTP_PASSWORD: Optional[str] = Field(default=None, description="SMTP Password")
    FROM_EMAIL: str = Field(default="noreply@opent.com", description="From email address")
    
    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_allowed_origins(cls, v):
        """Parse origins into a list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Get allowed origins as a list."""
        return self.ALLOWED_ORIGINS
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
