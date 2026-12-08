import pytest


class TestGetActivities:
    """Test suite for GET /activities endpoint"""

    def test_root_redirects_to_static(self, client):
        """Test that root endpoint redirects to static/index.html"""
        # ARRANGE
        # (no setup needed)

        # ACT
        response = client.get("/", follow_redirects=False)

        # ASSERT
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]

    def test_get_activities_success(self, client):
        """Test successfully retrieving all activities"""
        # ARRANGE
        # (activities already loaded via fixture)

        # ACT
        response = client.get("/activities")

        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) > 0

    def test_get_activities_contains_expected_fields(self, client):
        """Test that activity objects contain required fields"""
        # ARRANGE
        expected_fields = {"description", "schedule", "max_participants", "participants"}

        # ACT
        response = client.get("/activities")
        activities = response.json()

        # ASSERT
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_data, dict)
            assert expected_fields.issubset(activity_data.keys())

    def test_get_activities_participant_counts(self, client):
        """Test that participant counts are accurate"""
        # ARRANGE
        # (activities have known participant counts via fixture)

        # ACT
        response = client.get("/activities")
        activities = response.json()

        # ASSERT
        # Chess Club should have 2 participants
        assert len(activities["Chess Club"]["participants"]) == 2
        # Programming Class should have 2 participants
        assert len(activities["Programming Class"]["participants"]) == 2
        # Gym Class should have 2 participants
        assert len(activities["Gym Class"]["participants"]) == 2

    def test_get_activities_participant_emails(self, client):
        """Test that correct participant emails are returned"""
        # ARRANGE
        expected_chess_participants = ["michael@mergington.edu", "daniel@mergington.edu"]

        # ACT
        response = client.get("/activities")
        activities = response.json()

        # ASSERT
        assert activities["Chess Club"]["participants"] == expected_chess_participants

    def test_get_activities_max_participants_field(self, client):
        """Test that max_participants field is correct"""
        # ARRANGE
        # (activities have known max_participants via fixture)

        # ACT
        response = client.get("/activities")
        activities = response.json()

        # ASSERT
        assert activities["Chess Club"]["max_participants"] == 12
        assert activities["Programming Class"]["max_participants"] == 20
        assert activities["Gym Class"]["max_participants"] == 30
