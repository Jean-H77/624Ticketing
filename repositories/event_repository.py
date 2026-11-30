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
