import copy

import pytest
from fastapi.testclient import TestClient

from src import app as app_module

client = TestClient(app_module.app)
original_activities = copy.deepcopy(app_module.activities)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset in-memory activity state before each test."""
    app_module.activities = copy.deepcopy(original_activities)
    yield
    app_module.activities = copy.deepcopy(original_activities)


def test_get_activities_returns_all_activities():
    # Arrange
    expected_activities = set(original_activities.keys())

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    activities = response.json()
    assert set(activities.keys()) == expected_activities
    assert activities["Chess Club"]["description"] == original_activities["Chess Club"]["description"]
    assert isinstance(activities["Gym Class"]["participants"], list)


def test_signup_adds_participant_to_activity():
    # Arrange
    activity_name = "Chess Club"
    new_email = "alice@mergington.edu"
    signup_url = f"/activities/{activity_name}/signup?email={new_email}"

    # Act
    response = client.post(signup_url)

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {new_email} for {activity_name}"

    activity_response = client.get("/activities")
    activity_data = activity_response.json()[activity_name]
    assert new_email in activity_data["participants"]
    assert activity_data["participants"].count(new_email) == 1


def test_signup_duplicate_participant_returns_400():
    # Arrange
    activity_name = "Chess Club"
    existing_email = "michael@mergington.edu"
    signup_url = f"/activities/{activity_name}/signup?email={existing_email}"

    # Act
    response = client.post(signup_url)

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"

    activity_response = client.get("/activities")
    activity_data = activity_response.json()[activity_name]
    assert activity_data["participants"].count(existing_email) == 1


def test_delete_removes_participant_from_activity():
    # Arrange
    activity_name = "Programming Class"
    participant_email = "emma@mergington.edu"
    delete_url = f"/activities/{activity_name}/participants?email={participant_email}"

    # Act
    response = client.delete(delete_url)

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {participant_email} from {activity_name}"

    activity_response = client.get("/activities")
    activity_data = activity_response.json()[activity_name]
    assert participant_email not in activity_data["participants"]


def test_delete_nonexistent_participant_returns_404():
    # Arrange
    activity_name = "Gym Class"
    participant_email = "nonexistent@mergington.edu"
    delete_url = f"/activities/{activity_name}/participants?email={participant_email}"

    # Act
    response = client.delete(delete_url)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"


def test_signup_invalid_activity_returns_404():
    # Arrange
    activity_name = "Nonexistent Club"
    new_email = "student@mergington.edu"
    signup_url = f"/activities/{activity_name}/signup?email={new_email}"

    # Act
    response = client.post(signup_url)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
