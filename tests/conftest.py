import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Provide a TestClient for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def fresh_activities():
    """Provide fresh activities dict for each test"""
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        }
    }


@pytest.fixture(autouse=True)
def reset_activities(fresh_activities):
    """Reset activities to fresh state before each test"""
    activities.clear()
    activities.update(fresh_activities)
    yield
    activities.clear()
    activities.update(fresh_activities)


@pytest.fixture
def sample_emails():
    """Provide test email addresses"""
    return {
        "new": "newstudent@mergington.edu",
        "existing_chess": "michael@mergington.edu",
        "existing_programming": "emma@mergington.edu",
        "unregistered": "not.registered@mergington.edu"
    }
