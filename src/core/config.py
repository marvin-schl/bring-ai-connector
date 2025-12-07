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

    # Authentication (HTTP Basic Auth)
    api_auth_enabled: bool = True
    api_auth_username: str = ""
    api_auth_password: str = ""

    # ChatGPT Plugin Settings
    plugin_name: str = "Bring! Shopping List"
    plugin_description: str = "Manage your Bring! shopping lists - add items, view lists, and organize your grocery shopping."
    plugin_contact_email: str = "support@example.com"
    plugin_legal_info_url: str = "https://example.com/legal"

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60

    # CORS Settings
    cors_enabled: bool = True
    cors_origins: str = "*"  # Can be "*" or comma-separated list
    cors_allow_credentials: bool = True
    cors_allow_methods: str = "*"  # Can be "*" or comma-separated list
    cors_allow_headers: str = "*"  # Can be "*" or comma-separated list

    # Logging
    log_level: str = "INFO"
    log_format: Literal["json", "text"] = "json"

    # Caching
    cache_enabled: bool = True
    cache_ttl_seconds: int = 300

    # MCP Settings
    mcp_server_name: str = "bring-connector"
    mcp_server_version: str = "1.0.0"

    def get_cors_origins(self) -> list[str]:
        """Get CORS origins as list"""
        if isinstance(self.cors_origins, str):
            if self.cors_origins == "*":
                return ["*"]
            return [x.strip() for x in self.cors_origins.split(",") if x.strip()]
        return self.cors_origins

    def get_cors_methods(self) -> list[str]:
        """Get CORS methods as list"""
        if isinstance(self.cors_allow_methods, str):
            if self.cors_allow_methods == "*":
                return ["*"]
            return [x.strip() for x in self.cors_allow_methods.split(",") if x.strip()]
        return self.cors_allow_methods

    def get_cors_headers(self) -> list[str]:
        """Get CORS headers as list"""
        if isinstance(self.cors_allow_headers, str):
            if self.cors_allow_headers == "*":
                return ["*"]
            return [x.strip() for x in self.cors_allow_headers.split(",") if x.strip()]
        return self.cors_allow_headers

    model_config = SettingsConfigDict(
        # Load from environment variables only (no .env file)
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
