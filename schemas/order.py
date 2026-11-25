
from decimal import Decimal

from pydantic import BaseModel, Field


class PurchaseRequest(BaseModel):
    ticket_type_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=100)


class PurchaseResponse(BaseModel):
    order_id: int
    status: str
    total_amount: Decimal
    ticket_codes: list[str]
