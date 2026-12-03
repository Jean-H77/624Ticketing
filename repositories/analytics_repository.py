
from sqlalchemy import Date, case, func, select
from sqlalchemy.orm import Session

from models import (
    User,
    Venue,
    Event,
    TicketType,
    Order,
    OrderItem,
    Ticket,
)


def rows(db: Session, stmt):
    """Convert SQLAlchemy query results into dictionaries."""
    return [
        dict(row)
        for row in db.execute(stmt).mappings().all()
    ]


# QUERY 1
# Find all events at a particular venue.
def events_at_venue(db: Session, venue_id: int):
    stmt = (
        select(
            Event.event_id,
            Event.title,
            Event.start_time,
            Event.end_time,
            Venue.name.label("venue_name")
        )
        .join(Venue, Event.venue_id == Venue.venue_id)
        .where(Venue.venue_id == venue_id)
        .order_by(Event.start_time)
    )

    return rows(db, stmt)


# QUERY 2
# Find all tickets purchased by a particular user.
# Joins six tables.
def tickets_by_user(db: Session, user_id: int):
    stmt = (
        select(
            Order.order_id,
            Ticket.ticket_id,
            Ticket.ticket_code,
            Ticket.status.label("ticket_status"),
            Event.title.label("event_title"),
            TicketType.name.label("ticket_type"),
            Order.order_date
        )
        .select_from(User)
        .join(Order, Order.user_id == User.user_id)
        .join(
            OrderItem,
            OrderItem.order_id == Order.order_id
        )
        .join(
            Ticket,
            Ticket.order_item_id == OrderItem.order_item_id
        )
        .join(
            TicketType,
            TicketType.ticket_type_id == OrderItem.ticket_type_id
        )
        .join(
            Event,
            Event.event_id == TicketType.event_id
        )
        .where(
            User.user_id == user_id,
            Order.status == "paid"
        )
        .order_by(Order.order_date.desc(), Ticket.ticket_id)
    )

    return rows(db, stmt)


# QUERY 3
# Calculate total tickets sold for every event.
# Includes events with zero sales.
def tickets_sold_by_event(db: Session):
    sold = func.coalesce(
        func.sum(
            case(
                (Order.status == "paid", OrderItem.quantity),
                else_=0
            )
        ),
        0
    ).label("tickets_sold")

    stmt = (
        select(Event.event_id, Event.title, sold)
        .outerjoin(
            TicketType,
            TicketType.event_id == Event.event_id
        )
        .outerjoin(
            OrderItem,
            OrderItem.ticket_type_id == TicketType.ticket_type_id
        )
        .outerjoin(
            Order,
            Order.order_id == OrderItem.order_id
        )
        .group_by(Event.event_id, Event.title)
        .order_by(sold.desc(), Event.event_id)
    )

    return rows(db, stmt)


# QUERY 4
# Determine remaining ticket inventory for an event.
def remaining_inventory(db: Session, event_id: int):
    stmt = (
        select(
            Event.event_id,
            Event.title,
            func.coalesce(
                func.sum(TicketType.total_quantity), 0
            ).label("total_inventory"),
            func.coalesce(
                func.sum(TicketType.available_quantity), 0
            ).label("remaining_inventory")
        )
        .outerjoin(
            TicketType,
            TicketType.event_id == Event.event_id
        )
        .where(Event.event_id == event_id)
        .group_by(Event.event_id, Event.title)
    )

    result = db.execute(stmt).mappings().one_or_none()
    return dict(result) if result else None


def inventory_by_ticket_type(db: Session, event_id: int | None = None):
    stmt = (
        select(
            Event.event_id,
            Event.title,
            TicketType.ticket_type_id,
            TicketType.name.label("ticket_type"),
            TicketType.price,
            TicketType.total_quantity,
            TicketType.available_quantity,
            (
                TicketType.total_quantity - TicketType.available_quantity
            ).label("sold_quantity"),
        )
        .join(TicketType, TicketType.event_id == Event.event_id)
        .order_by(Event.event_id, TicketType.price)
    )
    if event_id is not None:
        stmt = stmt.where(Event.event_id == event_id)
    return rows(db, stmt)


# QUERY 5
# Calculate total ticket revenue for each event.
# Uses historical order-item prices.
def revenue_by_event(db: Session):
    revenue = func.coalesce(
        func.sum(
            case(
                (
                    Order.status == "paid",
                    OrderItem.quantity * OrderItem.unit_price
                ),
                else_=0
            )
        ),
        0
    ).label("total_revenue")

    stmt = (
        select(Event.event_id, Event.title, revenue)
        .outerjoin(
            TicketType,
            TicketType.event_id == Event.event_id
        )
        .outerjoin(
            OrderItem,
            OrderItem.ticket_type_id == TicketType.ticket_type_id
        )
        .outerjoin(
            Order,
            Order.order_id == OrderItem.order_id
        )
        .group_by(Event.event_id, Event.title)
        .order_by(revenue.desc(), Event.event_id)
    )

    return rows(db, stmt)


# QUERY 6
# Identify customers who purchased the most tickets.
def top_customers(db: Session, limit: int = 10):
    purchased = func.sum(
        OrderItem.quantity
    ).label("tickets_purchased")

    stmt = (
        select(
            User.user_id,
            User.first_name,
            User.last_name,
            User.email,
            purchased
        )
        .join(Order, Order.user_id == User.user_id)
        .join(
            OrderItem,
            OrderItem.order_id == Order.order_id
        )
        .where(Order.status == "paid")
        .group_by(
            User.user_id,
            User.first_name,
            User.last_name,
            User.email
        )
        .order_by(purchased.desc(), User.user_id)
        .limit(limit)
    )

    return rows(db, stmt)


# QUERY 7
# Find events whose ticket sales exceed a threshold.
def events_above_sales_threshold(
    db: Session,
    threshold: int
):
    sold = func.sum(
        OrderItem.quantity
    ).label("tickets_sold")

    stmt = (
        select(Event.event_id, Event.title, sold)
        .join(
            TicketType,
            TicketType.event_id == Event.event_id
        )
        .join(
            OrderItem,
            OrderItem.ticket_type_id == TicketType.ticket_type_id
        )
        .join(
            Order,
            Order.order_id == OrderItem.order_id
        )
        .where(Order.status == "paid")
        .group_by(Event.event_id, Event.title)
        .having(func.sum(OrderItem.quantity) > threshold)
        .order_by(sold.desc(), Event.event_id)
    )

    return rows(db, stmt)


# QUERY 8
# Calculate monthly ticket revenue in UTC.
def monthly_revenue(db: Session):
    month = func.date_trunc(
        "month",
        func.timezone("UTC", Order.order_date)
    ).cast(Date).label("revenue_month")

    revenue = func.sum(
        OrderItem.quantity * OrderItem.unit_price
    ).label("monthly_revenue")

    stmt = (
        select(month, revenue)
        .join(
            OrderItem,
            OrderItem.order_id == Order.order_id
        )
        .where(Order.status == "paid")
        .group_by(month)
        .order_by(month)
    )

    return rows(db, stmt)
