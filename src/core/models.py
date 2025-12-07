"""
Pydantic models for Bring! Connector.
These models define the API contract and generate OpenAPI schemas automatically.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Any
from datetime import datetime


# ===== List Models =====
class BringList(BaseModel):
    """A Bring! shopping list"""
    list_uuid: str = Field(..., alias="listUuid", description="Unique list identifier")
    name: str = Field(..., description="List name", examples=["Weekly Shopping"])
    theme: str | None = Field(None, description="List theme/color")

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "examples": [
                {
                    "list_uuid": "e522f5d4-2b38-45c3-9a4e-6b7c8d9e0f1a",
                    "name": "Weekly Shopping",
                    "theme": "ch.publisheria.bring.theme.home"
                }
            ]
        }
    )


class BringListResponse(BaseModel):
    """Response containing shopping lists"""
    lists: list[BringList] = Field(default_factory=list, description="List of shopping lists")


class BringUser(BaseModel):
    """User in a shopping list"""
    email: str = Field(..., description="User email")
    name: str | None = Field(None, description="User display name")
    photo_path: str | None = Field(None, description="User photo URL")


class ListUsersResponse(BaseModel):
    """Users in a shopping list"""
    users: list[BringUser] = Field(default_factory=list, description="List of users")


# ===== Item Models =====
class BringItem(BaseModel):
    """Shopping list item"""
    name: str = Field(..., description="Item name", examples=["Milk"])
    specification: str | None = Field(
        None,
        description="Item details",
        examples=["2% fat, 1 gallon"]
    )
    uuid: str | None = Field(None, description="Unique item identifier")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Milk",
                    "specification": "2% fat, 1 gallon",
                    "uuid": None
                }
            ]
        }
    )


class BringItemDetails(BringItem):
    """Shopping list item with additional details"""
    image_url: str | None = Field(None, description="Item image URL")
    is_recent: bool = Field(False, description="Whether item is in recent list")


class ItemsResponse(BaseModel):
    """Items in a shopping list"""
    purchase: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Items to purchase"
    )
    recently: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Recently purchased items"
    )


class SaveItemRequest(BaseModel):
    """Request to add/update an item"""
    item_id: str = Field(
        ...,
        min_length=1,
        description="Item name/identifier",
        examples=["Milk"]
    )
    spec: str | None = Field(
        None,
        max_length=200,
        description="Item specification",
        examples=["2% fat"]
    )
    uuid: str | None = Field(None, description="Unique identifier")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "item_id": "Milk",
                    "spec": "2% fat, 1 gallon",
                    "uuid": None
                }
            ]
        }
    )


class BatchUpdateRequest(BaseModel):
    """Batch update shopping list items"""
    purchase: list[SaveItemRequest] = Field(
        default_factory=list,
        description="Items to add to purchase list"
    )
    recently: list[SaveItemRequest] = Field(
        default_factory=list,
        description="Items to mark as recently bought"
    )
    remove: list[str] = Field(
        default_factory=list,
        description="Item IDs to remove"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "purchase": [{"item_id": "Bread", "spec": "Whole wheat"}],
                    "recently": [{"item_id": "Milk", "spec": "2%"}],
                    "remove": ["Eggs"]
                }
            ]
        }
    )


class DeleteMultipleRequest(BaseModel):
    """Request to delete multiple items"""
    item_ids: list[str] = Field(..., description="List of item IDs to delete", min_length=1)


# ===== Common Responses =====
class SuccessResponse(BaseModel):
    """Generic success response"""
    status: str = Field(default="success", description="Status of the operation")
    message: str | None = Field(None, description="Optional message")


class ErrorResponse(BaseModel):
    """Error response"""
    detail: str = Field(..., description="Error message")
    error_code: str | None = Field(None, description="Error code")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current time")


# ===== User Models =====
class UserSettings(BaseModel):
    """User settings from Bring!"""
    user_uuid: str = Field(..., description="User UUID")
    email: str = Field(..., description="User email")
    name: str | None = Field(None, description="User name")
    photo_path: str | None = Field(None, description="Photo path")


class UserSettingsResponse(BaseModel):
    """User settings response"""
    settings: dict[str, Any] = Field(..., description="User settings")


# ===== Catalog Models =====
class CatalogItem(BaseModel):
    """Item from Bring! catalog"""
    item_id: str = Field(..., description="Catalog item ID")
    name: str = Field(..., description="Item name")
    image_url: str | None = Field(None, description="Item image URL")


class CatalogResponse(BaseModel):
    """Catalog response"""
    catalog: dict[str, Any] = Field(..., description="Catalog data")


class TranslationsResponse(BaseModel):
    """Translations response"""
    translations: dict[str, Any] = Field(..., description="Translation data")


class PendingInvitationsResponse(BaseModel):
    """Pending invitations response"""
    invitations: list[dict[str, Any]] = Field(default_factory=list, description="Pending invitations")


# ===== Service Info =====
class ServiceInfo(BaseModel):
    """Service information"""
    name: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    mode: str = Field(..., description="Operation mode (http, mcp, both)")
    description: str = Field(..., description="Service description")
