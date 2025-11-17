"""
Configuration management for Bring! Connector.
Uses pydantic-settings for environment variable handling.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Bring! Account Credentials
    bring_email: str
    bring_password: str

    # Operation Mode
    run_mode: Literal["http", "mcp", "both"] = "http"

    # HTTP API Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_title: str = "Bring! Connector API"
    api_version: str = "1.0.0"
    api_description: str = "API for Bring! Shopping Lists with MCP support"

    # Authentication
    api_auth_enabled: bool = True
    api_auth_token: str = ""

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60

    # CORS Settings
    cors_enabled: bool = True
    cors_origins: list[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]

    # Logging
    log_level: str = "INFO"
    log_format: Literal["json", "text"] = "json"

    # Caching
    cache_enabled: bool = True
    cache_ttl_seconds: int = 300

    # MCP Settings
    mcp_server_name: str = "bring-connector"
    mcp_server_version: str = "1.0.0"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get or create settings instance (singleton pattern)"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
