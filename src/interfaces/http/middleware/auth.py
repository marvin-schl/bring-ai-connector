"""
Authentication middleware for FastAPI.
Implements Bearer token authentication.
"""
import secrets
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.core.config import get_settings, Settings

security = HTTPBearer(
    scheme_name="BearerAuth",
    description="API Bearer token authentication"
)


async def verify_bearer_token(
    credentials: HTTPAuthorizationCredentials = Security(security),
    settings: Settings = Depends(get_settings)
) -> bool:
    """
    Verify Bearer token.

    Returns True if authentication is successful.
    Raises HTTPException if authentication fails.
    """
    # Skip authentication if disabled
    if not settings.api_auth_enabled:
        return True

    # Check if token is configured
    if not settings.api_auth_token:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API authentication is enabled but no token is configured",
        )

    token = credentials.credentials

    # Use constant-time comparison to prevent timing attacks
    if not secrets.compare_digest(token, settings.api_auth_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return True


# Optional: Make authentication optional for specific routes
async def optional_bearer_token(
    credentials: HTTPAuthorizationCredentials | None = Security(security, auto_error=False),
    settings: Settings = Depends(get_settings)
) -> bool:
    """Optional Bearer token verification (doesn't fail if no token provided)"""
    if not settings.api_auth_enabled:
        return True

    if credentials is None:
        return False

    token = credentials.credentials
    return secrets.compare_digest(token, settings.api_auth_token)
