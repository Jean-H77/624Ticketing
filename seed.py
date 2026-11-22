from datetime import datetime, timedelta, timezone
from decimal import Decimal
import uuid

from database import SessionLocal, engine, Base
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

# Make sure tables exist
Base.metadata.create_all(engine)

db = SessionLocal()

try:
    # Clear existing data (dev only) — order matters because of FKs
    db.query(Ticket).delete()
    db.query(Payment).delete()
    db.query(OrderItem).delete()
    db.query(Order).delete()
    db.query(TicketType).delete()
    db.query(EventCategory).delete()
    db.query(Event).delete()
    db.query(Category).delete()
    db.query(Venue).delete()
    db.query(User).delete()
    db.commit()

    # Users
    users = [
        User(
            first_name="Andrew",
            last_name="Boghosian",
            email="andrew@example.com",
            password_hash="hash1",
        ),
        User(
            first_name="Maria",
            last_name="Chen",
            email="maria@example.com",
            password_hash="hash2",
        ),
        User(
            first_name="Jordan",
            last_name="Lee",
            email="jordan@example.com",
            password_hash="hash3",
        ),
    ]
    db.add_all(users)
    db.flush()

    # Venues
    venue1 = Venue(
        name="Grand Hall",
        address="123 Main St",
        city="Los Angeles",
        state="CA",
        country="USA",
        capacity=2000,
    )
    venue2 = Venue(
        name="Northridge Pavilion",
        address="18111 Nordhoff St",
        city="Northridge",
        state="CA",
        country="USA",
        capacity=800,
    )
    venue3 = Venue(
        name="Toronto Convention Centre",
        address="255 Front St W",
        city="Toronto",
        state=None,
        country="Canada",
        capacity=5000,
    )
    db.add_all([venue1, venue2, venue3])
    db.flush()

    # Categories
    cat_concert = Category(name="Concert")
    cat_conference = Category(name="Conference")
    cat_sports = Category(name="Sports")
    cat_workshop = Category(name="Workshop")
    cat_tech = Category(name="Technology")
    cat_music = Category(name="Music")
    db.add_all(
        [cat_concert, cat_conference, cat_sports, cat_workshop, cat_tech, cat_music]
    )
    db.flush()

    now = datetime.now(timezone.utc)

    # Events
    event1 = Event(
        venue_id=venue1.venue_id,
        title="Indie Rock Night",
        start_time=now + timedelta(days=10),
        end_time=now + timedelta(days=10, hours=3),
        status="published",
    )
    event2 = Event(
        venue_id=venue2.venue_id,
        title="AI and Data Science Conference",
        start_time=now + timedelta(days=20),
        end_time=now + timedelta(days=21),
        status="published",
    )
    event3 = Event(
        venue_id=venue2.venue_id,
        title="Campus Soccer Finals",
        start_time=now + timedelta(days=5),
        end_time=now + timedelta(days=5, hours=2),
        status="published",
    )
    event4 = Event(
        venue_id=venue3.venue_id,
        title="Python Workshop",
        start_time=now + timedelta(days=15),
        end_time=now + timedelta(days=15, hours=4),
        status="published",
    )
    db.add_all([event1, event2, event3, event4])
    db.flush()

    # Many-to-many: event <-> categories
    db.add_all(
        [
            EventCategory(event_id=event1.event_id, category_id=cat_concert.category_id),
            EventCategory(event_id=event1.event_id, category_id=cat_music.category_id),
            EventCategory(
                event_id=event2.event_id, category_id=cat_conference.category_id
            ),
            EventCategory(event_id=event2.event_id, category_id=cat_tech.category_id),
            EventCategory(event_id=event3.event_id, category_id=cat_sports.category_id),
            EventCategory(
                event_id=event4.event_id, category_id=cat_workshop.category_id
            ),
            EventCategory(event_id=event4.event_id, category_id=cat_tech.category_id),
        ]
    )

    # Ticket types
    tt1_ga = TicketType(
        event_id=event1.event_id,
        name="General Admission",
        price=Decimal("45.00"),
        total_quantity=500,
        available_quantity=480,
    )
    tt1_vip = TicketType(
        event_id=event1.event_id,
        name="VIP",
        price=Decimal("120.00"),
        total_quantity=100,
        available_quantity=95,
    )
    tt2_std = TicketType(
        event_id=event2.event_id,
        name="Standard",
        price=Decimal("75.00"),
        total_quantity=300,
        available_quantity=270,
    )
    tt3_ga = TicketType(
        event_id=event3.event_id,
        name="General Admission",
        price=Decimal("20.00"),
        total_quantity=800,
        available_quantity=750,
    )
    tt4_std = TicketType(
        event_id=event4.event_id,
        name="Standard",
        price=Decimal("35.00"),
        total_quantity=50,
        available_quantity=40,
    )
    db.add_all([tt1_ga, tt1_vip, tt2_std, tt3_ga, tt4_std])
    db.flush()

    # Helper to create a paid order with items, payment, tickets
    def make_paid_order(user, lines, days_ago=3):
        """
        lines: list of (ticket_type, quantity)
        """
        total = sum(
            (tt.price * qty for tt, qty in lines),
            Decimal("0.00"),
        )
        order = Order(
            user_id=user.user_id,
            order_date=now - timedelta(days=days_ago),
            status="paid",
            total_amount=total,
        )
        db.add(order)
        db.flush()

        for tt, qty in lines:
            item = OrderItem(
                order_id=order.order_id,
                ticket_type_id=tt.ticket_type_id,
                quantity=qty,
                unit_price=tt.price,
            )
            db.add(item)
            db.flush()

            for _ in range(qty):
                db.add(
                    Ticket(
                        order_item_id=item.order_item_id,
                        ticket_code=str(uuid.uuid4())[:8].upper(),
                        status="valid",
                    )
                )

        db.add(
            Payment(
                order_id=order.order_id,
                amount=total,
                payment_method="card",
                status="completed",
                transaction_reference=str(uuid.uuid4()),
                paid_at=now - timedelta(days=days_ago),
            )
        )
        return order

    # Orders — enough variety for the 8 queries
    make_paid_order(users[0], [(tt1_ga, 2), (tt1_vip, 1)], days_ago=5)
    make_paid_order(users[1], [(tt2_std, 4)], days_ago=4)
    make_paid_order(users[2], [(tt3_ga, 6)], days_ago=2)
    make_paid_order(users[0], [(tt4_std, 2)], days_ago=1)
    make_paid_order(users[1], [(tt1_ga, 3)], days_ago=10)

    db.commit()
    print("Seed complete.")
finally:
    db.close()