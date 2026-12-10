from app.core.config import get_settings
from app.db.conversation_repository import ConversationRepository
from app.services.mentor_service import MentorService, get_mentor_service


async def mentor_service_dependency() -> MentorService:
    return get_mentor_service()


def conversation_repository_dependency() -> ConversationRepository:
    return ConversationRepository(get_settings().database_path)
