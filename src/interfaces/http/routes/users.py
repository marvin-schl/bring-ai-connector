"""
FastAPI routes for user operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from src.core.models import UserSettingsResponse, PendingInvitationsResponse, ErrorResponse
from src.services.user_service import UserService
from src.interfaces.http.dependencies import get_user_service
from src.interfaces.http.middleware.auth import verify_bearer_token
from src.core.exceptions import BringError

router = APIRouter(
    prefix="/api/v1/user",
    tags=["user"],
    dependencies=[Depends(verify_bearer_token)]
)


@router.get(
    "/settings",
    response_model=UserSettingsResponse,
    summary="Get user settings",
    description="Retrieve user account settings",
    operation_id="getUserSettings",
    responses={
        200: {"description": "User settings retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    }
)
async def get_user_settings(
    service: UserService = Depends(get_user_service)
) -> UserSettingsResponse:
    """
    Get user settings.

    Returns user account information and preferences.
    """
    try:
        result = await service.get_user_settings()
        return UserSettingsResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/invitations",
    response_model=PendingInvitationsResponse,
    summary="Get pending invitations",
    description="Get pending shopping list invitations",
    operation_id="getPendingInvitations",
    responses={
        200: {"description": "Invitations retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    }
)
async def get_pending_invitations(
    service: UserService = Depends(get_user_service)
) -> PendingInvitationsResponse:
    """
    Get pending list invitations.

    Returns a list of pending invitations to shopping lists.
    """
    try:
        result = await service.get_pending_invitations()
        return PendingInvitationsResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
