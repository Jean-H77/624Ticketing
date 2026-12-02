from pydantic import BaseModel, Field

from core.demo import DEMO_EVENT_ID


class PerformanceRunRequest(BaseModel):
    event_id: int = Field(default=DEMO_EVENT_ID, ge=1, examples=[DEMO_EVENT_ID])
    iterations: int = Field(default=10, ge=10, le=100, examples=[10])


class TimingStats(BaseModel):
    minimum_ms: float
    maximum_ms: float
    average_ms: float
    median_ms: float
    samples_ms: list[float]


class PerformanceExperimentResponse(BaseModel):
    event_id: int
    iterations: int
    ttl_seconds: int
    without_redis: TimingStats
    with_redis: TimingStats
    speedup_average: float = Field(
        description="without_redis.average / with_redis.average"
    )
    notes: list[str]
