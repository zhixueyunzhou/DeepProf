from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import mentor_service_dependency
from app.schemas import (
    MentorGenerateRequest,
    MentorListResponse,
    MentorProfile,
    MentorStats,
)
from app.services.mentor_service import MentorService, STYLE_NAMES


router = APIRouter(prefix="/mentors", tags=["mentors"])


@router.get("", response_model=MentorListResponse)
async def list_mentors(
    q: str = Query(default="", max_length=100),
    category: str = Query(default="", max_length=40),
    major_class: str = Query(default="", max_length=80),
    style: str = Query(default="", max_length=20),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=600),
    service: MentorService = Depends(mentor_service_dependency),
) -> MentorListResponse:
    if style and style not in STYLE_NAMES:
        raise HTTPException(status_code=422, detail="不支持的导师交流风格")
    total, items = service.list(
        query=q,
        category=category,
        major_class=major_class,
        style=style,
        offset=offset,
        limit=limit,
    )
    return MentorListResponse(total=total, count=len(items), items=items)


@router.get("/stats", response_model=MentorStats)
async def mentor_stats(
    service: MentorService = Depends(mentor_service_dependency),
) -> MentorStats:
    return MentorStats(
        majors=len(service.records),
        classes=len({record.profile.class_name for record in service.records}),
        categories=len({record.profile.category for record in service.records}),
    )


@router.get("/disciplines")
async def disciplines(
    service: MentorService = Depends(mentor_service_dependency),
) -> dict:
    categories: dict[str, dict] = {}
    for record in service.records:
        profile = record.profile
        category = categories.setdefault(
            profile.category,
            {
                "category": profile.category,
                "majorCount": 0,
                "classes": defaultdict(int),
            },
        )
        category["majorCount"] += 1
        category["classes"][profile.class_name] += 1

    items = []
    for category in categories.values():
        class_counts = sorted(category["classes"].items())
        items.append(
            {
                "category": category["category"],
                "majorCount": category["majorCount"],
                "classCount": len(class_counts),
                "classGroups": [
                    {"name": name, "majorCount": count}
                    for name, count in class_counts
                ],
            }
        )
    return {"count": len(items), "items": items}


@router.post("/generate", response_model=MentorProfile)
async def generate_mentor(
    payload: MentorGenerateRequest,
    service: MentorService = Depends(mentor_service_dependency),
) -> MentorProfile:
    if payload.style not in STYLE_NAMES:
        raise HTTPException(status_code=422, detail="不支持的导师交流风格")
    profile = service.customise(
        payload.major_code,
        name=payload.name,
        style=payload.style,
    )
    if not profile:
        raise HTTPException(status_code=404, detail="没有找到该专业导师")
    return profile


@router.get("/{mentor_id}", response_model=MentorProfile)
async def mentor_detail(
    mentor_id: str,
    service: MentorService = Depends(mentor_service_dependency),
) -> MentorProfile:
    record = service.get(mentor_id)
    if not record:
        raise HTTPException(status_code=404, detail="没有找到这位导师")
    return record.profile
