from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from repositories import event_repository
from schemas.event import EventSummary, TicketTypeSummary, VenueSummary


def _to_summary(db: Session, event) -> EventSummary:
    venue = event_repository.get_venue(db, event.venue_id)
    ticket_types = event_repository.list_ticket_types_for_event(
        db, event.event_id
    )

    return EventSummary(
        event_id=event.event_id,
        title=event.title,
        status=event.status,
        start_time=event.start_time,
        end_time=event.end_time,
        venue=VenueSummary.model_validate(venue) if venue else None,
        ticket_types=[
            TicketTypeSummary.model_validate(tt) for tt in ticket_types
        ],
    )


def list_events(db: Session) -> list[EventSummary]:
    events = event_repository.list_events(db)
    return [_to_summary(db, event) for event in events]


def get_event(db: Session, event_id: int) -> EventSummary:
    event = event_repository.get_event(db, event_id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    return _to_summary(db, event)
