"""
Authentication middleware for FastAPI.
Implements HTTP Basic Authentication.
"""
import secrets
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from src.core.config import get_settings, Settings

security = HTTPBasic(
    scheme_name="BasicAuth",
    description="HTTP Basic Authentication"
)

security_optional = HTTPBasic(
    scheme_name="BasicAuth",
    description="HTTP Basic Authentication",
    auto_error=False
)


async def verify_basic_auth(
    credentials: HTTPBasicCredentials | None = Security(security_optional),
    settings: Settings = Depends(get_settings)
) -> bool:
    """
    Verify HTTP Basic Auth credentials.

    Returns True if authentication is successful.
    Raises HTTPException if authentication fails.
    """
    # Skip authentication if disabled
    if not settings.api_auth_enabled:
        return True

    # If auth is enabled but no credentials provided
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )

    # Check if credentials are configured
    if not settings.api_auth_username or not settings.api_auth_password:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API authentication is enabled but no credentials are configured",
        )

    # Use constant-time comparison to prevent timing attacks
    username_correct = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        settings.api_auth_username.encode("utf-8")
    )
    password_correct = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        settings.api_auth_password.encode("utf-8")
    )

    if not (username_correct and password_correct):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"},
        )

    return True


async def optional_basic_auth(
    credentials: HTTPBasicCredentials | None = Security(security_optional),
    settings: Settings = Depends(get_settings)
) -> bool:
    """Optional Basic Auth verification (doesn't fail if no credentials provided)"""
    if not settings.api_auth_enabled:
        return True

    if credentials is None:
        return False

    username_correct = secrets.compare_digest(
        credentials.username.encode("utf-8"),
        settings.api_auth_username.encode("utf-8")
    )
    password_correct = secrets.compare_digest(
        credentials.password.encode("utf-8"),
        settings.api_auth_password.encode("utf-8")
    )

    return username_correct and password_correct
