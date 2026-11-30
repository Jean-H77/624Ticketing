
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.demo import DEMO_USER_ID
from models.user import User
from schemas.user import UserCreate, UserUpdate, UserResponse
from services import user_service
from dependencies.auth import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
UserIdPath = Annotated[
    int,
    Path(
        ge=1,
        examples=[DEMO_USER_ID],
        description="Demo user id is 1 after seed",
    ),
]


# Register a new user (public)
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(data: UserCreate, db: DbSession):
    return user_service.create_user(db, data)


# Get currently authenticated user
@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(current_user: CurrentUser):
    return current_user


# Update currently authenticated user
@router.patch(
    "/me",
    response_model=UserResponse
)
def update_my_profile(
    data: UserUpdate,
    current_user: CurrentUser,
    db: DbSession
):
    return user_service.update_user(
        db,
        current_user.user_id,
        data
    )


# Get user by ID (own profile only)
@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: UserIdPath,
    current_user: CurrentUser,
    db: DbSession
):
    if current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return user_service.get_user(db, user_id)


# Update user by ID (own profile only)
@router.patch(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: UserIdPath,
    data: UserUpdate,
    current_user: CurrentUser,
    db: DbSession
):
    if current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return user_service.update_user(
        db,
        user_id,
        data
    )
