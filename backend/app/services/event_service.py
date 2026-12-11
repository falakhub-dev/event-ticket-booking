
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventCreate


class DuplicateEventCode(Exception):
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
