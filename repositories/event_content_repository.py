from typing import Any

from pymongo import ASCENDING
from pymongo.collection import Collection
from pymongo.results import DeleteResult, InsertManyResult, UpdateResult

from core.mongo import get_event_content_collection


def _collection() -> Collection:
    return get_event_content_collection()


def ensure_indexes() -> list[str]:
    """Create indexes used by content lookups (rubric: indexing)."""
    collection = _collection()
    return [
        collection.create_index(
            [("eventId", ASCENDING)],
            unique=True,
            name="uq_event_content_event_id",
        ),
        collection.create_index([("tags", ASCENDING)], name="ix_event_content_tags"),
        collection.create_index(
            [("reviews.rating", ASCENDING)],
            name="ix_event_content_review_rating",
        ),
        collection.create_index(
            [("genres", ASCENDING)],
            name="ix_event_content_genres",
        ),
    ]


def delete_all() -> DeleteResult:
    return _collection().delete_many({})


def insert_many(documents: list[dict[str, Any]]) -> InsertManyResult:
    return _collection().insert_many(documents)


def find_by_event_id(event_id: int) -> dict[str, Any] | None:
    return _collection().find_one({"eventId": event_id})


def find(
    filter_doc: dict[str, Any],
    projection: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    cursor = _collection().find(filter_doc, projection)
    return list(cursor)


def find_by_tag(tag: str) -> list[dict[str, Any]]:
    return find({"tags": tag})


def find_by_speaker_name(speaker_name: str) -> list[dict[str, Any]]:
    # Dot notation into nested speaker documents
    return find({"speakers.name": speaker_name})


def find_by_min_review_rating(min_rating: int) -> list[dict[str, Any]]:
    # Comparison operator on nested array field
    return find({"reviews.rating": {"$gte": min_rating}})


def find_by_genre(genre: str) -> list[dict[str, Any]]:
    return find({"genres": genre})


def find_nested_combination(
    tag: str,
    room: str,
) -> list[dict[str, Any]]:
    # Boolean $and + nested schedule.room
    return find(
        {
            "$and": [
                {"tags": tag},
                {"schedule.room": room},
            ]
        }
    )


def find_reviews_elem_match(
    min_rating: int,
    user_id: int,
) -> list[dict[str, Any]]:
    return find(
        {
            "reviews": {
                "$elemMatch": {
                    "rating": {"$gte": min_rating},
                    "userId": user_id,
                }
            }
        }
    )


def find_with_projection(tag: str) -> list[dict[str, Any]]:
    return find(
        {"tags": tag},
        {"_id": 0, "eventId": 1, "title": 1, "tags": 1},
    )


def find_age_restriction_lte(max_age: int) -> list[dict[str, Any]]:
    return find({"ageRestriction": {"$lte": max_age}})


def add_review(event_id: int, review: dict[str, Any]) -> UpdateResult:
    return _collection().update_one(
        {"eventId": event_id},
        {"$push": {"reviews": review}},
    )


def set_field(event_id: int, field: str, value: Any) -> UpdateResult:
    return _collection().update_one(
        {"eventId": event_id},
        {"$set": {field: value}},
    )


def pull_review(event_id: int, user_id: int) -> UpdateResult:
    return _collection().update_one(
        {"eventId": event_id},
        {"$pull": {"reviews": {"userId": user_id}}},
    )


def delete_by_event_id(event_id: int) -> DeleteResult:
    return _collection().delete_one({"eventId": event_id})
