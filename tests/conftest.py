import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app  # noqa: E402
from database.db import db  # noqa: E402


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


def make_client(app):
    """A client that sends the CSRF token the way the browser does."""
    client = app.test_client()
    client.get("/")
    with client.session_transaction() as session:
        client.environ_base["HTTP_X_CSRF_TOKEN"] = session["csrf_token"]
    return client


@pytest.fixture
def client(app):
    return make_client(app)


def register(client, email="test@example.com", password="Password123",
             name="Test User", city="Mumbai"):
    return client.post("/api/auth/register", json={
        "email": email, "password": password, "name": name, "city": city,
    })


@pytest.fixture
def logged_in(client):
    register(client)
    return client


@pytest.fixture
def admin_client(app):
    client = make_client(app)
    with app.app_context():
        from database.db import db
        from database.models import Profile, User
        from services.auth_service import hash_password

        user = User(email="admin@example.com",
                    password_hash=hash_password("Password123"),
                    is_admin=True)
        db.session.add(user)
        db.session.flush()
        db.session.add(Profile(user_id=user.id, name="Admin",
                               city="Mumbai"))
        db.session.commit()
    client.post("/api/auth/login", json={
        "email": "admin@example.com", "password": "Password123",
    })
    return client
