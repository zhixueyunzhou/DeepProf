from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StandardSection:
    number: str
    title: str
    content: str
    line_start: int
    line_end: int


@dataclass(frozen=True, slots=True)
class TeachingStandard:
    title: str
    class_name: str
    major_scope: str | None
    source_file: str
    line_start: int
    line_end: int
    content: str
    sections: tuple[StandardSection, ...]


@dataclass(frozen=True, slots=True)
class StandardKnowledge:
    training_goal: str
    knowledge_requirements: tuple[str, ...]
    ability_requirements: tuple[str, ...]
    quality_requirements: tuple[str, ...]
    curriculum: str
    practice: str
