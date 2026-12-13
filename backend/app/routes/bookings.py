
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    AlreadyCancelled,
    BookingNotFound,
    BookingNotOwned,
    BookingService,
    EventAlreadyStarted,
    EventNotFound,
    NotEnoughSeats,
    PastEvent
)

router = APIRouter(prefix="/api/events", tags=["bookings"])

bookings_router = APIRouter(
    prefix="/api/bookings",
    tags=["bookings"]
)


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
        raise HTTPException(404, "Event not found")

    except NotEnoughSeats:
        raise HTTPException(400, "Not enough seats available")

    except PastEvent:
        raise HTTPException(400, "Cannot book a past event")


@bookings_router.get(
    "/me",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return BookingService(db).get_user_bookings(current_user.id)


@bookings_router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return BookingService(db).cancel(
            booking_id=booking_id,
            user_id=current_user.id
        )

    except BookingNotFound:
        raise HTTPException(404, "Booking not found")

    except BookingNotOwned:
        raise HTTPException(403, "You cannot cancel this booking")

    except AlreadyCancelled:
        raise HTTPException(400, "Booking is already cancelled")

    except EventAlreadyStarted:
        raise HTTPException(400, "Cannot cancel after event starts")

    except EventNotFound:
        raise HTTPException(404, "Event not found")
