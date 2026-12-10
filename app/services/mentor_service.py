from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from threading import Lock

from app.core.config import get_settings
from app.db.repository import MentorRepository
from app.domain.standard import StandardKnowledge, StandardSection, TeachingStandard
from app.schemas import MentorProfile


class MentorServiceUnavailable(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class MentorRecord:
    profile: MentorProfile
    standard: TeachingStandard
    knowledge: StandardKnowledge


_STYLE_VARIANTS = {
    "体系建构型": ("知识图谱", "bg-[#edf4f0] text-[#46695c]"),
    "启发追问型": ("苏格拉底提问", "bg-[#f4f0e8] text-[#806342]"),
    "案例诊断型": ("案例拆解", "bg-[#eef0f7] text-[#5d6887]"),
    "项目陪练型": ("项目迭代", "bg-[#f5ede9] text-[#895f4e]"),
    "文献研读型": ("论文精读", "bg-[#eaf2f5] text-[#4d6f7c]"),
    "复盘提效型": ("错题复盘", "bg-[#eef2e8] text-[#607448]"),
}
STYLE_NAMES = frozenset(_STYLE_VARIANTS)


class MentorService:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path.resolve()
        if not self.database_path.is_file():
            raise MentorServiceUnavailable(
                "导师数据库不存在，请检查 DEEPPROF_DB_PATH 配置。"
            )
        self.database_mtime_ns = self.database_path.stat().st_mtime_ns

        self._records: list[MentorRecord] = []
        self._by_id: dict[str, MentorRecord] = {}
        self._standards: list[TeachingStandard] = []
        self._load()

    def _load(self) -> None:
        repository = MentorRepository(self.database_path)
        try:
            rows = repository.list_with_standards()
            self._standard_count = repository.count_standards()
        except Exception as exc:
            raise MentorServiceUnavailable(f"无法读取导师数据库：{exc}") from exc

        standards_by_key: dict[tuple[str, int], TeachingStandard] = {}
        try:
            for row in rows:
                sections = tuple(
                    StandardSection(**section)
                    for section in json.loads(row["standard_sections_json"])
                )
                standard = TeachingStandard(
                    title=row["standard_title"],
                    class_name=row["standard_class_name"],
                    major_scope=row["standard_major_scope"],
                    source_file=row["standard_source_file"],
                    line_start=row["standard_line_start"],
                    line_end=row["standard_line_end"],
                    content=row["standard_content"],
                    sections=sections,
                )
                standards_by_key[
                    (standard.source_file, standard.line_start)
                ] = standard
                knowledge_payload = json.loads(row["standard_reference_json"])
                knowledge = StandardKnowledge(
                    training_goal=knowledge_payload["trainingGoal"],
                    knowledge_requirements=tuple(
                        knowledge_payload["knowledgeRequirements"]
                    ),
                    ability_requirements=tuple(
                        knowledge_payload["abilityRequirements"]
                    ),
                    quality_requirements=tuple(
                        knowledge_payload["qualityRequirements"]
                    ),
                    curriculum=knowledge_payload["curriculum"],
                    practice=knowledge_payload["practice"],
                )
                profile = MentorProfile(
                    id=row["id"],
                    category=row["category"],
                    class_name=row["class_name"],
                    major=row["major"],
                    name=row["name"],
                    title=row["title"],
                    personality=row["personality"],
                    tagline=row["tagline"],
                    description=row["description"],
                    greeting=row["greeting"],
                    methods=json.loads(row["methods_json"]),
                    focus=row["focus"],
                    avatar_seed=row["avatar_seed"],
                    image_url=row["image_url"],
                    style_label=row["style_label"],
                    style_tone=row["style_tone"],
                    suggestions=json.loads(row["suggestions_json"]),
                )
                record = MentorRecord(
                    profile=profile,
                    standard=standard,
                    knowledge=knowledge,
                )
                self._records.append(record)
                self._by_id[profile.id] = record
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise MentorServiceUnavailable(f"导师数据库内容无效：{exc}") from exc

        self._standards = list(standards_by_key.values())
        if not self._records:
            raise MentorServiceUnavailable("导师数据库中暂无数据。")

    @property
    def records(self) -> tuple[MentorRecord, ...]:
        return tuple(self._records)

    @property
    def standards(self) -> tuple[TeachingStandard, ...]:
        return tuple(self._standards)

    @property
    def standard_count(self) -> int:
        return self._standard_count

    def get(self, mentor_id: str) -> MentorRecord | None:
        return self._by_id.get(mentor_id)

    def list(
        self,
        *,
        query: str = "",
        category: str = "",
        major_class: str = "",
        style: str = "",
        offset: int = 0,
        limit: int = 100,
    ) -> tuple[int, list[MentorProfile]]:
        normalised_query = query.strip().lower()
        filtered: list[MentorProfile] = []
        for record in self._records:
            profile = record.profile
            if category and profile.category != category:
                continue
            if major_class and profile.class_name != major_class:
                continue
            if style and profile.style_label != style:
                continue
            if normalised_query:
                haystack = " ".join(
                    (
                        profile.name,
                        profile.major,
                        profile.category,
                        profile.class_name,
                        profile.personality,
                        profile.focus,
                    )
                ).lower()
                if normalised_query not in haystack:
                    continue
            filtered.append(profile)
        return len(filtered), filtered[offset : offset + limit]

    def customise(
        self,
        mentor_id: str,
        *,
        name: str,
        style: str,
    ) -> MentorProfile | None:
        record = self.get(mentor_id)
        if not record:
            return None

        if style not in STYLE_NAMES:
            style = "启发追问型"
        style_method, style_tone = _STYLE_VARIANTS[style]
        safe_name = name.strip() or record.profile.name
        return record.profile.model_copy(
            update={
                "name": safe_name[:24],
                "title": f"{style.removesuffix('型')}导师",
                "personality": f"{style.removesuffix('型')}导师",
                "methods": ["知识脉络", "能力训练", style_method],
                "style_label": style,
                "style_tone": style_tone,
            }
        )


_service: MentorService | None = None
_service_lock = Lock()


def get_mentor_service(database_path: Path | None = None) -> MentorService:
    global _service
    path = (database_path or get_settings().database_path).resolve()
    current_mtime_ns = path.stat().st_mtime_ns if path.is_file() else 0
    if (
        _service is None
        or _service.database_path != path
        or _service.database_mtime_ns != current_mtime_ns
    ):
        with _service_lock:
            if (
                _service is None
                or _service.database_path != path
                or _service.database_mtime_ns != current_mtime_ns
            ):
                _service = MentorService(path)
    return _service


def reset_mentor_service() -> None:
    global _service
    with _service_lock:
        _service = None
