from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password
)
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, data: RegisterRequest) -> User:
        email = str(data.email).lower()

        if self.db.query(User).filter(User.email == email).first():
            raise EmailAlreadyRegistered()

        user = User(
            name=data.name,
            email=email,
            password_hash=hash_password(data.password)
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def login(self, data: LoginRequest) -> str:
        email = str(data.email).lower()

        user = self.db.query(User).filter(User.email == email).first()

        if not user or not verify_password(
            data.password, user.password_hash
        ):
            raise InvalidCredentials()

        return create_access_token(user.id, user.role)
