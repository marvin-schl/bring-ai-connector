"""
Service layer for user operations.
"""
import logging
from typing import Any
from src.core.bring_client import BringClient

logger = logging.getLogger(__name__)


class UserService:
    """Service for user-related operations"""

    def __init__(self, bring_client: BringClient):
        self.client = bring_client

    async def get_user_settings(self) -> dict[str, Any]:
        """Get user settings"""
        logger.debug("Getting user settings")
        return await self.client.get_user_settings()

    async def get_pending_invitations(self) -> dict[str, Any]:
        """Get pending list invitations"""
        logger.debug("Getting pending invitations")
        return await self.client.get_pending_invitations()
