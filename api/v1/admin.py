from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.demo import DEMO_EVENT_ID, DEMO_TICKET_TYPE_ID
from dependencies.auth import require_admin
from models.user import User
from schemas.admin import (
    EventCreate,
    EventUpdate,
    TicketTypeCreate,
    TicketTypeUpdate,
    VenueOption,
)
from schemas.event import EventSummary, TicketTypeSummary
from services import admin_service

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)

DbSession = Annotated[Session, Depends(get_db)]
AdminUser = Annotated[User, Depends(require_admin)]
EventIdPath = Annotated[int, Path(ge=1, examples=[DEMO_EVENT_ID])]
TicketTypeIdPath = Annotated[int, Path(ge=1, examples=[DEMO_TICKET_TYPE_ID])]


@router.get(
    "/venues",
    response_model=list[VenueOption],
    summary="List venues (admin)",
)
def list_venues(admin: AdminUser, db: DbSession):
    return admin_service.list_venues(db)


@router.post(
    "/events",
    response_model=EventSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Create event",
)
def create_event(data: EventCreate, admin: AdminUser, db: DbSession):
    """Create and publish/manage events (Postgres)."""
    return admin_service.create_event(db, data)


@router.patch(
    "/events/{event_id}",
    response_model=EventSummary,
    summary="Update event",
)
def update_event(
    event_id: EventIdPath,
    data: EventUpdate,
    admin: AdminUser,
    db: DbSession,
):
    return admin_service.update_event(db, event_id, data)


@router.post(
    "/events/{event_id}/ticket-types",
    response_model=TicketTypeSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Create ticket type",
)
def create_ticket_type(
    event_id: EventIdPath,
    data: TicketTypeCreate,
    admin: AdminUser,
    db: DbSession,
):
    """Manage ticket types for an event."""
    return admin_service.create_ticket_type(db, event_id, data)


@router.patch(
    "/ticket-types/{ticket_type_id}",
    response_model=TicketTypeSummary,
    summary="Update ticket type",
)
def update_ticket_type(
    ticket_type_id: TicketTypeIdPath,
    data: TicketTypeUpdate,
    admin: AdminUser,
    db: DbSession,
):
    return admin_service.update_ticket_type(db, ticket_type_id, data)


@router.get(
    "/inventory",
    summary="Monitor ticket inventory",
)
def monitor_inventory(
    admin: AdminUser,
    db: DbSession,
    event_id: int | None = Query(
        default=None,
        ge=1,
        examples=[DEMO_EVENT_ID],
        description="Optional filter; omit for all events",
    ),
):
    return admin_service.monitor_inventory(db, event_id)


@router.get(
    "/sales",
    summary="Review ticket sales",
)
def review_sales(admin: AdminUser, db: DbSession):
    return admin_service.review_sales(db)


@router.get(
    "/activity",
    summary="Analyze event activity",
)
async def analyze_activity(
    admin: AdminUser,
    db: DbSession,
    sales_threshold: int = Query(default=3, ge=0, examples=[3]),
):
    return await admin_service.analyze_activity(db, sales_threshold)
