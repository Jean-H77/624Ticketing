from typing import Any

from bson import ObjectId
from fastapi import HTTPException, status

from repositories import event_content_repository as repo
from services.cache_service import invalidate_event_cache


def serialize_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    if doc is None:
        return None

    serialized = dict(doc)
    object_id = serialized.get("_id")
    if isinstance(object_id, ObjectId):
        serialized["_id"] = str(object_id)
    return serialized


def serialize_docs(docs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [serialize_doc(doc) for doc in docs if doc is not None]  # type: ignore[misc]


def get_content_or_none(event_id: int) -> dict[str, Any] | None:
    return serialize_doc(repo.find_by_event_id(event_id))


def get_content(event_id: int) -> dict[str, Any]:
    doc = get_content_or_none(event_id)
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event content not found",
        )
    return doc


def add_review(
    event_id: int,
    user_id: int,
    rating: int,
    comment: str,
) -> dict[str, Any]:
    existing = repo.find_by_event_id(event_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event content not found",
        )

    result = repo.add_review(
        event_id,
        {
            "userId": user_id,
            "rating": rating,
            "comment": comment,
        },
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event content not found",
        )

    invalidate_event_cache(event_id)
    return get_content(event_id)


def content_by_tag(tag: str) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_by_tag(tag))


def content_by_speaker(name: str) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_by_speaker_name(name))


def content_by_min_rating(min_rating: int) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_by_min_review_rating(min_rating))


def content_by_genre(genre: str) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_by_genre(genre))


def content_nested(tag: str, room: str) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_nested_combination(tag, room))


def content_elem_match(min_rating: int, user_id: int) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_reviews_elem_match(min_rating, user_id))


def content_projected(tag: str) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_with_projection(tag))


def content_by_age_restriction(max_age: int) -> list[dict[str, Any]]:
    return serialize_docs(repo.find_age_restriction_lte(max_age))
