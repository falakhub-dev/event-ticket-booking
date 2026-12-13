
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.models.booking import Booking
from app.models.event import Event
from app.schemas.booking import BookingCreate


class EventNotFound(Exception):
    pass


class NotEnoughSeats(Exception):
    pass


class PastEvent(Exception):
    pass


class BookingNotFound(Exception):
    pass


class BookingNotOwned(Exception):
    pass


class AlreadyCancelled(Exception):
    pass


class EventAlreadyStarted(Exception):
    pass


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def book(
        self,
        event_id: int,
        user_id: int,
        data: BookingCreate
    ) -> Booking:
        event = self.db.get(Event, event_id)

        if event is None:
            raise EventNotFound()

        if event.date_time <= utc_now():
            raise PastEvent()

        if data.tickets > event.seats_available:
            raise NotEnoughSeats()

        event.seats_available -= data.tickets

        booking = Booking(
            user_id=user_id,
            event_id=event.id,
            tickets=data.tickets,
            total_price=event.ticket_price * data.tickets
        )

        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)

        return booking

    def get_user_bookings(self, user_id: int) -> list[Booking]:
        return (
            self.db.query(Booking)
            .filter(Booking.user_id == user_id)
            .order_by(Booking.booking_datetime.desc())
            .all()
        )

    def cancel(self, booking_id: int, user_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)

        if booking is None:
            raise BookingNotFound()

        if booking.user_id != user_id:
            raise BookingNotOwned()

        if booking.status == "cancelled":
            raise AlreadyCancelled()

        event = self.db.get(Event, booking.event_id)

        if event is None:
            raise EventNotFound()

        if event.date_time <= utc_now():
            raise EventAlreadyStarted()

        booking.status = "cancelled"
        event.seats_available += booking.tickets

        self.db.commit()
        self.db.refresh(booking)

        return booking
