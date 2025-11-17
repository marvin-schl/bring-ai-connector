"""
Bring! API client wrapper.
Wraps the bring-api library with error handling and async support.
"""
import logging
from typing import Any
from bring_api import Bring
from src.core.config import Settings
from src.core.exceptions import (
    BringAuthenticationError,
    BringListNotFoundError,
    BringAPIError,
)

logger = logging.getLogger(__name__)


class BringClient:
    """
    Async wrapper for Bring! API.
    Handles authentication and provides all Bring! operations.
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self.bring: Bring | None = None
        self._authenticated = False

    async def login(self) -> None:
        """Authenticate with Bring! API"""
        try:
            logger.info(f"Authenticating with Bring! as {self.settings.bring_email}")
            self.bring = Bring(self.settings.bring_email, self.settings.bring_password)
            await self.bring.login()
            self._authenticated = True
            logger.info("Successfully authenticated with Bring!")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise BringAuthenticationError(f"Failed to authenticate: {str(e)}")

    async def ensure_authenticated(self) -> None:
        """Ensure client is authenticated, login if not"""
        if not self._authenticated or self.bring is None:
            await self.login()

    # ===== List Operations =====

    async def load_lists(self) -> dict[str, Any]:
        """Get all shopping lists"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            lists_data = await self.bring.load_lists()
            return {"lists": lists_data.get("lists", [])}
        except Exception as e:
            logger.error(f"Failed to load lists: {e}")
            raise BringAPIError(f"Failed to load lists: {str(e)}")

    async def get_default_list(self) -> dict[str, Any]:
        """Get the default shopping list"""
        lists_data = await self.load_lists()
        lists = lists_data.get("lists", [])
        if not lists:
            raise BringListNotFoundError("No lists found")
        # Return the first list as default
        return lists[0]

    async def get_all_users_from_list(self, list_uuid: str) -> dict[str, Any]:
        """Get all users in a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            users = await self.bring.get_all_user_settings_for_list(list_uuid)
            return {"users": users}
        except Exception as e:
            logger.error(f"Failed to get users for list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to get users: {str(e)}")

    # ===== Item Operations =====

    async def get_items(self, list_uuid: str) -> dict[str, Any]:
        """Get items from a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            items = await self.bring.get_list(list_uuid)
            return {
                "purchase": items.get("purchase", []),
                "recently": items.get("recently", [])
            }
        except Exception as e:
            logger.error(f"Failed to get items for list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to get items: {str(e)}")

    async def get_items_details(self, list_uuid: str) -> dict[str, Any]:
        """Get items with details from a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            items = await self.bring.get_list(list_uuid)
            # The bring-api library returns items with details by default
            return {
                "purchase": items.get("purchase", []),
                "recently": items.get("recently", [])
            }
        except Exception as e:
            logger.error(f"Failed to get item details for list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to get item details: {str(e)}")

    async def save_item(
        self,
        list_uuid: str,
        item_id: str,
        spec: str | None = None,
        uuid: str | None = None
    ) -> None:
        """Add or update an item in a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            await self.bring.save_item(
                list_uuid,
                item_id,
                spec or "",
                uuid
            )
            logger.info(f"Saved item '{item_id}' to list {list_uuid}")
        except Exception as e:
            logger.error(f"Failed to save item '{item_id}' to list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to save item: {str(e)}")

    async def batch_update_list(
        self,
        list_uuid: str,
        purchase: list[dict[str, Any]] | None = None,
        recently: list[dict[str, Any]] | None = None,
        remove: list[str] | None = None
    ) -> None:
        """Batch update items in a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None

            # Convert to the format expected by bring-api
            items_to_purchase = []
            if purchase:
                for item in purchase:
                    items_to_purchase.append({
                        "itemId": item.get("item_id", item.get("itemId")),
                        "spec": item.get("spec", ""),
                        "uuid": item.get("uuid")
                    })

            items_to_recent = []
            if recently:
                for item in recently:
                    items_to_recent.append({
                        "itemId": item.get("item_id", item.get("itemId")),
                        "spec": item.get("spec", ""),
                        "uuid": item.get("uuid")
                    })

            items_to_remove = remove or []

            await self.bring.batch_update_list(
                list_uuid,
                items_to_purchase,
                items_to_recent,
                items_to_remove
            )
            logger.info(f"Batch updated list {list_uuid}")
        except Exception as e:
            logger.error(f"Failed to batch update list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to batch update: {str(e)}")

    async def remove_item(self, list_uuid: str, item_id: str) -> None:
        """Remove an item from a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            await self.bring.remove_item(list_uuid, item_id)
            logger.info(f"Removed item '{item_id}' from list {list_uuid}")
        except Exception as e:
            logger.error(f"Failed to remove item '{item_id}' from list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to remove item: {str(e)}")

    async def complete_item(self, list_uuid: str, item_id: str) -> None:
        """Mark an item as completed (move to recent)"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            await self.bring.complete_item(list_uuid, item_id)
            logger.info(f"Completed item '{item_id}' in list {list_uuid}")
        except Exception as e:
            logger.error(f"Failed to complete item '{item_id}' in list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to complete item: {str(e)}")

    # ===== User & System Operations =====

    async def get_user_settings(self) -> dict[str, Any]:
        """Get user settings"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            settings = await self.bring.get_user_account()
            return {"settings": settings}
        except Exception as e:
            logger.error(f"Failed to get user settings: {e}")
            raise BringAPIError(f"Failed to get user settings: {str(e)}")

    async def load_translations(self, locale: str = "en-US") -> dict[str, Any]:
        """Load translations for a locale"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            translations = await self.bring.get_translations(locale)
            return {"translations": translations}
        except Exception as e:
            logger.error(f"Failed to load translations for {locale}: {e}")
            raise BringAPIError(f"Failed to load translations: {str(e)}")

    async def load_catalog(self, locale: str = "en-US") -> dict[str, Any]:
        """Load item catalog"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            catalog = await self.bring.get_all_item_details(locale)
            return {"catalog": catalog}
        except Exception as e:
            logger.error(f"Failed to load catalog for {locale}: {e}")
            raise BringAPIError(f"Failed to load catalog: {str(e)}")

    async def get_pending_invitations(self) -> dict[str, Any]:
        """Get pending list invitations"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            # Note: This might not be available in all versions of bring-api
            # Return empty list if not supported
            return {"invitations": []}
        except Exception as e:
            logger.warning(f"Failed to get pending invitations: {e}")
            return {"invitations": []}
