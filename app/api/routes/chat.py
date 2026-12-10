import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.api.dependencies import mentor_service_dependency
from app.schemas import ChatRequest, ChatResponse
from app.services.chat_service import answer_question, stream_answer
from app.services.mentor_service import MentorService


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    service: MentorService = Depends(mentor_service_dependency),
) -> ChatResponse:
    try:
        return await answer_question(service, payload)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"模型服务调用失败：{type(exc).__name__}",
        ) from exc


@router.post("/stream")
async def chat_stream(
    payload: ChatRequest,
    service: MentorService = Depends(mentor_service_dependency),
) -> StreamingResponse:
    async def events():
        async for event in stream_answer(service, payload):
            yield json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n"

    return StreamingResponse(
        events(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )
