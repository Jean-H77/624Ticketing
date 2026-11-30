from pydantic import BaseModel, Field


class TrendingEvent(BaseModel):
    event_id: int
    title: str
    status: str
    score: float = Field(description="Redis sorted-set view score")


class TrendingResponse(BaseModel):
    events: list[TrendingEvent]
