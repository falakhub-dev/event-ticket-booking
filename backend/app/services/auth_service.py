
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.schemas.auth import RegisterRequest


class EmailAlreadyRegistered(Exception):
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
