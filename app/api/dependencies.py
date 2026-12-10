from app.services.mentor_service import MentorService, get_mentor_service


async def mentor_service_dependency() -> MentorService:
    return get_mentor_service()
