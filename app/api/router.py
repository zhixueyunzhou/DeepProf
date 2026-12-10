from fastapi import APIRouter

from app.api.routes import chat, conversations, health, mentors, models


api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(mentors.router)
api_router.include_router(chat.router)
api_router.include_router(conversations.router)
api_router.include_router(models.router)
