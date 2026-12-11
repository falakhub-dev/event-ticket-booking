
from fastapi import FastAPI

from app.database import Base, engine

app = FastAPI(title="Event Ticket Booking API")

Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok"}
