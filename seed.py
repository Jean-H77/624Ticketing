
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import uuid

from core.database import SessionLocal, engine, Base
from core.security import hash_password
from services.mongo_seed import seed_event_content
from services.trending_service import reset_trending_sync

from models import (
    User,
    Venue,
    Category,
    Event,
    EventCategory,
    TicketType,
    Order,
    OrderItem,
    Payment,
    Ticket,
)


def seed_database(reset: bool = False):
    if reset:
        Base.metadata.drop_all(engine)

    Base.metadata.create_all(engine)

    event_ids: dict[str, int] = {}
    user_ids: dict[str, int] = {}

    with SessionLocal() as db:
        with db.begin():
            now = datetime.now(timezone.utc)

            users = [
                User(
                    first_name="John",
                    last_name="Doe",
                    email="example@example.com",
                    password_hash=hash_password("DemoPass123!"),
                    role="customer",
                ),
                User(
                    first_name="Maria",
                    last_name="Chen",
                    email="maria@example.com",
                    password_hash=hash_password("DemoPass123!"),
                    role="customer",
                ),
                User(
                    first_name="Jordan",
                    last_name="Lee",
                    email="jordan@example.com",
                    password_hash=hash_password("DemoPass123!"),
                    role="customer",
                ),
                User(
                    first_name="Ada",
                    last_name="Admin",
                    email="admin@example.com",
                    password_hash=hash_password("DemoPass123!"),
                    role="admin",
                ),
            ]

            db.add_all(users)
            db.flush()

            user_ids = {
                "john": users[0].user_id,
                "maria": users[1].user_id,
                "jordan": users[2].user_id,
                "admin": users[3].user_id,
            }

            venue1 = Venue(
                name="Grand Hall",
                address="123 Main St",
                city="Los Angeles",
                state="CA",
                country="USA",
                capacity=2000
            )

            venue2 = Venue(
                name="Northridge Pavilion",
                address="18111 Nordhoff St",
                city="Northridge",
                state="CA",
                country="USA",
                capacity=800
            )

            venue3 = Venue(
                name="Toronto Convention Centre",
                address="255 Front St W",
                city="Toronto",
                state=None,
                country="Canada",
                capacity=5000
            )

            db.add_all([venue1, venue2, venue3])
            db.flush()

            cat_concert = Category(name="Concert")
            cat_conference = Category(name="Conference")
            cat_sports = Category(name="Sports")
            cat_workshop = Category(name="Workshop")
            cat_tech = Category(name="Technology")
            cat_music = Category(name="Music")

            db.add_all([
                cat_concert,
                cat_conference,
                cat_sports,
                cat_workshop,
                cat_tech,
                cat_music
            ])

            db.flush()

            event1 = Event(
                venue_id=venue1.venue_id,
                title="Indie Rock Night",
                start_time=now + timedelta(days=10),
                end_time=now + timedelta(days=10, hours=3),
                status="published"
            )

            event2 = Event(
                venue_id=venue2.venue_id,
                title="AI and Data Science Conference",
                start_time=now + timedelta(days=20),
                end_time=now + timedelta(days=21),
                status="published"
            )

            event3 = Event(
                venue_id=venue2.venue_id,
                title="Campus Soccer Finals",
                start_time=now + timedelta(days=5),
                end_time=now + timedelta(days=5, hours=2),
                status="published"
            )

            event4 = Event(
                venue_id=venue3.venue_id,
                title="Python Workshop",
                start_time=now + timedelta(days=15),
                end_time=now + timedelta(days=15, hours=4),
                status="published"
            )

            db.add_all([event1, event2, event3, event4])
            db.flush()

            event_ids = {
                "indie_rock": event1.event_id,
                "ai_conference": event2.event_id,
                "soccer": event3.event_id,
                "python_workshop": event4.event_id,
            }

            event_categories = [
                EventCategory(
                    event_id=event1.event_id,
                    category_id=cat_concert.category_id
                ),
                EventCategory(
                    event_id=event1.event_id,
                    category_id=cat_music.category_id
                ),
                EventCategory(
                    event_id=event2.event_id,
                    category_id=cat_conference.category_id
                ),
                EventCategory(
                    event_id=event2.event_id,
                    category_id=cat_tech.category_id
                ),
                EventCategory(
                    event_id=event3.event_id,
                    category_id=cat_sports.category_id
                ),
                EventCategory(
                    event_id=event4.event_id,
                    category_id=cat_workshop.category_id
                ),
                EventCategory(
                    event_id=event4.event_id,
                    category_id=cat_tech.category_id
                )
            ]

            db.add_all(event_categories)

            tt1_ga = TicketType(
                event_id=event1.event_id,
                name="General Admission",
                price=Decimal("45.00"),
                total_quantity=500,
                available_quantity=500
            )

            tt1_vip = TicketType(
                event_id=event1.event_id,
                name="VIP",
                price=Decimal("120.00"),
                total_quantity=100,
                available_quantity=100
            )

            tt2_std = TicketType(
                event_id=event2.event_id,
                name="Standard",
                price=Decimal("75.00"),
                total_quantity=300,
                available_quantity=300
            )

            tt3_ga = TicketType(
                event_id=event3.event_id,
                name="General Admission",
                price=Decimal("20.00"),
                total_quantity=800,
                available_quantity=800
            )

            tt4_std = TicketType(
                event_id=event4.event_id,
                name="Standard",
                price=Decimal("35.00"),
                total_quantity=50,
                available_quantity=50
            )

            db.add_all([
                tt1_ga,
                tt1_vip,
                tt2_std,
                tt3_ga,
                tt4_std
            ])

            db.flush()

            def make_paid_order(user, lines, days_ago=3):
                total = sum(
                    (tt.price * qty for tt, qty in lines),
                    Decimal("0.00")
                )

                order_date = now - timedelta(days=days_ago)

                order = Order(
                    user_id=user.user_id,
                    order_date=order_date,
                    status="paid",
                    total_amount=total
                )

                db.add(order)
                db.flush()

                for ticket_type, quantity in lines:
                    if quantity <= 0:
                        raise ValueError(
                            "Ticket quantity must be positive"
                        )

                    if ticket_type.available_quantity < quantity:
                        raise ValueError(
                            "Not enough tickets available"
                        )

                    ticket_type.available_quantity -= quantity

                    item = OrderItem(
                        order_id=order.order_id,
                        ticket_type_id=ticket_type.ticket_type_id,
                        quantity=quantity,
                        unit_price=ticket_type.price
                    )

                    db.add(item)
                    db.flush()

                    for _ in range(quantity):
                        ticket = Ticket(
                            order_item_id=item.order_item_id,
                            ticket_code=uuid.uuid4().hex.upper(),
                            status="valid"
                        )

                        db.add(ticket)

                payment = Payment(
                    order_id=order.order_id,
                    amount=total,
                    payment_method="card",
                    status="completed",
                    transaction_reference=uuid.uuid4().hex,
                    paid_at=order_date
                )

                db.add(payment)

                return order

            make_paid_order(
                users[0],
                [(tt1_ga, 2), (tt1_vip, 1)],
                days_ago=5
            )

            make_paid_order(
                users[1],
                [(tt2_std, 4)],
                days_ago=40
            )

            make_paid_order(
                users[2],
                [(tt3_ga, 6)],
                days_ago=70
            )

            make_paid_order(
                users[0],
                [(tt4_std, 2)],
                days_ago=15
            )

            make_paid_order(
                users[1],
                [(tt1_ga, 3)],
                days_ago=95
            )

    seed_event_content(
        event_ids=event_ids,
        user_ids=user_ids,
        reset=True,
    )

    # Fresh trending scores for demos after each seed
    reset_trending_sync()

    print("Database seeded successfully!")


if __name__ == "__main__":
    seed_database(reset=True)
