"""
Bring! API client wrapper.
Wraps the bring-api library with error handling and async support.
"""
import logging
from typing import Any
import aiohttp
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
        self.session: aiohttp.ClientSession | None = None
        self.bring: Bring | None = None
        self._authenticated = False

    async def login(self) -> None:
        """Authenticate with Bring! API"""
        try:
            logger.info(f"Authenticating with Bring! as {self.settings.bring_email}")
            # Create aiohttp session if not exists
            if self.session is None:
                self.session = aiohttp.ClientSession()

            # Create Bring instance with session and credentials
            self.bring = Bring(
                self.session,
                self.settings.bring_email,
                self.settings.bring_password
            )
            await self.bring.login()
            self._authenticated = True
            logger.info("Successfully authenticated with Bring!")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise BringAuthenticationError(f"Failed to authenticate: {str(e)}")

    async def close(self) -> None:
        """Close the aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
            logger.info("Closed aiohttp session")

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
            # According to docs: lists = (await bring.load_lists())["lists"]
            # So it returns a dict with 'lists' key
            if isinstance(lists_data, dict):
                return {"lists": lists_data.get("lists", [])}
            elif hasattr(lists_data, 'lists'):
                # If it's an object with lists attribute, serialize it
                lists_serialized = []
                for lst in lists_data.lists:
                    if hasattr(lst, '__dict__'):
                        lists_serialized.append(vars(lst))
                    else:
                        lists_serialized.append(lst)
                return {"lists": lists_serialized}
            else:
                return {"lists": []}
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
            users_data = await self.bring.get_list_users(list_uuid)
            # users_data is a BringUsersResponse object with users attribute
            if hasattr(users_data, 'users'):
                # Serialize user objects
                users_serialized = []
                for user in users_data.users:
                    if hasattr(user, '__dict__'):
                        users_serialized.append(vars(user))
                    else:
                        users_serialized.append(user)
                return {"users": users_serialized}
            elif isinstance(users_data, dict):
                return {"users": users_data.get("users", [])}
            else:
                return {"users": users_data if isinstance(users_data, list) else []}
        except Exception as e:
            logger.error(f"Failed to get users for list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to get users: {str(e)}")

    # ===== Item Operations =====

    async def get_items(self, list_uuid: str) -> dict[str, Any]:
        """Get items from a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            response = await self.bring.get_list(list_uuid)
            # response is a BringItemsResponse object with an 'items' attribute
            # that contains 'purchase' and 'recently' lists of BringPurchase objects
            if hasattr(response, 'items'):
                # Convert BringPurchase objects to dicts
                purchase_dicts = []
                for item in (response.items.purchase or []):
                    if hasattr(item, '__dict__'):
                        purchase_dicts.append(vars(item))
                    else:
                        purchase_dicts.append(item)

                recently_dicts = []
                for item in (response.items.recently or []):
                    if hasattr(item, '__dict__'):
                        recently_dicts.append(vars(item))
                    else:
                        recently_dicts.append(item)

                return {
                    "purchase": purchase_dicts,
                    "recently": recently_dicts
                }
            else:
                # Fallback if it's a dict
                return {
                    "purchase": response.get("purchase", []),
                    "recently": response.get("recently", [])
                }
        except Exception as e:
            logger.error(f"Failed to get items for list {list_uuid}: {e}")
            raise BringAPIError(f"Failed to get items: {str(e)}")

    async def get_items_details(self, list_uuid: str) -> dict[str, Any]:
        """Get items with details from a shopping list"""
        await self.ensure_authenticated()
        try:
            assert self.bring is not None
            response = await self.bring.get_all_item_details(list_uuid)
            # response is a BringListItemsDetailsResponse object
            if hasattr(response, '__dict__'):
                # Serialize the entire response
                return vars(response)
            else:
                return response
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
            from bring_api.types import BringItemOperation

            # Process each type of operation separately using the new API

            # Add items to purchase list
            if purchase:
                items_to_purchase = []
                for item in purchase:
                    items_to_purchase.append({
                        "itemId": item.get("item_id", item.get("itemId")),
                        "spec": item.get("spec", ""),
                        "uuid": item.get("uuid")
                    })
                if items_to_purchase:
                    await self.bring.batch_update_list(
                        list_uuid,
                        items_to_purchase,
                        BringItemOperation.ADD
                    )

            # Move items to recently list (complete them)
            if recently:
                items_to_recent = []
                for item in recently:
                    items_to_recent.append({
                        "itemId": item.get("item_id", item.get("itemId")),
                        "spec": item.get("spec", ""),
                        "uuid": item.get("uuid")
                    })
                if items_to_recent:
                    await self.bring.batch_update_list(
                        list_uuid,
                        items_to_recent,
                        BringItemOperation.COMPLETE
                    )

            # Remove items
            if remove:
                items_to_remove = [{"itemId": item} for item in remove]
                await self.bring.batch_update_list(
                    list_uuid,
                    items_to_remove,
                    BringItemOperation.REMOVE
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
            # settings is a BringSyncCurrentUserResponse object
            if hasattr(settings, '__dict__'):
                return {"settings": vars(settings)}
            elif isinstance(settings, dict):
                return {"settings": settings}
            else:
                return {"settings": settings}
        except Exception as e:
            logger.error(f"Failed to get user settings: {e}")
            raise BringAPIError(f"Failed to get user settings: {str(e)}")

    async def load_translations(self, locale: str = "en-US") -> dict[str, Any]:
        """Load translations for a locale - NOT IMPLEMENTED"""
        # The bring-api library doesn't expose translation methods publicly
        logger.warning(f"Translation loading not supported in bring-api library for {locale}")
        return {"translations": {}}

    async def load_catalog(self, locale: str = "en-US") -> dict[str, Any]:
        """Load item catalog - NOT FULLY IMPLEMENTED"""
        # The bring-api library doesn't have a direct catalog method
        # We can only get item details for a specific list
        logger.warning(f"Catalog loading not directly supported in bring-api library for {locale}")
        return {"catalog": {}}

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
