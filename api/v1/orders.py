
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from core.database import get_db
from dependencies.auth import get_current_user
from models.user import User
from schemas.order import PurchaseRequest, PurchaseResponse
from services import order_service


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/purchase",
    response_model=PurchaseResponse,
    status_code=status.HTTP_201_CREATED
)
def purchase_tickets(
    data: PurchaseRequest,
    db: DbSession,
    current_user: CurrentUser
):
    return order_service.purchase_tickets(
        db=db,
        user_id=current_user.user_id,
        ticket_type_id=data.ticket_type_id,
        quantity=data.quantity
    )
