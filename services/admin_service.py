from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from repositories import analytics_repository as analytics
from repositories import event_repository
from schemas.admin import (
    EventCreate,
    EventUpdate,
    TicketTypeCreate,
    TicketTypeUpdate,
    VenueOption,
)
from schemas.event import EventSummary, TicketTypeSummary
from services import cache_service
from services.event_service import _to_summary
from services import trending_service


def list_venues(db: Session) -> list[VenueOption]:
    return [
        VenueOption.model_validate(venue)
        for venue in event_repository.list_venues(db)
    ]


def create_event(db: Session, data: EventCreate) -> EventSummary:
    if event_repository.get_venue(db, data.venue_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found",
        )

    event = event_repository.create_event(
        db,
        venue_id=data.venue_id,
        title=data.title,
        start_time=data.start_time,
        end_time=data.end_time,
        status=data.status,
    )

    try:
        db.commit()
        db.refresh(event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not create event",
        )

    return _to_summary(db, event)


def update_event(
    db: Session,
    event_id: int,
    data: EventUpdate,
) -> EventSummary:
    event = event_repository.get_event(db, event_id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    changes = data.model_dump(exclude_unset=True, exclude_none=True)

    if "venue_id" in changes:
        if event_repository.get_venue(db, changes["venue_id"]) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Venue not found",
            )

    start_time = changes.get("start_time", event.start_time)
    end_time = changes.get("end_time", event.end_time)
    if end_time <= start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_time must be after start_time",
        )

    event_repository.update_event(db, event, changes)

    try:
        db.commit()
        db.refresh(event)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not update event",
        )

    cache_service.invalidate_event_cache(event_id)
    return _to_summary(db, event)


def create_ticket_type(
    db: Session,
    event_id: int,
    data: TicketTypeCreate,
) -> TicketTypeSummary:
    if event_repository.get_event(db, event_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    ticket_type = event_repository.create_ticket_type(
        db,
        event_id=event_id,
        name=data.name,
        price=data.price,
        total_quantity=data.total_quantity,
        available_quantity=data.available_quantity,
    )

    try:
        db.commit()
        db.refresh(ticket_type)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket type name already exists for this event",
        )

    cache_service.invalidate_event_cache(event_id)
    return TicketTypeSummary.model_validate(ticket_type)


def update_ticket_type(
    db: Session,
    ticket_type_id: int,
    data: TicketTypeUpdate,
) -> TicketTypeSummary:
    ticket_type = event_repository.get_ticket_type(db, ticket_type_id)
    if ticket_type is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket type not found",
        )

    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    total = changes.get("total_quantity", ticket_type.total_quantity)
    available = changes.get(
        "available_quantity", ticket_type.available_quantity
    )

    if available > total:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="available_quantity cannot exceed total_quantity",
        )

    event_repository.update_ticket_type(db, ticket_type, changes)

    try:
        db.commit()
        db.refresh(ticket_type)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ticket type update conflicts with an existing record",
        )

    cache_service.invalidate_event_cache(ticket_type.event_id)
    return TicketTypeSummary.model_validate(ticket_type)


def monitor_inventory(db: Session, event_id: int | None = None):
    if event_id is not None and event_repository.get_event(db, event_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    return {
        "event_id": event_id,
        "ticket_types": analytics.inventory_by_ticket_type(db, event_id),
        "event_totals": (
            [analytics.remaining_inventory(db, event_id)]
            if event_id is not None
            else [
                analytics.remaining_inventory(db, event.event_id)
                for event in event_repository.list_events(db)
            ]
        ),
    }


def review_sales(db: Session):
    return {
        "tickets_sold": analytics.tickets_sold_by_event(db),
        "revenue_by_event": analytics.revenue_by_event(db),
        "monthly_revenue": analytics.monthly_revenue(db),
        "top_customers": analytics.top_customers(db, limit=10),
    }


async def analyze_activity(db: Session, sales_threshold: int = 3):
    trending = await trending_service.top_trending(limit=10)
    return {
        "trending_events": [
            {"event_id": event_id, "score": score}
            for event_id, score in trending
        ],
        "high_sales_events": analytics.events_above_sales_threshold(
            db, sales_threshold
        ),
        "tickets_sold": analytics.tickets_sold_by_event(db),
        "monthly_revenue": analytics.monthly_revenue(db),
    }
