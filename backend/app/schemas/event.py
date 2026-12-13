
from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    field_validator
)

from app.core.clock import to_naive_utc


class Category(str, Enum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"


class EventCreate(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: Category
    date_time: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("date_time")
    @classmethod
    def normalize_date_time(cls, value: datetime) -> datetime:
        return to_naive_utc(value)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int


class EventUpdate(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    event_code: str | None = Field(
        default=None, min_length=1, max_length=50
    )
    name: str | None = Field(
        default=None, min_length=1, max_length=200
    )
    venue: str | None = Field(
        default=None, min_length=1, max_length=200
    )
    category: Category | None = None
    date_time: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("date_time")
    @classmethod
    def normalize_date_time(
        cls, value: datetime | None
    ) -> datetime | None:
        return to_naive_utc(value) if value else value


class AddSeatsRequest(BaseModel):
    seats: StrictInt = Field(ge=1)
