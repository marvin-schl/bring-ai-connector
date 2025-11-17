"""
FastAPI routes for catalog and translation operations.
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from src.core.models import CatalogResponse, TranslationsResponse, ErrorResponse
from src.services.catalog_service import CatalogService
from src.interfaces.http.dependencies import get_catalog_service
from src.interfaces.http.middleware.auth import verify_bearer_token
from src.core.exceptions import BringError

router = APIRouter(
    prefix="/api/v1",
    tags=["catalog"],
    dependencies=[Depends(verify_bearer_token)]
)


@router.get(
    "/translations",
    response_model=TranslationsResponse,
    summary="Get translations",
    description="Load translations for a specific locale",
    operation_id="loadTranslations",
    responses={
        200: {"description": "Translations retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    }
)
async def get_translations(
    locale: str = Query("en-US", description="Locale code (e.g., en-US, de-DE)"),
    service: CatalogService = Depends(get_catalog_service)
) -> TranslationsResponse:
    """
    Get translations for a locale.

    Returns translated strings for the specified locale.
    """
    try:
        result = await service.load_translations(locale)
        return TranslationsResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/catalog",
    response_model=CatalogResponse,
    summary="Get item catalog",
    description="Load the Bring! item catalog",
    operation_id="loadCatalog",
    responses={
        200: {"description": "Catalog retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    }
)
async def get_catalog(
    locale: str = Query("en-US", description="Locale code (e.g., en-US, de-DE)"),
    service: CatalogService = Depends(get_catalog_service)
) -> CatalogResponse:
    """
    Get item catalog.

    Returns the full catalog of available items with their details.
    """
    try:
        result = await service.load_catalog(locale)
        return CatalogResponse(**result)
    except BringError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
