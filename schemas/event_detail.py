from typing import Any, Literal

from pydantic import BaseModel, Field

from schemas.event import EventSummary


class EventSources(BaseModel):
    postgresql: bool = Field(description="Relational event/venue/ticket data loaded")
    mongodb: bool = Field(description="Flexible event_content document present")
    redis_cache: Literal["HIT", "MISS"]
    redis_trending_score: float


class CrossDatabaseEventResponse(BaseModel):
    """
    Combined event view used for the required cross-database feature.

    - PostgreSQL: structured event, venue, ticket types/availability
    - MongoDB: flexible content (speakers, schedule, reviews, ...)
    - Redis: cached combined payload + live popularity score
    """

    event_id: int
    title: str
    cache_status: Literal["HIT", "MISS"]
    popularity_score: float
    relational: EventSummary
    content: dict[str, Any] | None = None
    sources: EventSources
