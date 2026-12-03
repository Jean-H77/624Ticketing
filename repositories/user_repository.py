from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User


def get_all(db: Session) -> list[User]:
    return list(db.scalars(select(User)).all())


def get_by_id(db: Session, user_id: int) -> User | None:
    stmt = select(User).where(User.user_id == user_id)
    return db.scalar(stmt)


def get_by_email(db: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)

    return db.scalar(statement)


def create(
    db: Session,
    first_name: str,
    last_name: str,
    email: str,
    password_hash: str,
    role: str = "customer",
) -> User:
    user = User(
        first_name=first_name,
        last_name=last_name,
        email=email,
        password_hash=password_hash,
        role=role,
    )

    db.add(user)

    return user


def update(
    db: Session,
    user: User,
    changes: dict
) -> User:
    for field, value in changes.items():
        setattr(user, field, value)

    db.add(user)

    return user