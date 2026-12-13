
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

# Import models so SQLAlchemy registers all tables
from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking

from app.routes import auth, events, bookings

app = FastAPI(title="Event Ticket Booking System")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
app.include_router(bookings.bookings_router)
