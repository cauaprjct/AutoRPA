"""
Application settings and configuration management using Pydantic Settings.
Validates environment variables and provides type-safe access to configuration.
"""

from typing import List, Optional
from pydantic import Field, field_validator, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    All settings are validated using Pydantic.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Database Configuration
    database_url: PostgresDsn = Field(
        ...,
        description="PostgreSQL database URL with asyncpg driver"
    )
    
    # Redis Configuration (optional — disabled if not configured)
    redis_url: Optional[str] = Field(
        default=None,
        description="Redis connection URL (optional, leave empty to disable)"
    )
    redis_enabled: bool = Field(
        default=False,
        description="Enable Redis for caching and job queue"
    )
    
    # JWT Configuration
    jwt_secret: str = Field(
        ...,
        min_length=32,
        description="Secret key for JWT token signing (min 32 characters)"
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="Algorithm for JWT token signing"
    )
    jwt_access_token_expire_minutes: int = Field(
        default=15,
        ge=1,
        le=1440,
        description="Access token expiration time in minutes"
    )
    jwt_refresh_token_expire_days: int = Field(
        default=7,
        ge=1,
        le=30,
        description="Refresh token expiration time in days"
    )
    
    # Application URLs
    frontend_url: str = Field(
        ...,
        description="Frontend application URL"
    )
    backend_url: str = Field(
        ...,
        description="Backend API URL"
    )
    
    # CORS Configuration
    cors_origins: str = Field(
        default="http://localhost:3000",
        description="Comma-separated list of allowed CORS origins"
    )
    
    # Environment
    environment: str = Field(
        default="development",
        description="Application environment (development, staging, production)"
    )
    
    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    
    # Password Hashing
    bcrypt_salt_rounds: int = Field(
        default=12,
        ge=10,
        le=15,
        description="Number of bcrypt salt rounds for password hashing"
    )
    
    # File Upload
    max_upload_size_mb: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum file upload size in megabytes"
    )
    upload_dir: str = Field(
        default="./uploads",
        description="Directory for uploaded files"
    )
    
    # Execution Engine
    max_concurrent_executions: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of concurrent workflow executions per tenant"
    )
    execution_timeout_seconds: int = Field(
        default=300,
        ge=30,
        le=3600,
        description="Maximum execution time for a workflow in seconds"
    )
    
    # LLM Configuration (Optional)
    llm_provider: Optional[str] = Field(
        default=None,
        description="LLM provider (openai, anthropic, google)"
    )
    llm_api_key: Optional[str] = Field(
        default=None,
        description="API key for LLM provider"
    )
    llm_model: Optional[str] = Field(
        default="gpt-4-vision-preview",
        description="LLM model to use"
    )
    llm_timeout_seconds: int = Field(
        default=30,
        ge=5,
        le=120,
        description="Timeout for LLM API calls in seconds"
    )
    
    # WhatsApp/Twilio Configuration (Optional)
    twilio_account_sid: Optional[str] = Field(
        default=None,
        description="Twilio Account SID"
    )
    twilio_auth_token: Optional[str] = Field(
        default=None,
        description="Twilio Auth Token"
    )
    twilio_whatsapp_number: Optional[str] = Field(
        default=None,
        description="Twilio WhatsApp Number (format: whatsapp:+14155238886)"
    )
    whatsapp_webhook_url: Optional[str] = Field(
        default=None,
        description="WhatsApp Webhook URL for incoming messages"
    )
    
    @property
    def whatsapp_enabled(self) -> bool:
        """Check if WhatsApp integration is enabled."""
        return bool(
            self.twilio_account_sid 
            and self.twilio_auth_token 
            and self.twilio_whatsapp_number
        )
    
    # Playwright Configuration
    playwright_headless: bool = Field(
        default=True,
        description="Run Playwright in headless mode"
    )
    playwright_timeout_ms: int = Field(
        default=30000,
        ge=5000,
        le=120000,
        description="Playwright default timeout in milliseconds"
    )
    
    @field_validator("cors_origins")
    @classmethod
    def parse_cors_origins(cls, v: str) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in v.split(",") if origin.strip()]
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is one of the allowed values."""
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in allowed_levels:
            raise ValueError(f"log_level must be one of {allowed_levels}")
        return v_upper
    
    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment is one of the allowed values."""
        allowed_envs = ["development", "staging", "production"]
        v_lower = v.lower()
        if v_lower not in allowed_envs:
            raise ValueError(f"environment must be one of {allowed_envs}")
        return v_lower
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"
    
    @property
    def max_upload_size_bytes(self) -> int:
        """Get maximum upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Dependency injection function for FastAPI.
    Returns the global settings instance.
    """
    return settings
