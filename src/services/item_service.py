"""
Service layer for shopping list item operations.
"""
import logging
from typing import Any
from src.core.bring_client import BringClient
from src.core.models import SaveItemRequest, BatchUpdateRequest

logger = logging.getLogger(__name__)


class ItemService:
    """Service for managing shopping list items"""

    def __init__(self, bring_client: BringClient):
        self.client = bring_client

    async def get_items(self, list_uuid: str) -> dict[str, Any]:
        """Get all items from a shopping list"""
        logger.debug(f"Getting items for list {list_uuid}")
        return await self.client.get_items(list_uuid)

    async def get_items_details(self, list_uuid: str) -> dict[str, Any]:
        """Get items with details from a shopping list"""
        logger.debug(f"Getting item details for list {list_uuid}")
        return await self.client.get_items_details(list_uuid)

    async def save_item(
        self,
        list_uuid: str,
        item: SaveItemRequest
    ) -> None:
        """Add or update an item in a shopping list"""
        logger.debug(f"Saving item '{item.item_id}' to list {list_uuid}")
        await self.client.save_item(
            list_uuid,
            item.item_id,
            item.spec,
            item.uuid
        )

    async def batch_update(
        self,
        list_uuid: str,
        batch: BatchUpdateRequest
    ) -> None:
        """Batch update items in a shopping list"""
        logger.debug(f"Batch updating list {list_uuid}")

        # Convert SaveItemRequest objects to dicts
        purchase_items = [
            {
                "item_id": item.item_id,
                "spec": item.spec,
                "uuid": item.uuid
            }
            for item in batch.purchase
        ]

        recently_items = [
            {
                "item_id": item.item_id,
                "spec": item.spec,
                "uuid": item.uuid
            }
            for item in batch.recently
        ]

        await self.client.batch_update_list(
            list_uuid,
            purchase=purchase_items,
            recently=recently_items,
            remove=batch.remove
        )

    async def remove_item(self, list_uuid: str, item_id: str) -> None:
        """Remove an item from a shopping list"""
        logger.debug(f"Removing item '{item_id}' from list {list_uuid}")
        await self.client.remove_item(list_uuid, item_id)

    async def move_to_recent(self, list_uuid: str, item_id: str) -> None:
        """Move an item to the recent list (mark as completed)"""
        logger.debug(f"Moving item '{item_id}' to recent in list {list_uuid}")
        await self.client.complete_item(list_uuid, item_id)

    async def delete_multiple(
        self,
        list_uuid: str,
        item_ids: list[str]
    ) -> None:
        """Delete multiple items from a shopping list"""
        logger.debug(f"Deleting {len(item_ids)} items from list {list_uuid}")
        await self.client.batch_update_list(
            list_uuid,
            purchase=[],
            recently=[],
            remove=item_ids
        )
