"""
Service layer for catalog and translation operations.
"""
import logging
from typing import Any
from src.core.bring_client import BringClient

logger = logging.getLogger(__name__)


class CatalogService:
    """Service for catalog and translation operations"""

    def __init__(self, bring_client: BringClient):
        self.client = bring_client

    async def load_translations(self, locale: str = "en-US") -> dict[str, Any]:
        """Load translations for a locale"""
        logger.debug(f"Loading translations for locale {locale}")
        return await self.client.load_translations(locale)

    async def load_catalog(self, locale: str = "en-US") -> dict[str, Any]:
        """Load item catalog"""
        logger.debug(f"Loading catalog for locale {locale}")
        return await self.client.load_catalog(locale)
