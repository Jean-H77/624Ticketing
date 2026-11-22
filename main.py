from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import User, Venue, Category, Event, EventCategory, TicketType, Order, OrderItem, Payment, Ticket

Base.metadata.create_all(engine)

app = FastAPI()


class UserCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    password_hash: str


@app.post("/users")
def create_user(request: UserCreate, db: Session = Depends(get_db)):
    user = User(**request.model_dump())

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    return db.scalars(select(User)).all()
