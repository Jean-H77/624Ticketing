from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.event import Event
from models.ticket_type import TicketType
from models.venue import Venue


def list_events(db: Session) -> list[Event]:
    stmt = (
        select(Event)
        .order_by(Event.start_time)
    )
    return list(db.scalars(stmt).all())


def get_event(db: Session, event_id: int) -> Event | None:
    return db.get(Event, event_id)


def get_venue(db: Session, venue_id: int) -> Venue | None:
    return db.get(Venue, venue_id)


def list_venues(db: Session) -> list[Venue]:
    stmt = select(Venue).order_by(Venue.name)
    return list(db.scalars(stmt).all())


def list_ticket_types_for_event(
    db: Session,
    event_id: int,
) -> list[TicketType]:
    stmt = (
        select(TicketType)
        .where(TicketType.event_id == event_id)
        .order_by(TicketType.price)
    )
    return list(db.scalars(stmt).all())


def get_ticket_type(db: Session, ticket_type_id: int) -> TicketType | None:
    return db.get(TicketType, ticket_type_id)


def create_event(
    db: Session,
    *,
    venue_id: int,
    title: str,
    start_time: datetime,
    end_time: datetime,
    status: str,
) -> Event:
    event = Event(
        venue_id=venue_id,
        title=title,
        start_time=start_time,
        end_time=end_time,
        status=status,
    )
    db.add(event)
    return event


def update_event(db: Session, event: Event, changes: dict) -> Event:
    for field, value in changes.items():
        setattr(event, field, value)
    db.add(event)
    return event


def create_ticket_type(
    db: Session,
    *,
    event_id: int,
    name: str,
    price: Decimal,
    total_quantity: int,
    available_quantity: int,
) -> TicketType:
    ticket_type = TicketType(
        event_id=event_id,
        name=name,
        price=price,
        total_quantity=total_quantity,
        available_quantity=available_quantity,
    )
    db.add(ticket_type)
    return ticket_type


def update_ticket_type(
    db: Session,
    ticket_type: TicketType,
    changes: dict,
) -> TicketType:
    for field, value in changes.items():
        setattr(ticket_type, field, value)
    db.add(ticket_type)
    return ticket_type
