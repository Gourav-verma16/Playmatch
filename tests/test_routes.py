from tests.conftest import register


def test_landing_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"PlayMatch" in response.data


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302


def test_discover_api_lists_players(logged_in):
    # Registering a second user switches the session to that user, so
    # the one other player listed is the first user.
    register(logged_in, email="other@example.com", name="Other Player",
             city="Delhi")
    response = logged_in.get("/api/players")
    assert response.status_code == 200
    data = response.get_json()["data"]
    assert data["count"] == 1
    assert data["players"][0]["profile"]["name"] == "Test User"
    assert "score" in data["players"][0]


def test_create_and_join_match(logged_in):
    response = logged_in.post("/api/matches", json={
        "title": "Test Football", "sport": "Football", "city": "Mumbai",
        "date": "2026-12-20", "time": "18:00", "max_players": 10,
        "skill_required": "Any", "description": "Test",
    })
    assert response.status_code == 201
    match_id = response.get_json()["data"]["id"]

    register(logged_in, email="joiner@example.com", name="Joiner",
             city="Mumbai")
    response = logged_in.post(f"/api/matches/{match_id}/join")
    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "pending"

    # Joining twice is rejected.
    response = logged_in.post(f"/api/matches/{match_id}/join")
    assert response.status_code == 400


def test_chat_message_round_trip(logged_in):
    response = logged_in.post("/api/matches", json={
        "title": "Chat Match", "sport": "Cricket", "city": "Delhi",
        "date": "2026-12-20", "time": "07:00", "max_players": 10,
        "skill_required": "Any",
    })
    match_id = response.get_json()["data"]["id"]
    response = logged_in.post(
        f"/api/chat/match/{match_id}", json={"content": "Hello team!"})
    assert response.status_code == 201
    response = logged_in.get(f"/api/chat/match/{match_id}")
    messages = response.get_json()["data"]["messages"]
    assert len(messages) == 1
    assert messages[0]["content"] == "Hello team!"


def test_venues_api(logged_in):
    response = logged_in.get("/api/venues")
    assert response.status_code == 200
    assert response.get_json()["data"]["venues"] == []


def test_admin_stats_forbidden_for_players(logged_in):
    response = logged_in.get("/api/admin/stats")
    assert response.status_code == 403


def test_admin_stats_for_admin(admin_client):
    response = admin_client.get("/api/admin/stats")
    assert response.status_code == 200
    assert response.get_json()["data"]["users"] == 1
