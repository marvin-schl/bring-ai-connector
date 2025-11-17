"""
Dependency injection for FastAPI.
Provides service instances to route handlers.
"""
from functools import lru_cache
from src.core.config import get_settings, Settings
from src.core.bring_client import BringClient
from src.services.list_service import ListService
from src.services.item_service import ItemService
from src.services.user_service import UserService
from src.services.catalog_service import CatalogService


# Cached instances
_bring_client: BringClient | None = None


def get_bring_client() -> BringClient:
    """Get or create Bring! client instance (singleton)"""
    global _bring_client
    if _bring_client is None:
        settings = get_settings()
        _bring_client = BringClient(settings)
    return _bring_client


def get_list_service() -> ListService:
    """Get list service instance"""
    client = get_bring_client()
    return ListService(client)


def get_item_service() -> ItemService:
    """Get item service instance"""
    client = get_bring_client()
    return ItemService(client)


def get_user_service() -> UserService:
    """Get user service instance"""
    client = get_bring_client()
    return UserService(client)


def get_catalog_service() -> CatalogService:
    """Get catalog service instance"""
    client = get_bring_client()
    return CatalogService(client)
