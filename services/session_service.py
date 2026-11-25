import secrets

from core.redis import redis

SESSION_TTL = 60 * 60 * 24  # 24 hours


async def create_session(user_id: int) -> str:
    session_id = secrets.token_urlsafe(32)

    await redis.set(
        f"session:{session_id}",
        str(user_id),
        ex=SESSION_TTL
    )

    return session_id


async def get_session_user(session_id: str) -> int | None:
    user_id = await redis.get(f"session:{session_id}")

    return int(user_id) if user_id is not None else None


async def delete_session(session_id: str):
    await redis.delete(f"session:{session_id}")