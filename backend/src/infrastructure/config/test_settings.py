"""
Test script to verify environment variable configuration.
Run this to ensure all settings are loaded correctly.
"""

from .settings import settings


def test_settings():
    """Test that all required settings are loaded and valid."""
    print("🔍 Testing environment variable configuration...\n")
    
    # Database
    print(f"✅ DATABASE_URL: {settings.database_url}")
    print(f"✅ REDIS_URL: {settings.redis_url}")
    
    # JWT
    print(f"✅ JWT_SECRET: {'*' * len(settings.jwt_secret)} (length: {len(settings.jwt_secret)})")
    print(f"✅ JWT_ALGORITHM: {settings.jwt_algorithm}")
    print(f"✅ JWT_ACCESS_TOKEN_EXPIRE_MINUTES: {settings.jwt_access_token_expire_minutes}")
    print(f"✅ JWT_REFRESH_TOKEN_EXPIRE_DAYS: {settings.jwt_refresh_token_expire_days}")
    
    # URLs
    print(f"✅ FRONTEND_URL: {settings.frontend_url}")
    print(f"✅ BACKEND_URL: {settings.backend_url}")
    print(f"✅ CORS_ORIGINS: {settings.cors_origins}")
    
    # Environment
    print(f"✅ ENVIRONMENT: {settings.environment}")
    print(f"✅ LOG_LEVEL: {settings.log_level}")
    print(f"✅ Is Development: {settings.is_development}")
    print(f"✅ Is Production: {settings.is_production}")
    
    # Security
    print(f"✅ BCRYPT_SALT_ROUNDS: {settings.bcrypt_salt_rounds}")
    
    # File Upload
    print(f"✅ MAX_UPLOAD_SIZE_MB: {settings.max_upload_size_mb}")
    print(f"✅ MAX_UPLOAD_SIZE_BYTES: {settings.max_upload_size_bytes}")
    print(f"✅ UPLOAD_DIR: {settings.upload_dir}")
    
    # Execution
    print(f"✅ MAX_CONCURRENT_EXECUTIONS: {settings.max_concurrent_executions}")
    print(f"✅ EXECUTION_TIMEOUT_SECONDS: {settings.execution_timeout_seconds}")
    
    # Optional: LLM
    if settings.llm_api_key:
        print(f"✅ LLM_PROVIDER: {settings.llm_provider}")
        print(f"✅ LLM_API_KEY: {'*' * 20}")
        print(f"✅ LLM_MODEL: {settings.llm_model}")
        print(f"✅ LLM_TIMEOUT_SECONDS: {settings.llm_timeout_seconds}")
    else:
        print("ℹ️  LLM configuration not set (optional)")
    
    # Optional: WhatsApp
    if settings.whatsapp_api_token:
        print(f"✅ WHATSAPP_API_URL: {settings.whatsapp_api_url}")
        print(f"✅ WHATSAPP_API_TOKEN: {'*' * 20}")
    else:
        print("ℹ️  WhatsApp configuration not set (optional)")
    
    # Playwright
    print(f"✅ PLAYWRIGHT_HEADLESS: {settings.playwright_headless}")
    print(f"✅ PLAYWRIGHT_TIMEOUT_MS: {settings.playwright_timeout_ms}")
    
    print("\n✅ All environment variables loaded successfully!")
    print(f"📊 Total settings validated: {len(settings.model_fields)}")


if __name__ == "__main__":
    try:
        test_settings()
    except Exception as e:
        print(f"\n❌ Error loading settings: {e}")
        print("\nPlease check your .env file and ensure all required variables are set.")
        print("See .env.example for reference.")
        exit(1)
