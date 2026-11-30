from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from core.demo import DEMO_EVENT_ID, DEMO_USER_ID
from dependencies.auth import get_current_user
from models.user import User
from schemas.event_content import ReviewCreate
from services import event_content_service as content_service

router = APIRouter(
    prefix="/content",
    tags=["Event Content (MongoDB)"],
)

CurrentUser = Annotated[User, Depends(get_current_user)]
EventIdPath = Annotated[
    int,
    Path(ge=1, examples=[DEMO_EVENT_ID]),
]


@router.get("/events/{event_id}")
def get_event_content(event_id: EventIdPath):
    """GET event flexible content from MongoDB event_content."""
    return content_service.get_content(event_id)


@router.post(
    "/events/{event_id}/reviews",
    status_code=status.HTTP_201_CREATED,
)
def add_event_review(
    event_id: EventIdPath,
    data: ReviewCreate,
    current_user: CurrentUser,
):
    """Push a review into the event's reviews array ($push)."""
    return content_service.add_review(
        event_id=event_id,
        user_id=current_user.user_id,
        rating=data.rating,
        comment=data.comment,
    )


@router.get("/by-tag")
def by_tag(tag: str = Query(default="AI", min_length=1, examples=["AI"])):
    """Find events containing a particular tag (array match)."""
    return content_service.content_by_tag(tag)


@router.get("/by-speaker")
def by_speaker(
    name: str = Query(
        default="Maria Chen",
        min_length=1,
        examples=["Maria Chen"],
    ),
):
    """Find events featuring a speaker (dot notation)."""
    return content_service.content_by_speaker(name)


@router.get("/by-rating")
def by_rating(min_rating: int = Query(default=4, ge=1, le=5, examples=[4])):
    """Find events with reviews above a rating (comparison)."""
    return content_service.content_by_min_rating(min_rating)


@router.get("/by-genre")
def by_genre(genre: str = Query(default="Rock", min_length=1, examples=["Rock"])):
    """Find concerts belonging to a genre (array match)."""
    return content_service.content_by_genre(genre)


@router.get("/nested")
def nested(
    tag: str = Query(default="AI", min_length=1, examples=["AI"]),
    room: str = Query(
        default="Grand Ballroom",
        min_length=1,
        examples=["Grand Ballroom"],
    ),
):
    """Boolean $and with nested schedule.room."""
    return content_service.content_nested(tag, room)


@router.get("/elem-match")
def elem_match(
    min_rating: int = Query(default=5, ge=1, le=5, examples=[5]),
    user_id: int = Query(default=DEMO_USER_ID, ge=1, examples=[DEMO_USER_ID]),
):
    """$elemMatch on reviews array."""
    return content_service.content_elem_match(min_rating, user_id)


@router.get("/projected")
def projected(tag: str = Query(default="AI", min_length=1, examples=["AI"])):
    """Projection: only eventId, title, tags."""
    return content_service.content_projected(tag)


@router.get("/by-age-restriction")
def by_age_restriction(max_age: int = Query(default=18, ge=0, examples=[18])):
    """Comparison on concert ageRestriction field."""
    return content_service.content_by_age_restriction(max_age)
