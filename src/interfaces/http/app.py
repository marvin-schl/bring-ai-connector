"""
FastAPI application for Bring! Connector.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.core.config import Settings
from src.core.models import HealthResponse, ServiceInfo
from src.interfaces.http.routes import lists, items, users, catalog
from src.interfaces.http.dependencies import get_bring_client
from src.core.exceptions import BringError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Bring! Connector HTTP service")
    try:
        # Initialize and authenticate Bring! client
        bring_client = get_bring_client()
        await bring_client.login()
        logger.info("Bring! client authenticated successfully")
    except Exception as e:
        logger.error(f"Failed to authenticate Bring! client: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Bring! Connector HTTP service")


def create_app(settings: Settings) -> FastAPI:
    """
    Create and configure FastAPI application.

    Args:
        settings: Application settings

    Returns:
        Configured FastAPI application
    """
    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        description=settings.api_description,
        lifespan=lifespan,
        # Configure OpenAPI with security scheme
        openapi_tags=[
            {"name": "lists", "description": "Shopping list management"},
            {"name": "items", "description": "Shopping list item operations"},
            {"name": "user", "description": "User account operations"},
            {"name": "catalog", "description": "Catalog and translations"},
        ]
    )

    # Add CORS middleware
    if settings.cors_enabled:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=settings.cors_allow_credentials,
            allow_methods=settings.cors_allow_methods,
            allow_headers=settings.cors_allow_headers,
        )
        logger.info(f"CORS enabled for origins: {settings.cors_origins}")

    # Include routers
    app.include_router(lists.router)
    app.include_router(items.router)
    app.include_router(users.router)
    app.include_router(catalog.router)

    # Health check endpoint
    @app.get(
        "/health",
        response_model=HealthResponse,
        tags=["health"],
        summary="Health check",
        description="Check if the service is running"
    )
    async def health_check() -> HealthResponse:
        """Health check endpoint"""
        return HealthResponse(
            status="healthy",
            version=settings.api_version
        )

    # Service info endpoint
    @app.get(
        "/api/v1/info",
        response_model=ServiceInfo,
        tags=["info"],
        summary="Service information",
        description="Get service information"
    )
    async def service_info() -> ServiceInfo:
        """Service information endpoint"""
        return ServiceInfo(
            name=settings.api_title,
            version=settings.api_version,
            mode=settings.run_mode,
            description=settings.api_description
        )

    # Global exception handler for BringError
    @app.exception_handler(BringError)
    async def bring_error_handler(request, exc: BringError):
        logger.error(f"Bring! API error: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": str(exc)}
        )

    # Customize OpenAPI schema with Bearer auth
    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema

        from fastapi.openapi.utils import get_openapi

        openapi_schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
        )

        # Add security scheme
        openapi_schema["components"]["securitySchemes"] = {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "Token",
                "description": "Enter your API Bearer token"
            }
        }

        # Apply security globally
        openapi_schema["security"] = [{"BearerAuth": []}]

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi

    logger.info(f"FastAPI application created: {settings.api_title} v{settings.api_version}")
    return app


async def run_http_server(settings: Settings) -> None:
    """
    Run the HTTP server.

    Args:
        settings: Application settings
    """
    import uvicorn

    app = create_app(settings)

    config = uvicorn.Config(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
        access_log=True,
    )

    server = uvicorn.Server(config)
    logger.info(f"Starting HTTP server on {settings.api_host}:{settings.api_port}")
    await server.serve()
