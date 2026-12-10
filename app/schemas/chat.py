from __future__ import annotations

from typing import Literal

from pydantic import Field, SecretStr

from app.schemas.common import CamelModel
from app.schemas.mentor import MentorCustomization


class ChatTurn(CamelModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=16_000)


class ModelRuntimeConfig(CamelModel):
    provider: str = Field(default="OpenAI", max_length=40)
    base_url: str | None = Field(default=None, max_length=500)
    model: str | None = Field(default=None, max_length=120)
    api_key: SecretStr | None = Field(default=None, repr=False)


class ChatRequest(CamelModel):
    mentor_id: str = Field(min_length=1, max_length=32)
    messages: list[ChatTurn] = Field(min_length=1, max_length=40)
    model_config_data: ModelRuntimeConfig | None = Field(
        default=None,
        alias="modelConfig",
    )
    customization: MentorCustomization | None = None


class ChatResponse(CamelModel):
    content: str
    mode: Literal["model", "framework"]
    model: str | None
    grounded: bool
    notice: str | None = None


class ModelTestResponse(CamelModel):
    ok: bool
    provider: str
    model: str
    latency_ms: int
    message: str
