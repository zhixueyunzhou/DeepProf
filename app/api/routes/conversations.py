from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import (
    conversation_repository_dependency,
    mentor_service_dependency,
)
from app.db.conversation_repository import ConversationRepository
from app.schemas.conversation import (
    ConversationDeleteResponse,
    ConversationDetail,
    ConversationListResponse,
    SaveConversationRequest,
    UpdateConversationRequest,
)
from app.services.mentor_service import MentorService


router = APIRouter(prefix="/conversations", tags=["conversations"])


def _conversation_title(content: str) -> str:
    text = re.sub(r"\s+", " ", content).strip()
    text = re.sub(r"^[#>*`_\-\s]+", "", text)
    if not text:
        return "新的学习对话"
    return text if len(text) <= 60 else f"{text[:60].rstrip()}…"


@router.get("", response_model=ConversationListResponse)
def list_conversations(
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationListResponse:
    return ConversationListResponse(
        items=repository.list(limit=limit, offset=offset)
    )


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int,
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationDetail:
    conversation = repository.get(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conversation


@router.post("", response_model=ConversationDetail)
def save_conversation(
    payload: SaveConversationRequest,
    service: MentorService = Depends(mentor_service_dependency),
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationDetail:
    record = service.get(payload.mentor_id)
    if not record:
        raise HTTPException(status_code=404, detail="没有找到这位导师")

    first_question = next(
        (
            message.content
            for message in payload.messages
            if message.role == "user"
        ),
        "",
    )
    mentor_name = (payload.mentor_name or record.profile.name).strip()
    try:
        return repository.save(
            conversation_id=payload.conversation_id,
            mentor_id=record.profile.id,
            mentor_name=mentor_name or record.profile.name,
            category=record.profile.category,
            major=record.profile.major,
            title=_conversation_title(first_question),
            messages=payload.messages,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch("/{conversation_id}", response_model=ConversationDetail)
def update_conversation(
    conversation_id: int,
    payload: UpdateConversationRequest,
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationDetail:
    title = payload.title.strip() if payload.title is not None else None
    if payload.title is not None and not title:
        raise HTTPException(status_code=422, detail="对话名称不能为空")

    conversation = repository.update(
        conversation_id,
        title=title,
        pinned=payload.pinned,
    )
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conversation


@router.delete("/{conversation_id}", response_model=ConversationDeleteResponse)
def delete_conversation(
    conversation_id: int,
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationDeleteResponse:
    if not repository.delete(conversation_id):
        raise HTTPException(status_code=404, detail="对话不存在")
    return ConversationDeleteResponse(deleted=1)


@router.delete("", response_model=ConversationDeleteResponse)
def delete_all_conversations(
    repository: ConversationRepository = Depends(
        conversation_repository_dependency
    ),
) -> ConversationDeleteResponse:
    return ConversationDeleteResponse(deleted=repository.delete_all())
