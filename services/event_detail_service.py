from typing import Any, Literal

from sqlalchemy.orm import Session

from schemas.event import EventSummary
from schemas.event_detail import CrossDatabaseEventResponse, EventSources
from services import cache_service
from services import event_content_service as content_service
from services import event_service, trending_service


def _build_response(
    *,
    relational: EventSummary,
    content: dict[str, Any] | None,
    cache_status: Literal["HIT", "MISS"],
    popularity_score: float,
) -> CrossDatabaseEventResponse:
    return CrossDatabaseEventResponse(
        event_id=relational.event_id,
        title=relational.title,
        cache_status=cache_status,
        popularity_score=popularity_score,
        relational=relational,
        content=content,
        sources=EventSources(
            postgresql=True,
            mongodb=content is not None,
            redis_cache=cache_status,
            redis_trending_score=popularity_score,
        ),
    )


async def get_cross_database_event(
    db: Session,
    event_id: int,
    *,
    use_cache: bool = True,
    record_trending: bool = True,
) -> CrossDatabaseEventResponse:
    """
    Required cross-database operation:

    1. Check Redis cache
    2. On miss: load PostgreSQL + MongoDB, combine, store in Redis
    3. Increment trending score
    4. Return combined result

    use_cache=False forces the Postgres+Mongo path (for performance experiments).
    """
    if use_cache:
        cached = await cache_service.get_cached_event(event_id)
        if cached is not None:
            relational = EventSummary.model_validate(cached["relational"])
            content = cached.get("content")
            score = (
                await trending_service.record_view(event_id)
                if record_trending
                else await trending_service.get_score(event_id)
            )
            return _build_response(
                relational=relational,
                content=content,
                cache_status="HIT",
                popularity_score=score,
            )

    relational = event_service.get_event(db, event_id)
    content = content_service.get_content_or_none(event_id)

    payload = {
        "relational": relational.model_dump(mode="json"),
        "content": content,
    }
    if use_cache:
        await cache_service.set_cached_event(event_id, payload)

    score = (
        await trending_service.record_view(event_id)
        if record_trending
        else await trending_service.get_score(event_id)
    )
    return _build_response(
        relational=relational,
        content=content,
        cache_status="MISS",
        popularity_score=score,
    )
