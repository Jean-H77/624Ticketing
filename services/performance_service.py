import statistics
import time

from sqlalchemy.orm import Session

from schemas.performance import PerformanceExperimentResponse, TimingStats
from services import cache_service, event_detail_service


def _stats(samples_ms: list[float]) -> TimingStats:
    ordered = sorted(samples_ms)
    return TimingStats(
        minimum_ms=round(min(ordered), 3),
        maximum_ms=round(max(ordered), 3),
        average_ms=round(statistics.fmean(ordered), 3),
        median_ms=round(statistics.median(ordered), 3),
        samples_ms=[round(value, 3) for value in samples_ms],
    )


async def _time_lookup(
    db: Session,
    event_id: int,
    *,
    use_cache: bool,
) -> float:
    started = time.perf_counter()
    await event_detail_service.get_cross_database_event(
        db,
        event_id,
        use_cache=use_cache,
        record_trending=False,
    )
    return (time.perf_counter() - started) * 1000


async def run_cache_experiment(
    db: Session,
    event_id: int,
    iterations: int = 10,
) -> PerformanceExperimentResponse:
    """
    Experiment A: always hit Postgres + Mongo (no Redis cache).
    Experiment B: use Redis cache (warm once, then measure hits).
    """
    # --- Experiment A: without Redis caching ---
    await cache_service.clear_event_cache(event_id)
    without_samples: list[float] = []
    for _ in range(iterations):
        without_samples.append(
            await _time_lookup(db, event_id, use_cache=False)
        )

    # --- Experiment B: with Redis caching ---
    await cache_service.clear_event_cache(event_id)
    # Warm the cache (not counted in the timed samples)
    await _time_lookup(db, event_id, use_cache=True)

    with_samples: list[float] = []
    for _ in range(iterations):
        with_samples.append(
            await _time_lookup(db, event_id, use_cache=True)
        )

    without = _stats(without_samples)
    with_redis = _stats(with_samples)
    speedup = (
        round(without.average_ms / with_redis.average_ms, 2)
        if with_redis.average_ms > 0
        else 0.0
    )

    return PerformanceExperimentResponse(
        event_id=event_id,
        iterations=iterations,
        ttl_seconds=cache_service.EVENT_CACHE_TTL_SECONDS,
        without_redis=without,
        with_redis=with_redis,
        speedup_average=speedup,
        notes=[
            "Experiment A bypasses Redis and loads PostgreSQL + MongoDB every time.",
            "Experiment B warms the cache once, then measures cache HIT latency.",
            f"Cached event summaries expire after {cache_service.EVENT_CACHE_TTL_SECONDS}s TTL.",
            "Redis is not the system of record; stale inventory is why TTL + invalidation matter.",
        ],
    )
