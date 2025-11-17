"""
Main entry point for Bring! Connector.
Supports multiple operation modes: http, mcp, or both.
"""
import asyncio
import logging
import sys
from src.core.config import get_settings
from src.utils.logging import setup_logging
from src.core.exceptions import BringConfigurationError

logger = logging.getLogger(__name__)


async def main() -> None:
    """Main entry point"""
    try:
        # Load settings
        settings = get_settings()

        # Setup logging
        setup_logging(settings.log_level, settings.log_format)

        logger.info("=" * 60)
        logger.info(f"Starting Bring! Connector v{settings.api_version}")
        logger.info(f"Operation mode: {settings.run_mode}")
        logger.info("=" * 60)

        # Run based on mode
        if settings.run_mode == "http":
            logger.info("Starting in HTTP mode")
            from src.interfaces.http.app import run_http_server
            await run_http_server(settings)

        elif settings.run_mode == "mcp":
            logger.info("Starting in MCP mode")
            from src.interfaces.mcp.server import run_mcp_server
            await run_mcp_server()

        elif settings.run_mode == "both":
            logger.info("Starting in hybrid mode (HTTP + MCP)")
            from src.interfaces.http.app import run_http_server
            from src.interfaces.mcp.server import run_mcp_server

            # Run both servers concurrently
            await asyncio.gather(
                run_http_server(settings),
                run_mcp_server()
            )

        else:
            raise BringConfigurationError(
                f"Invalid run mode: {settings.run_mode}. "
                f"Must be one of: http, mcp, both"
            )

    except BringConfigurationError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Shutting down (keyboard interrupt)")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
