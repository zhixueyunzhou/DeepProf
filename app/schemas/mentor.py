from __future__ import annotations

from typing import Literal

from pydantic import Field

from app.schemas.common import CamelModel


class MentorSuggestion(CamelModel):
    eyebrow: str
    title: str
    prompt: str
    icon: Literal["sparkles", "layers", "route"] = "sparkles"


class MentorProfile(CamelModel):
    id: str
    category: str
    class_name: str
    major: str
    name: str
    title: str
    personality: str
    tagline: str
    description: str
    greeting: str
    methods: list[str]
    focus: str
    avatar_seed: int
    image_url: str | None = None
    style_label: str
    style_tone: str
    suggestions: list[MentorSuggestion]


class MentorListResponse(CamelModel):
    total: int
    count: int
    items: list[MentorProfile]


class MentorStats(CamelModel):
    majors: int
    classes: int
    categories: int


class MentorGenerateRequest(CamelModel):
    major_code: str = Field(min_length=6, max_length=12)
    name: str = Field(default="", max_length=24)
    style: str = Field(default="启发追问型", max_length=20)


class MentorCustomization(CamelModel):
    name: str = Field(min_length=1, max_length=24)
    style: str = Field(default="启发追问型", max_length=20)
