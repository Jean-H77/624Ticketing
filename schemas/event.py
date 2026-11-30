from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class VenueSummary(BaseModel):
    venue_id: int
    name: str
    city: str
    state: str | None
    country: str

    model_config = ConfigDict(from_attributes=True)


class TicketTypeSummary(BaseModel):
    ticket_type_id: int
    name: str
    price: Decimal
    total_quantity: int
    available_quantity: int

    model_config = ConfigDict(from_attributes=True)


class EventSummary(BaseModel):
    event_id: int
    title: str
    status: str
    start_time: datetime
    end_time: datetime
    venue: VenueSummary | None = None
    ticket_types: list[TicketTypeSummary] = []

    model_config = ConfigDict(from_attributes=True)
