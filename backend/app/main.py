from fastapi import FastAPI

from app.database import Base, engine
from app.models import user  # noqa: F401
from app.routes import auth

app = FastAPI(title="Event Ticket Booking API")

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
