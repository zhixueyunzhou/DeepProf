from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field, model_validator

from app.schemas.common import CamelModel


class ConversationMetrics(CamelModel):
    ttft_ms: int = Field(ge=0)
    chars_per_second: float = Field(ge=0)
    output_chars: int = Field(ge=0)


class ConversationMessage(CamelModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=16_000)
    metrics: ConversationMetrics | None = None


class SaveConversationRequest(CamelModel):
    conversation_id: int | None = Field(default=None, gt=0)
    mentor_id: str = Field(min_length=1, max_length=32)
    mentor_name: str | None = Field(default=None, max_length=64)
    messages: list[ConversationMessage] = Field(min_length=1, max_length=120)


class UpdateConversationRequest(CamelModel):
    title: str | None = Field(default=None, min_length=1, max_length=80)
    pinned: bool | None = None

    @model_validator(mode="after")
    def require_change(self) -> "UpdateConversationRequest":
        if self.title is None and self.pinned is None:
            raise ValueError("至少需要提供一个修改项")
        return self


class ConversationSummary(CamelModel):
    id: int
    title: str
    mentor_id: str
    mentor_name: str
    category: str
    major: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    pinned: bool


class ConversationDetail(ConversationSummary):
    messages: list[ConversationMessage]


class ConversationListResponse(CamelModel):
    items: list[ConversationSummary]


class ConversationDeleteResponse(CamelModel):
    deleted: int
