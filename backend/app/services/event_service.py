
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate


class DuplicateEventCode(Exception):
    pass


class EventNotFound(Exception):
    pass


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: EventCreate) -> Event:
        self._ensure_code_is_unique(data.event_code)

        event = Event(**data.model_dump())

        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)

        return event

    def _ensure_code_is_unique(
        self,
        code: str,
        exclude_id: int | None = None
    ) -> None:
        query = self.db.query(Event).filter(
            Event.event_code == code
        )

        if exclude_id is not None:
            query = query.filter(Event.id != exclude_id)

        if query.first():
            raise DuplicateEventCode()

    def list_upcoming(self) -> list[Event]:
        return (
            self.db.query(Event)
            .filter(Event.date_time > utc_now())
            .order_by(Event.date_time)
            .all()
        )

    def search(
        self,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]:
        query = self.db.query(Event).filter(
            Event.date_time > utc_now()
        )

        if name:
            query = query.filter(Event.name.ilike(f"%{name}%"))

        if venue:
            query = query.filter(Event.venue.ilike(f"%{venue}%"))

        if category:
            query = query.filter(Event.category == category)

        if start_date:
            query = query.filter(Event.date_time >= start_date)

        if end_date:
            query = query.filter(Event.date_time <= end_date)

        if min_price is not None:
            query = query.filter(Event.ticket_price >= min_price)

        if max_price is not None:
            query = query.filter(Event.ticket_price <= max_price)

        return query.order_by(Event.date_time).all()

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)

        if event is None:
            raise EventNotFound()

        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)

        changes = data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        if "event_code" in changes:
            self._ensure_code_is_unique(
                changes["event_code"],
                exclude_id=event_id
            )

        for field, value in changes.items():
            setattr(event, field, value)

        self.db.commit()
        self.db.refresh(event)

        return event

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)

        self.db.delete(event)
        self.db.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.get(event_id)

        event.seats_available += seats

        self.db.commit()
        self.db.refresh(event)

        return event
