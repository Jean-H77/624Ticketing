from typing import Any

from repositories import event_content_repository as repo


def build_event_content_documents(
    event_ids: dict[str, int],
    user_ids: dict[str, int],
) -> list[dict[str, Any]]:
    """
    Intentionally different shapes per event type to show
    MongoDB's flexible document model.
    """
    concert_id = event_ids["indie_rock"]
    conference_id = event_ids["ai_conference"]
    sports_id = event_ids["soccer"]
    workshop_id = event_ids["python_workshop"]

    john_id = user_ids["john"]
    maria_id = user_ids["maria"]
    jordan_id = user_ids["jordan"]

    return [
        # Concert shape — performers / genres / ageRestriction
        {
            "eventId": concert_id,
            "title": "Indie Rock Night",
            "eventKind": "concert",
            "performers": ["The Neon Waves", "Harbor Lights"],
            "genres": ["Rock", "Alternative", "Indie"],
            "ageRestriction": 18,
            "setlistPreview": ["Opening Jam", "Midnight Drive"],
            "reviews": [
                {
                    "userId": john_id,
                    "rating": 5,
                    "comment": "Amazing energy and sound",
                },
                {
                    "userId": jordan_id,
                    "rating": 4,
                    "comment": "Great night, long merch line",
                },
            ],
        },
        # Conference shape — tags / speakers / schedule / reviews
        {
            "eventId": conference_id,
            "title": "AI and Data Science Conference",
            "eventKind": "conference",
            "tags": ["AI", "Data Science", "Machine Learning"],
            "speakers": [
                {
                    "name": "Maria Chen",
                    "organization": "TechAI",
                    "topics": ["Generative AI", "RAG"],
                },
                {
                    "name": "Sam Ortiz",
                    "organization": "DataLab",
                    "topics": ["Feature Stores", "MLOps"],
                },
            ],
            "schedule": [
                {
                    "time": "09:00",
                    "session": "Opening Keynote",
                    "room": "Grand Ballroom",
                },
                {
                    "time": "11:00",
                    "session": "RAG in Production",
                    "room": "Room B",
                },
            ],
            "reviews": [
                {
                    "userId": maria_id,
                    "rating": 5,
                    "comment": "Excellent conference",
                },
                {
                    "userId": john_id,
                    "rating": 4,
                    "comment": "Strong talks, busy hallway track",
                },
            ],
        },
        # Sports shape — teams / league / no reviews yet
        {
            "eventId": sports_id,
            "title": "Campus Soccer Finals",
            "eventKind": "sports",
            "sport": "soccer",
            "teams": ["Matadors", "Otters"],
            "league": "CSUN Intramural",
            "venueNotes": "Outdoor pitch, bring sunscreen",
            "reviews": [],
        },
        # Workshop shape — instructors / prerequisites / materials
        {
            "eventId": workshop_id,
            "title": "Python Workshop",
            "eventKind": "workshop",
            "tags": ["Python", "Technology", "Beginner"],
            "instructors": [
                {
                    "name": "Alex Kim",
                    "focus": "Python fundamentals",
                }
            ],
            "prerequisites": ["Laptop", "Python 3 installed"],
            "materialsUrl": "https://example.com/python-workshop",
            "schedule": [
                {
                    "time": "10:00",
                    "session": "Syntax and tooling",
                    "room": "Lab 101",
                },
                {
                    "time": "13:00",
                    "session": "Build a small API",
                    "room": "Lab 101",
                },
            ],
            "reviews": [
                {
                    "userId": jordan_id,
                    "rating": 5,
                    "comment": "Hands-on and clear",
                }
            ],
        },
    ]


def seed_event_content(
    event_ids: dict[str, int],
    user_ids: dict[str, int],
    reset: bool = True,
) -> None:
    if reset:
        repo.delete_all()

    repo.ensure_indexes()
    documents = build_event_content_documents(event_ids, user_ids)
    repo.insert_many(documents)
    print(f"MongoDB event_content seeded ({len(documents)} documents).")
