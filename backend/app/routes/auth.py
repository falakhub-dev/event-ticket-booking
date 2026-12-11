
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import RegisterRequest, UserResponse
from app.services.auth_service import AuthService, EmailAlreadyRegistered

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    try:
        return AuthService(db).register(data)
    except EmailAlreadyRegistered:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
