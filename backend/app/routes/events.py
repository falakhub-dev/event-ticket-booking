
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.database import get_db
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.services.event_service import (
    DuplicateEventCode,
    EventNotFound,
    EventService
)
from datetime import datetime

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    try:
        return EventService(db).create(data)
    except DuplicateEventCode:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Event code already exists"
        )


@router.get("", response_model=list[EventResponse])
def list_events(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user)
):
    return EventService(db).list_upcoming()

@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user)
):
    return EventService(db).search(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price
    )



@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    try:
        return EventService(db).update(event_id, data)
    except EventNotFound:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Event not found"
        )
    except DuplicateEventCode:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Event code already exists"
        )


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin)
):
    try:
        EventService(db).delete(event_id)
    except EventNotFound:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Event not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
