
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.database import get_db
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
from app.services.event_service import DuplicateEventCode, EventService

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
