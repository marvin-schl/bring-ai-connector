"""
MCP server implementation for Bring! Connector.
Provides STDIO-based MCP interface for Claude Desktop.
"""
import logging
import json
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool
from src.core.config import get_settings
from src.core.bring_client import BringClient
from src.services.list_service import ListService
from src.services.item_service import ItemService
from src.services.user_service import UserService
from src.services.catalog_service import CatalogService
from src.core.models import SaveItemRequest, BatchUpdateRequest
from src.interfaces.mcp.tools import TOOLS
from src.core.exceptions import BringError

logger = logging.getLogger(__name__)


class BringMCPServer:
    """MCP server for Bring! operations"""

    def __init__(self):
        self.settings = get_settings()
        self.server = Server(self.settings.mcp_server_name)
        self.bring_client: BringClient | None = None
        self.list_service: ListService | None = None
        self.item_service: ItemService | None = None
        self.user_service: UserService | None = None
        self.catalog_service: CatalogService | None = None

    async def initialize(self) -> None:
        """Initialize services and authenticate"""
        logger.info("Initializing Bring! MCP server")

        # Create and authenticate client
        self.bring_client = BringClient(self.settings)
        await self.bring_client.login()

        # Initialize services
        self.list_service = ListService(self.bring_client)
        self.item_service = ItemService(self.bring_client)
        self.user_service = UserService(self.bring_client)
        self.catalog_service = CatalogService(self.bring_client)

        logger.info("Bring! MCP server initialized successfully")

    def setup_handlers(self) -> None:
        """Setup MCP server handlers"""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available tools"""
            logger.debug("Listing available tools")
            return TOOLS

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
            """Handle tool calls"""
            logger.info(f"Tool called: {name} with arguments: {arguments}")

            try:
                result = await self._handle_tool_call(name, arguments)
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]
            except BringError as e:
                logger.error(f"Bring! error in tool {name}: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": str(e)}, indent=2)
                )]
            except Exception as e:
                logger.error(f"Unexpected error in tool {name}: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)
                )]

    async def _handle_tool_call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """
        Handle individual tool calls.

        Args:
            name: Tool name
            arguments: Tool arguments

        Returns:
            Result dictionary
        """
        # List Management
        if name == "loadLists":
            assert self.list_service is not None
            return await self.list_service.get_lists()

        elif name == "getDefaultList":
            assert self.list_service is not None
            return await self.list_service.get_default_list()

        elif name == "getAllUsersFromList":
            assert self.list_service is not None
            return await self.list_service.get_list_users(arguments["listUuid"])

        # Item Operations
        elif name == "getItems":
            assert self.item_service is not None
            return await self.item_service.get_items(arguments["listUuid"])

        elif name == "getItemsDetails":
            assert self.item_service is not None
            return await self.item_service.get_items_details(arguments["listUuid"])

        elif name == "saveItem":
            assert self.item_service is not None
            item = SaveItemRequest(
                item_id=arguments["itemId"],
                spec=arguments.get("spec"),
                uuid=arguments.get("uuid")
            )
            await self.item_service.save_item(arguments["listUuid"], item)
            return {"status": "success", "message": f"Item '{arguments['itemId']}' saved"}

        elif name == "saveItemBatch":
            assert self.item_service is not None

            # Convert arguments to BatchUpdateRequest
            purchase = []
            for item in arguments.get("purchase", []):
                purchase.append(SaveItemRequest(
                    item_id=item["itemId"],
                    spec=item.get("spec"),
                    uuid=item.get("uuid")
                ))

            recently = []
            for item in arguments.get("recently", []):
                recently.append(SaveItemRequest(
                    item_id=item["itemId"],
                    spec=item.get("spec"),
                    uuid=item.get("uuid")
                ))

            batch = BatchUpdateRequest(
                purchase=purchase,
                recently=recently,
                remove=arguments.get("remove", [])
            )

            await self.item_service.batch_update(arguments["listUuid"], batch)
            total = len(purchase) + len(recently) + len(arguments.get("remove", []))
            return {"status": "success", "message": f"Batch update completed: {total} operations"}

        elif name == "removeItem":
            assert self.item_service is not None
            await self.item_service.remove_item(arguments["listUuid"], arguments["itemId"])
            return {"status": "success", "message": f"Item '{arguments['itemId']}' removed"}

        elif name == "moveToRecentList":
            assert self.item_service is not None
            await self.item_service.move_to_recent(arguments["listUuid"], arguments["itemId"])
            return {"status": "success", "message": f"Item '{arguments['itemId']}' moved to recent"}

        elif name == "deleteMultipleItemsFromList":
            assert self.item_service is not None
            await self.item_service.delete_multiple(arguments["listUuid"], arguments["itemIds"])
            return {"status": "success", "message": f"Deleted {len(arguments['itemIds'])} items"}

        # User & System
        elif name == "getUserSettings":
            assert self.user_service is not None
            return await self.user_service.get_user_settings()

        elif name == "loadTranslations":
            assert self.catalog_service is not None
            locale = arguments.get("locale", "en-US")
            return await self.catalog_service.load_translations(locale)

        elif name == "loadCatalog":
            assert self.catalog_service is not None
            locale = arguments.get("locale", "en-US")
            return await self.catalog_service.load_catalog(locale)

        elif name == "getPendingInvitations":
            assert self.user_service is not None
            return await self.user_service.get_pending_invitations()

        else:
            raise ValueError(f"Unknown tool: {name}")

    async def run(self) -> None:
        """Run the MCP server"""
        logger.info("Starting Bring! MCP server on STDIO")

        # Initialize
        await self.initialize()

        # Setup handlers
        self.setup_handlers()

        # Run server
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(read_stream, write_stream)


async def run_mcp_server() -> None:
    """Run the MCP server (entry point)"""
    server = BringMCPServer()
    await server.run()
