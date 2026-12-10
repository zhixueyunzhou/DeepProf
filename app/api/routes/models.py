from fastapi import APIRouter, HTTPException

from app.schemas import ModelRuntimeConfig, ModelTestResponse
from app.services.chat_service import ModelConnectionError, test_model_connection


router = APIRouter(prefix="/models", tags=["models"])


@router.post("/test", response_model=ModelTestResponse)
async def test_model(config: ModelRuntimeConfig) -> ModelTestResponse:
    try:
        return await test_model_connection(config)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ModelConnectionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
