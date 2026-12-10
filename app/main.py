from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import api_router
from app.core.config import get_settings
from app.services.mentor_service import MentorServiceUnavailable


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="面向本科专业的学科导师与学习对话服务。",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(api_router)


@app.exception_handler(MentorServiceUnavailable)
async def mentor_database_unavailable(
    _request: Request,
    exc: MentorServiceUnavailable,
) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/health",
    }
