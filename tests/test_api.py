
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Separate test database
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Create and remove tables once per test
@pytest.fixture(autouse=True)
def setup_test_database():

    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


# Override database dependency
def override_get_db():

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_get_nonexistent_student():

    response = client.get("/students/999/profile")

    assert response.status_code == 404


def test_post_empty_note():

    response = client.post(
        "/students/101/updates",
        json={"note": "   "}
    )

    assert response.status_code == 400


def test_post_creates_student_profile():

    response = client.post(
        "/students/101/updates",
        json={
            "note": "I am interested in Python programming"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["student_id"] == 101
    assert data["message"] == "Student profile updated successfully."


def test_get_existing_student_profile():

    client.post(
        "/students/102/updates",
        json={
            "note": "I am interested in backend development"
        }
    )

    response = client.get("/students/102/profile")

    assert response.status_code == 200

    data = response.json()

    assert data["student_id"] == 102
    assert "profile" in data
    assert "recent_updates" in data


def test_duplicate_note_does_not_duplicate_profile_item():

    note = "I am interested in Python programming"

    client.post(
        "/students/103/updates",
        json={"note": note}
    )

    client.post(
        "/students/103/updates",
        json={"note": note}
    )

    response = client.get("/students/103/profile")

    assert response.status_code == 200

    data = response.json()

    values = [
        item["value"].lower()
        for item in data["profile"]
    ]

    assert len(values) == len(set(values))
