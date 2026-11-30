from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from core.database import get_db
from repositories import event_repository
from schemas.trending import TrendingEvent, TrendingResponse
from services import trending_service

router = APIRouter(
    prefix="/trending",
    tags=["Trending (Redis)"],
)

DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=TrendingResponse)
async def get_trending(
    db: DbSession,
    limit: int = Query(default=10, ge=1, le=50, examples=[10]),
):
    """
    Top trending events from a Redis sorted set.
    Scores increase each time GET /events/{id} is viewed.
    """
    ranked = await trending_service.top_trending(limit)
    events: list[TrendingEvent] = []

    for event_id, score in ranked:
        event = event_repository.get_event(db, event_id)
        if event is None:
            continue
        events.append(
            TrendingEvent(
                event_id=event.event_id,
                title=event.title,
                status=event.status,
                score=score,
            )
        )

    return TrendingResponse(events=events)
