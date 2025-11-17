"""
Service layer for shopping list operations.
"""
import logging
from typing import Any
from src.core.bring_client import BringClient

logger = logging.getLogger(__name__)


class ListService:
    """Service for managing shopping lists"""

    def __init__(self, bring_client: BringClient):
        self.client = bring_client

    async def get_lists(self) -> dict[str, Any]:
        """Get all shopping lists"""
        logger.debug("Getting all shopping lists")
        return await self.client.load_lists()

    async def get_default_list(self) -> dict[str, Any]:
        """Get the default shopping list"""
        logger.debug("Getting default shopping list")
        return await self.client.get_default_list()

    async def get_list_users(self, list_uuid: str) -> dict[str, Any]:
        """Get all users in a shopping list"""
        logger.debug(f"Getting users for list {list_uuid}")
        return await self.client.get_all_users_from_list(list_uuid)
