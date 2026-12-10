from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas import HealthResponse
from app.services import MentorServiceUnavailable, get_mentor_service


router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    try:
        get_mentor_service()
    except MentorServiceUnavailable:
        return HealthResponse(
            status="degraded",
            name=settings.app_name,
            version=settings.app_version,
            catalog_ready=False,
        )
    return HealthResponse(
        status="ok",
        name=settings.app_name,
        version=settings.app_version,
        catalog_ready=True,
    )
