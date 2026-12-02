from core.redis import redis, redis_sync

TRENDING_KEY = "trending:events"


def trending_member(event_id: int) -> str:
    return str(event_id)


async def record_view(event_id: int) -> float:
    """Increment popularity score each time an event is viewed."""
    score = await redis.zincrby(TRENDING_KEY, 1, trending_member(event_id))
    return float(score)


async def get_score(event_id: int) -> float:
    score = await redis.zscore(TRENDING_KEY, trending_member(event_id))
    return float(score) if score is not None else 0.0


async def top_trending(limit: int = 10) -> list[tuple[int, float]]:
    """
    Top N events by view score (highest first).
    Returns list of (event_id, score).
    """
    rows = await redis.zrevrange(
        TRENDING_KEY,
        0,
        limit - 1,
        withscores=True,
    )
    return [(int(event_id), float(score)) for event_id, score in rows]


def reset_trending_sync() -> None:
    redis_sync.delete(TRENDING_KEY)
