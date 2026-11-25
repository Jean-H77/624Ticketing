
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from core.database import get_db
from dependencies.auth import get_current_user
from models.user import User
from repositories import analytics_repository as analytics


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


# Query 1
@router.get("/venues/{venue_id}/events")
def events_at_venue(
    venue_id: int,
    db: Session = Depends(get_db)
):
    return analytics.events_at_venue(db, venue_id)


# Query 2 - own tickets only
@router.get("/users/me/tickets")
def my_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return analytics.tickets_by_user(
        db, current_user.user_id
    )


# Query 3
@router.get("/tickets-sold")
def tickets_sold(db: Session = Depends(get_db)):
    return analytics.tickets_sold_by_event(db)


# Query 4
@router.get("/events/{event_id}/inventory")
def inventory(
    event_id: int,
    db: Session = Depends(get_db)
):
    result = analytics.remaining_inventory(db, event_id)

    if result is None:
        raise HTTPException(404, "Event not found")

    return result


# Query 5
@router.get("/event-revenue")
def event_revenue(db: Session = Depends(get_db)):
    return analytics.revenue_by_event(db)


# Query 6
@router.get("/top-customers")
def top_customers(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return analytics.top_customers(db, limit)


# Query 7
@router.get("/high-sales")
def high_sales(
    threshold: int = Query(default=3, ge=0),
    db: Session = Depends(get_db)
):
    return analytics.events_above_sales_threshold(
        db, threshold
    )


# Query 8
@router.get("/monthly-revenue")
def monthly_revenue(db: Session = Depends(get_db)):
    return analytics.monthly_revenue(db)
