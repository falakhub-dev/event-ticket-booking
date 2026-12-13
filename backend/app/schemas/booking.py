
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictInt


class BookingCreate(BaseModel):
    tickets: StrictInt = Field(ge=1)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booking_datetime: datetime
    status: str
