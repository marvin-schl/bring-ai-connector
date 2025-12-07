"""
FastAPI application for Bring! Connector.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from src.core.config import Settings
from src.core.models import HealthResponse, ServiceInfo
from src.interfaces.http.routes import lists, items, users, catalog
from src.interfaces.http.dependencies import get_bring_client
from src.interfaces.http.middleware.auth import verify_basic_auth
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
        # Try to authenticate at startup if credentials are provided
        bring_client = get_bring_client()
        # Only try to login if we have real credentials (not the default ones)
        from src.core.config import get_settings
        settings = get_settings()
        if settings.bring_email != "your@email.com" and settings.bring_email:
            logger.info(f"Attempting to authenticate with Bring! as {settings.bring_email}")
            await bring_client.login()
            logger.info("Bring! client authenticated successfully at startup")
        else:
            logger.warning("Using default credentials - authentication will be attempted on first API request")
    except Exception as e:
        logger.warning(f"Could not authenticate at startup: {e}")
        logger.info("Authentication will be attempted on first API request")

    yield

    # Shutdown
    logger.info("Shutting down Bring! Connector HTTP service")
    try:
        bring_client = get_bring_client()
        await bring_client.close()
        logger.info("Bring! client session closed")
    except Exception as e:
        logger.warning(f"Error closing Bring! client: {e}")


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
        # Disable default docs - we'll create secured versions
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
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
        cors_origins = settings.get_cors_origins()
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cors_origins,
            allow_credentials=settings.cors_allow_credentials,
            allow_methods=settings.get_cors_methods(),
            allow_headers=settings.get_cors_headers(),
        )
        logger.info(f"CORS enabled for origins: {cors_origins}")

    # Include routers
    app.include_router(lists.router)
    app.include_router(items.router)
    app.include_router(users.router)
    app.include_router(catalog.router)

    # Health check endpoint (no auth required)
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

    # Service info endpoint (no auth required)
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

    # Secured OpenAPI JSON endpoint
    @app.get(
        "/openapi.json",
        tags=["openapi"],
        summary="OpenAPI specification",
        description="Get OpenAPI specification in JSON format",
        include_in_schema=False,
        dependencies=[Depends(verify_basic_auth)]
    )
    async def get_openapi_json():
        """Return OpenAPI specification as JSON (secured)"""
        return JSONResponse(content=app.openapi())

    # Secured Swagger UI docs
    @app.get(
        "/docs",
        include_in_schema=False,
        dependencies=[Depends(verify_basic_auth)]
    )
    async def get_swagger_documentation():
        """Swagger UI documentation (secured)"""
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title=f"{settings.api_title} - Swagger UI",
            swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png"
        )

    # Secured ReDoc docs
    @app.get(
        "/redoc",
        include_in_schema=False,
        dependencies=[Depends(verify_basic_auth)]
    )
    async def get_redoc_documentation():
        """ReDoc documentation (secured)"""
        return get_redoc_html(
            openapi_url="/openapi.json",
            title=f"{settings.api_title} - ReDoc",
            redoc_favicon_url="https://fastapi.tiangolo.com/img/favicon.png"
        )

    # Secured ChatGPT plugin manifest endpoint
    @app.get(
        "/.well-known/ai-plugin.json",
        tags=["plugin"],
        summary="ChatGPT plugin manifest",
        description="AI plugin manifest for ChatGPT integration",
        include_in_schema=False,
        dependencies=[Depends(verify_basic_auth)]
    )
    async def get_chatgpt_manifest(request: Request):
        """Return ChatGPT plugin manifest (secured)"""
        # Determine the base URL from the request
        base_url = str(request.base_url).rstrip("/")

        manifest = {
            "schema_version": "v1",
            "name_for_human": settings.plugin_name,
            "name_for_model": "bring_shopping_list",
            "description_for_human": settings.plugin_description,
            "description_for_model": "Plugin for managing Bring! shopping lists. You can add items to lists, view current items, move items to recently purchased, and manage multiple shopping lists. Use this when users want to manage their grocery shopping or shopping lists.",
            "auth": {
                "type": "user_http",
                "authorization_type": "basic"
            },
            "api": {
                "type": "openapi",
                "url": f"{base_url}/openapi.json"
            },
            "logo_url": f"{base_url}/logo.png",
            "contact_email": settings.plugin_contact_email,
            "legal_info_url": settings.plugin_legal_info_url
        }
        return JSONResponse(content=manifest)

    # Secured alternative manifest path
    @app.get(
        "/.well-known/manifest.json",
        tags=["plugin"],
        summary="Plugin manifest (alternative path)",
        description="AI plugin manifest at alternative path",
        include_in_schema=False,
        dependencies=[Depends(verify_basic_auth)]
    )
    async def get_manifest_alt(request: Request):
        """Return plugin manifest at alternative path (secured)"""
        return await get_chatgpt_manifest(request)

    # Global exception handler for BringError
    @app.exception_handler(BringError)
    async def bring_error_handler(request, exc: BringError):
        logger.error(f"Bring! API error: {exc}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": str(exc)}
        )

    # Customize OpenAPI schema with HTTP Basic Auth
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

        # Add security scheme for HTTP Basic Auth
        openapi_schema["components"]["securitySchemes"] = {
            "BasicAuth": {
                "type": "http",
                "scheme": "basic",
                "description": "HTTP Basic Authentication. Use your API username and password."
            }
        }

        # Apply security globally
        openapi_schema["security"] = [{"BasicAuth": []}]

        # Add server info for ChatGPT plugin
        openapi_schema["servers"] = [
            {
                "url": "/",
                "description": "Current server"
            }
        ]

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
