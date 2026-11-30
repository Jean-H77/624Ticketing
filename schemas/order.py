from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from core.demo import DEMO_TICKET_TYPE_ID


class PurchaseRequest(BaseModel):
    ticket_type_id: int = Field(
        gt=0,
        examples=[DEMO_TICKET_TYPE_ID],
    )
    quantity: int = Field(gt=0, le=100, examples=[1])

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "ticket_type_id": DEMO_TICKET_TYPE_ID,
                    "quantity": 1,
                }
            ]
        }
    )


class PurchaseResponse(BaseModel):
    order_id: int
    status: str
    total_amount: Decimal
    ticket_codes: list[str]
