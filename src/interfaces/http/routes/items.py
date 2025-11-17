"""
FastAPI routes for shopping list item operations.
"""
from fastapi import APIRouter, Depends, Path, Body, HTTPException, status
from src.core.models import (
    ItemsResponse,
    SaveItemRequest,
    BatchUpdateRequest,
    DeleteMultipleRequest,
    SuccessResponse,
    ErrorResponse
)
from src.services.item_service import ItemService
from src.interfaces.http.dependencies import get_item_service
from src.interfaces.http.middleware.auth import verify_bearer_token
from src.core.exceptions import BringError

router = APIRouter(
    prefix="/api/v1/lists/{list_uuid}/items",
    tags=["items"],
    dependencies=[Depends(verify_bearer_token)]
)


@router.get(
    "",
    response_model=ItemsResponse,
    summary="Get shopping list items",
    description="Retrieve all items from a shopping list",
    operation_id="getItems",
    responses={
        200: {"description": "Items retrieved successfully"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def get_items(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    service: ItemService = Depends(get_item_service)
) -> ItemsResponse:
    """
    Get all items from a shopping list.

    Returns two lists:
    - **purchase**: Items currently on the shopping list
    - **recently**: Recently purchased items
    """
    try:
        result = await service.get_items(list_uuid)
        return ItemsResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/details",
    response_model=ItemsResponse,
    summary="Get items with details",
    description="Get items with additional details like images",
    operation_id="getItemsDetails",
    responses={
        200: {"description": "Items with details retrieved successfully"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def get_items_details(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    service: ItemService = Depends(get_item_service)
) -> ItemsResponse:
    """
    Get items with full details.

    Includes additional information such as item images and extended specifications.
    """
    try:
        result = await service.get_items_details(list_uuid)
        return ItemsResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add or update item",
    description="Add a new item or update existing item in shopping list",
    operation_id="saveItem",
    responses={
        201: {"description": "Item saved successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def save_item(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    item: SaveItemRequest = Body(...),
    service: ItemService = Depends(get_item_service)
) -> SuccessResponse:
    """
    Add or update an item in the shopping list.

    If an item with the same `item_id` exists, it will be updated.
    Otherwise, a new item is created.
    """
    try:
        await service.save_item(list_uuid, item)
        return SuccessResponse(message=f"Item '{item.item_id}' saved successfully")
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/batch",
    response_model=SuccessResponse,
    summary="Batch update items",
    description="Add, remove, and mark items as recent in a single operation",
    operation_id="saveItemBatch",
    responses={
        200: {"description": "Batch update successful"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def batch_update(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    batch: BatchUpdateRequest = Body(...),
    service: ItemService = Depends(get_item_service)
) -> SuccessResponse:
    """
    Batch update shopping list items.

    Allows you to:
    - Add multiple items to purchase list
    - Mark multiple items as recently bought
    - Remove multiple items

    All operations are performed atomically.
    """
    try:
        await service.batch_update(list_uuid, batch)
        total = len(batch.purchase) + len(batch.recently) + len(batch.remove)
        return SuccessResponse(message=f"Batch update completed: {total} operations")
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/{item_id}",
    response_model=SuccessResponse,
    summary="Remove item",
    description="Remove an item from the shopping list",
    operation_id="removeItem",
    responses={
        200: {"description": "Item removed successfully"},
        404: {"model": ErrorResponse, "description": "List or item not found"},
    }
)
async def remove_item(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    item_id: str = Path(..., description="Item identifier to remove"),
    service: ItemService = Depends(get_item_service)
) -> SuccessResponse:
    """Remove an item from the shopping list"""
    try:
        await service.remove_item(list_uuid, item_id)
        return SuccessResponse(message=f"Item '{item_id}' removed successfully")
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/{item_id}/recent",
    response_model=SuccessResponse,
    summary="Move item to recent",
    description="Move an item from purchase list to recently bought",
    operation_id="moveToRecentList",
    responses={
        200: {"description": "Item moved to recent successfully"},
        404: {"model": ErrorResponse, "description": "List or item not found"},
    }
)
async def move_to_recent(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    item_id: str = Path(..., description="Item identifier"),
    service: ItemService = Depends(get_item_service)
) -> SuccessResponse:
    """Mark an item as recently purchased"""
    try:
        await service.move_to_recent(list_uuid, item_id)
        return SuccessResponse(message=f"Item '{item_id}' moved to recent")
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "",
    response_model=SuccessResponse,
    summary="Delete multiple items",
    description="Remove multiple items from shopping list",
    operation_id="deleteMultipleItemsFromList",
    responses={
        200: {"description": "Items deleted successfully"},
        404: {"model": ErrorResponse, "description": "List not found"},
    }
)
async def delete_multiple(
    list_uuid: str = Path(..., description="Shopping list UUID"),
    request: DeleteMultipleRequest = Body(...),
    service: ItemService = Depends(get_item_service)
) -> SuccessResponse:
    """Delete multiple items in one operation"""
    try:
        await service.delete_multiple(list_uuid, request.item_ids)
        return SuccessResponse(message=f"Deleted {len(request.item_ids)} items")
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
