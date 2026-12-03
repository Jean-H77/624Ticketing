from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyCookie
from sqlalchemy.orm import Session

from core.database import get_db
from models.user import ROLE_ADMIN, User
from repositories import user_repository
from services.session_service import get_session_user

# Declares cookie auth in OpenAPI so protected routes show a lock.
# After POST /auth/login, the browser cookie is sent automatically.
session_cookie = APIKeyCookie(name="session_id", auto_error=False)


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    session_id: Annotated[str | None, Depends(session_cookie)] = None,
) -> User:
    cookie_value = session_id or request.cookies.get("session_id")

    if not cookie_value:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated — POST /api/v1/auth/login first",
        )

    user_id = await get_session_user(cookie_value)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Session expired or invalid — log in again",
        )

    user = user_repository.get_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User no longer exists",
        )

    return user


async def require_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if current_user.role != ROLE_ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Admin role required",
        )
    return current_user
