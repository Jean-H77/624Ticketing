from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.demo import DEMO_EVENT_ID
from dependencies.auth import get_current_user
from models.user import User
from schemas.event import EventSummary
from schemas.event_content import ReviewCreate
from schemas.event_detail import CrossDatabaseEventResponse
from services import cache_service, event_content_service as content_service
from services import event_detail_service, event_service

router = APIRouter(
    prefix="/events",
    tags=["Events"],
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
EventIdPath = Annotated[
    int,
    Path(ge=1, examples=[DEMO_EVENT_ID], description="Seeded events use ids 1–4"),
]


@router.get("", response_model=list[EventSummary])
def list_events(db: DbSession):
    """Browse events with venue and ticket types (Postgres)."""
    return event_service.list_events(db)


@router.get(
    "/{event_id}",
    response_model=CrossDatabaseEventResponse,
    summary="Get event (cross-database: Postgres + Mongo + Redis)",
    description=(
        "Required cross-database feature.\n\n"
        "1. Check Redis cache (`event:{id}`)\n"
        "2. On MISS: load PostgreSQL (event/venue/tickets) + MongoDB "
        "(`event_content`), combine results, store in Redis with TTL "
        f"({cache_service.EVENT_CACHE_TTL_SECONDS}s)\n"
        "3. Increment Redis trending score\n"
        "4. Return combined payload\n\n"
        "Header `X-Cache` is HIT or MISS."
    ),
)
async def get_event(
    event_id: EventIdPath,
    db: DbSession,
    response: Response,
):
    result = await event_detail_service.get_cross_database_event(db, event_id)
    response.headers["X-Cache"] = result.cache_status
    return result


@router.get("/{event_id}/content")
def get_event_content(event_id: EventIdPath):
    """Assignment path: flexible MongoDB content for an event."""
    return content_service.get_content(event_id)


@router.post(
    "/{event_id}/reviews",
    status_code=status.HTTP_201_CREATED,
)
def add_event_review(
    event_id: EventIdPath,
    data: ReviewCreate,
    current_user: CurrentUser,
):
    """Assignment path: add a review to MongoDB event_content."""
    return content_service.add_review(
        event_id=event_id,
        user_id=current_user.user_id,
        rating=data.rating,
        comment=data.comment,
    )
