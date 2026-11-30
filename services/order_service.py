import uuid
from datetime import datetime, timezone
from typing import cast

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.event import Event
from models.order import Order, OrderItem
from models.ticket_type import TicketType
from models.payment import Payment
from models.ticket import Ticket

from schemas.order import PurchaseResponse
from services.cache_service import invalidate_event_cache


def purchase_tickets(
    db: Session,
    user_id: int,
    ticket_type_id: int,
    quantity: int
) -> PurchaseResponse:

    if quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Quantity must be greater than zero"
        )

    try:
        stmt = (
            select(TicketType)
            .where(TicketType.ticket_type_id == ticket_type_id)
            .with_for_update()
        )

        ticket_type = cast(
            TicketType | None,
            db.scalar(stmt)
        )

        if ticket_type is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket type not found"
            )

        event = cast(
            Event | None,
            db.get(Event, ticket_type.event_id)
        )

        if event is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        if event.status != "published":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Event is not available for purchase"
            )

        if ticket_type.available_quantity < quantity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Not enough tickets available"
            )

        total_amount = ticket_type.price * quantity

        order = Order(
            user_id=user_id,
            status="pending",
            total_amount=total_amount
        )

        db.add(order)
        db.flush()

        order_item = OrderItem(
            order_id=order.order_id,
            ticket_type_id=ticket_type_id,
            quantity=quantity,
            unit_price=ticket_type.price
        )

        db.add(order_item)
        db.flush()

        ticket_type.available_quantity -= quantity

        payment = Payment(
            order_id=order.order_id,
            amount=total_amount,
            payment_method="demo",
            status="completed",
            transaction_reference=f"DEMO-{uuid.uuid4().hex}",
            paid_at=datetime.now(timezone.utc)
        )

        db.add(payment)

        ticket_codes: list[str] = []

        for _ in range(quantity):
            code = f"TKT-{uuid.uuid4().hex}"

            ticket = Ticket(
                order_item_id=order_item.order_item_id,
                ticket_code=code,
                status="valid"
            )

            db.add(ticket)
            ticket_codes.append(code)

        order.status = "paid"
        order_id = order.order_id
        event_id = ticket_type.event_id

        db.commit()

        # Inventory changed — drop stale Redis event summary
        invalidate_event_cache(event_id)

        return PurchaseResponse(
            order_id=order_id,
            status="paid",
            total_amount=total_amount,
            ticket_codes=ticket_codes
        )

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Purchase failed due to a database constraint"
        ) from exc

    except Exception:
        db.rollback()
        raise