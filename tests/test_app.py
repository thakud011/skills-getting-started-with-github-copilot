from fastapi.testclient import TestClient
from pathlib import Path

from src.app import app


client = TestClient(app)


def test_get_activities():
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_signup_prevents_duplicate_participant():
    activity = "Science Club"
    email = "duplicate-test@mergington.edu"
    client.post(f"/activities/{activity}/signup", params={"email": email})

    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"
    client.delete(
        f"/activities/{activity}/participants/{email}",
    )


def test_unregister_participant():
    activity = "Debate Team"
    email = "unregister-test@mergington.edu"
    client.post(f"/activities/{activity}/signup", params={"email": email})

    response = client.delete(
        f"/activities/{activity}/participants/{email}",
    )

    assert response.status_code == 200
    assert email not in client.get("/activities").json()[activity]["participants"]


def test_activity_select_is_reset_before_refetch():
    app_js = Path("src/static/app.js").read_text()

    assert 'activitySelect.innerHTML = \'<option value="">-- Select an activity --</option>\';' in app_js
