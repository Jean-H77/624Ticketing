from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from core.demo import DEMO_VENUE_ID


class EventCreate(BaseModel):
    venue_id: int = Field(ge=1, examples=[DEMO_VENUE_ID])
    title: str = Field(min_length=1, max_length=200, examples=["Spring Jazz Night"])
    start_time: datetime = Field(examples=["2026-05-01T19:00:00Z"])
    end_time: datetime = Field(examples=["2026-05-01T22:00:00Z"])
    status: str = Field(
        default="draft",
        examples=["draft"],
        description="draft | published | cancelled",
    )

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        if self.status not in {"draft", "published", "cancelled"}:
            raise ValueError("status must be draft, published, or cancelled")
        return self


class EventUpdate(BaseModel):
    venue_id: int | None = Field(default=None, ge=1, examples=[DEMO_VENUE_ID])
    title: str | None = Field(
        default=None, min_length=1, max_length=200, examples=["Spring Jazz Night"]
    )
    start_time: datetime | None = Field(
        default=None, examples=["2026-05-01T19:00:00Z"]
    )
    end_time: datetime | None = Field(
        default=None, examples=["2026-05-01T22:00:00Z"]
    )
    status: str | None = Field(
        default=None,
        examples=["published"],
        description="draft | published | cancelled",
    )

    @model_validator(mode="after")
    def validate_status(self):
        if self.status is not None and self.status not in {
            "draft",
            "published",
            "cancelled",
        }:
            raise ValueError("status must be draft, published, or cancelled")
        return self


class TicketTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["General Admission"])
    price: Decimal = Field(ge=0, examples=["35.00"])
    total_quantity: int = Field(ge=1, examples=[200])
    available_quantity: int | None = Field(
        default=None,
        ge=0,
        examples=[200],
        description="Defaults to total_quantity when omitted",
    )

    @model_validator(mode="after")
    def available_defaults(self):
        available = (
            self.total_quantity
            if self.available_quantity is None
            else self.available_quantity
        )
        if available > self.total_quantity:
            raise ValueError("available_quantity cannot exceed total_quantity")
        self.available_quantity = available
        return self


class TicketTypeUpdate(BaseModel):
    name: str | None = Field(
        default=None, min_length=1, max_length=100, examples=["VIP"]
    )
    price: Decimal | None = Field(default=None, ge=0, examples=["99.00"])
    total_quantity: int | None = Field(default=None, ge=1, examples=[250])
    available_quantity: int | None = Field(default=None, ge=0, examples=[180])


class VenueOption(BaseModel):
    venue_id: int
    name: str
    city: str
    state: str | None
    country: str
    capacity: int

    model_config = ConfigDict(from_attributes=True)
