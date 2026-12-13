
from fastapi import FastAPI

from app.database import Base, engine
from app.models import booking, event, user # noqa: F401
from app.routes import auth, bookings, events

app = FastAPI(title="Event Ticket Booking API")

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(bookings.router)
app.include_router(bookings.bookings_router)
app.include_router(events.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
