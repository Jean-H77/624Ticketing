from fastapi import APIRouter, Depends, HTTPException, Response, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from core.database import get_db
from repositories import user_repository
from services.session_service import (
    create_session,
    delete_session,
    SESSION_TTL
)
from core.security import verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    email: EmailStr = Field(examples=["example@example.com"])
    password: str = Field(examples=["DemoPass123!"])

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "email": "example@example.com",
                    "password": "DemoPass123!",
                }
            ]
        }
    )


@router.post(
    "/login",
    summary="Login",
    description=(
        "Logs in the demo user by default. "
        "Example body is prefilled with example@example.com / DemoPass123!. "
        "After a successful login, Swagger sends the session cookie automatically."
    ),
)
async def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    # Find user in PostgreSQL
    user = user_repository.get_by_email(db, str(data.email))

    if not user or not verify_password(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Create Redis session
    session_id = await create_session(user.user_id)

    # Store session ID in browser cookie
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=False,  # True in production with HTTPS
        samesite="lax",
        max_age=SESSION_TTL
    )

    return {"message": "Login successful"}


@router.post("/logout")
async def logout(request: Request, response: Response):
    session_id = request.cookies.get("session_id")

    if session_id:
        await delete_session(session_id)

    response.delete_cookie(
        key="session_id",
        samesite="lax"
    )

    return {"message": "Logged out successfully"}