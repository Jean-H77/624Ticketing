from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.user import User
from schemas.user import UserCreate, UserUpdate
from repositories import user_repository
from core.security import hash_password


def get_users(db: Session) -> list[User]:
    return user_repository.get_all(db)


def get_user(db: Session, user_id: int) -> User:
    user = user_repository.get_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


def create_user(db: Session, data: UserCreate) -> User:
    existing_user = user_repository.get_by_email(
        db, str(data.email)
    )

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    user = user_repository.create(
        db=db,
        first_name=data.first_name,
        last_name=data.last_name,
        email=str(data.email),
        password_hash=hash_password(data.password)
    )

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User conflicts with an existing record"
        )

    return user


def update_user(
    db: Session,
    user_id: int,
    data: UserUpdate
) -> User:
    user = get_user(db, user_id)

    changes = data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if "password" in changes:
        changes["password_hash"] = hash_password(
            changes.pop("password")
        )

    user_repository.update(db, user, changes)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User update conflicts with an existing record"
        )

    return user