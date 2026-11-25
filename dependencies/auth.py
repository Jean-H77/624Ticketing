from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from core.database import get_db
from models.user import User
from repositories import user_repository
from services.session_service import get_session_user


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> User:

    # Read browser cookie
    session_id = request.cookies.get("session_id")

    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    # Retrieve user ID from Redis
    user_id = await get_session_user(session_id)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Session expired or invalid"
        )

    # Retrieve user from PostgreSQL
    user = user_repository.get_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User no longer exists"
        )

    return user