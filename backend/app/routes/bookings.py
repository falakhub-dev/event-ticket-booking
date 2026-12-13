
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    BookingService,
    EventNotFound,
    NotEnoughSeats,
    PastEvent
)

router = APIRouter(prefix="/api/events", tags=["bookings"])


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def book_tickets(
    event_id: int,
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return BookingService(db).book(
            event_id=event_id,
            user_id=current_user.id,
            data=data
        )

    except EventNotFound:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    except NotEnoughSeats:
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available"
        )

    except PastEvent:
        raise HTTPException(
            status_code=400,
            detail="Cannot book a past event"
        )
