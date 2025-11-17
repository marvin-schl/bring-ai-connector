"""
MCP tool definitions for Bring! Connector.
Defines all 15 tools matching the original implementation.
"""
from mcp.types import Tool

# Define all 15 MCP tools
TOOLS = [
    # List Management Tools
    Tool(
        name="loadLists",
        description="Get all shopping lists for the authenticated user",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="getDefaultList",
        description="Get the default shopping list",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="getAllUsersFromList",
        description="Get all users who have access to a shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                }
            },
            "required": ["listUuid"]
        }
    ),

    # Item Operations Tools
    Tool(
        name="getItems",
        description="Get all items from a specific shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                }
            },
            "required": ["listUuid"]
        }
    ),
    Tool(
        name="getItemsDetails",
        description="Get all items with details from a specific shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                }
            },
            "required": ["listUuid"]
        }
    ),
    Tool(
        name="saveItem",
        description="Add or update an item in a shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                },
                "itemId": {
                    "type": "string",
                    "description": "Item name or identifier"
                },
                "spec": {
                    "type": "string",
                    "description": "Item specification (optional)"
                },
                "uuid": {
                    "type": "string",
                    "description": "Unique identifier (optional)"
                }
            },
            "required": ["listUuid", "itemId"]
        }
    ),
    Tool(
        name="saveItemBatch",
        description="Batch update items: add, remove, or mark as recent",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                },
                "purchase": {
                    "type": "array",
                    "description": "Items to add to purchase list",
                    "items": {
                        "type": "object",
                        "properties": {
                            "itemId": {"type": "string"},
                            "spec": {"type": "string"},
                            "uuid": {"type": "string"}
                        },
                        "required": ["itemId"]
                    }
                },
                "recently": {
                    "type": "array",
                    "description": "Items to mark as recently bought",
                    "items": {
                        "type": "object",
                        "properties": {
                            "itemId": {"type": "string"},
                            "spec": {"type": "string"},
                            "uuid": {"type": "string"}
                        },
                        "required": ["itemId"]
                    }
                },
                "remove": {
                    "type": "array",
                    "description": "Item IDs to remove",
                    "items": {"type": "string"}
                }
            },
            "required": ["listUuid"]
        }
    ),
    Tool(
        name="removeItem",
        description="Remove an item from a shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                },
                "itemId": {
                    "type": "string",
                    "description": "Item identifier to remove"
                }
            },
            "required": ["listUuid", "itemId"]
        }
    ),
    Tool(
        name="moveToRecentList",
        description="Move an item from purchase list to recently bought",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                },
                "itemId": {
                    "type": "string",
                    "description": "Item identifier"
                }
            },
            "required": ["listUuid", "itemId"]
        }
    ),
    Tool(
        name="deleteMultipleItemsFromList",
        description="Delete multiple items from a shopping list",
        inputSchema={
            "type": "object",
            "properties": {
                "listUuid": {
                    "type": "string",
                    "description": "UUID of the shopping list"
                },
                "itemIds": {
                    "type": "array",
                    "description": "Array of item IDs to delete",
                    "items": {"type": "string"}
                }
            },
            "required": ["listUuid", "itemIds"]
        }
    ),

    # User & System Tools
    Tool(
        name="getUserSettings",
        description="Get user account settings",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
    Tool(
        name="loadTranslations",
        description="Load translations for a specific locale",
        inputSchema={
            "type": "object",
            "properties": {
                "locale": {
                    "type": "string",
                    "description": "Locale code (e.g., en-US, de-DE)",
                    "default": "en-US"
                }
            },
            "required": []
        }
    ),
    Tool(
        name="loadCatalog",
        description="Load the Bring! item catalog",
        inputSchema={
            "type": "object",
            "properties": {
                "locale": {
                    "type": "string",
                    "description": "Locale code (e.g., en-US, de-DE)",
                    "default": "en-US"
                }
            },
            "required": []
        }
    ),
    Tool(
        name="getPendingInvitations",
        description="Get pending shopping list invitations",
        inputSchema={
            "type": "object",
            "properties": {},
            "required": []
        }
    ),
]
