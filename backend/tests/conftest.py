
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


from app.core.security import create_access_token, hash_password
from app.models.user import User


engine = create_engine(
    "sqlite:///./test.db",
    connect_args={"check_same_thread": False}
)

TestingSession = sessionmaker(bind=engine)


@pytest.fixture
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSession()
    yield session
    session.close()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _make_user(db, email, role):
    user = User(
        name="Test",
        email=email,
        password_hash=hash_password("secret123"),
        role=role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def user_headers(db):
    user = _make_user(db, "user@test.com", "user")
    return {
        "Authorization": f"Bearer {create_access_token(user.id, user.role)}"
    }


@pytest.fixture
def admin_headers(db):
    admin = _make_user(db, "admin@test.com", "admin")
    return {
        "Authorization": f"Bearer {create_access_token(admin.id, admin.role)}"
    }
