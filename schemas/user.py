from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from core.demo import DEMO_EMAIL, DEMO_PASSWORD


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100, examples=["Sam"])
    last_name: str = Field(min_length=1, max_length=100, examples=["Taylor"])
    email: EmailStr = Field(examples=["sam.taylor@example.com"])
    password: str = Field(
        min_length=8,
        max_length=128,
        examples=[DEMO_PASSWORD],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "first_name": "Sam",
                    "last_name": "Taylor",
                    "email": "sam.taylor@example.com",
                    "password": DEMO_PASSWORD,
                }
            ]
        }
    )


class UserUpdate(BaseModel):
    first_name: str | None = Field(
        default=None, min_length=1, max_length=100, examples=["John"]
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=100, examples=["Doe"]
    )
    email: EmailStr | None = Field(default=None, examples=[DEMO_EMAIL])
    password: str | None = Field(
        default=None,
        min_length=8,
        max_length=128,
        examples=[DEMO_PASSWORD],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "first_name": "John",
                    "last_name": "Doe",
                }
            ]
        }
    )


class UserResponse(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
