from tests.conftest import register


def test_register_and_login(client):
    response = register(client)
    assert response.status_code == 201
    assert response.get_json()["ok"] is True
    assert response.get_json()["data"]["email"] == "test@example.com"
    response = client.post("/api/auth/login", json={
        "email": "test@example.com", "password": "Password123",
    })
    assert response.status_code == 200


def test_register_duplicate_email(client):
    assert register(client).status_code == 201
    response = register(client)
    assert response.status_code == 400
    assert "already exists" in response.get_json()["error"]


def test_login_wrong_password(client):
    register(client)
    response = client.post("/api/auth/login", json={
        "email": "test@example.com", "password": "WrongPass123",
    })
    assert response.status_code == 400


def test_me_requires_no_login(client):
    assert client.get("/api/auth/me").get_json()["data"]["user"] is None


def test_csrf_is_enforced(app):
    client = app.test_client()
    response = client.post("/api/auth/register", json={
        "email": "x@example.com", "password": "Password123",
        "name": "X", "city": "Mumbai",
    })
    assert response.status_code == 403
