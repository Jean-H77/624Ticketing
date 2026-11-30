from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5, examples=[5])
    comment: str = Field(
        min_length=1,
        max_length=1000,
        examples=["Great event — would go again"],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "rating": 5,
                    "comment": "Great event — would go again",
                }
            ]
        }
    )


class EventContentResponse(BaseModel):
    eventId: int
    title: str | None = None
    content: dict[str, Any]

    model_config = ConfigDict(extra="allow")
