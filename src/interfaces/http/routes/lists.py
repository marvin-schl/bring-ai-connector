"""
FastAPI routes for shopping list operations.
"""
from fastapi import APIRouter, Depends, Path, HTTPException, status
from src.core.models import BringListResponse, ListUsersResponse, ErrorResponse
from src.services.list_service import ListService
from src.interfaces.http.dependencies import get_list_service
from src.interfaces.http.middleware.auth import verify_bearer_token
from src.core.exceptions import BringError

router = APIRouter(
    prefix="/api/v1/lists",
    tags=["lists"],
    dependencies=[Depends(verify_bearer_token)]
)


@router.get(
    "",
    response_model=BringListResponse,
    summary="Get all shopping lists",
    description="Retrieve all shopping lists for the authenticated user",
    operation_id="loadLists",
    responses={
        200: {"description": "Lists retrieved successfully"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    }
)
async def get_lists(
    service: ListService = Depends(get_list_service)
) -> BringListResponse:
    """
    Get all shopping lists.

    Returns a list of all shopping lists accessible by the authenticated user.
    """
    try:
        result = await service.get_lists()
        return BringListResponse(lists=result.get("lists", []))
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/default",
    summary="Get default shopping list",
    description="Retrieve the default shopping list",
    operation_id="getDefaultList",
    responses={
        200: {"description": "Default list retrieved successfully"},
        404: {"model": ErrorResponse, "description": "No lists found"},
    }
)
async def get_default_list(
    service: ListService = Depends(get_list_service)
):
    """
    Get the default shopping list.

    Returns the first list as the default list.
    """
    try:
        result = await service.get_default_list()
        return result
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/{list_uuid}/users",
    response_model=ListUsersResponse,
    summary="Get list users",
    description="Get all users who have access to a shopping list",
    operation_id="getAllUsersFromList",
    responses={
        200: {"description": "Users retrieved successfully"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def get_list_users(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    service: ListService = Depends(get_list_service)
) -> ListUsersResponse:
    """
    Get all users in a shopping list.

    Returns a list of users who have access to the specified shopping list.
    """
    try:
        result = await service.get_list_users(list_uuid)
        return ListUsersResponse(users=result.get("users", []))
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
