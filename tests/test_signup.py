import pytest
from src.app import activities


class TestSignup:
    """Test suite for POST /activities/{activity_name}/signup endpoint"""

    def test_successful_signup(self, client, sample_emails):
        """Test successful signup for a new participant"""
        # ARRANGE
        activity_name = "Chess Club"
        email = sample_emails["new"]
        initial_count = len(activities[activity_name]["participants"])

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]
        assert email in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == initial_count + 1

    def test_signup_to_different_activities(self, client, sample_emails):
        """Test that same student can sign up for multiple activities"""
        # ARRANGE
        email = sample_emails["new"]
        activities_to_join = ["Chess Club", "Programming Class"]

        # ACT
        for activity_name in activities_to_join:
            response = client.post(
                f"/activities/{activity_name}/signup?email={email}"
            )

        # ASSERT
        for activity_name in activities_to_join:
            assert email in activities[activity_name]["participants"]

    def test_duplicate_signup_prevention(self, client, sample_emails):
        """Test that duplicate signup is prevented with 400 error"""
        # ARRANGE
        activity_name = "Chess Club"
        email = sample_emails["existing_chess"]  # Already registered

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # ASSERT
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already" in data["detail"].lower()

    def test_signup_to_nonexistent_activity(self, client, sample_emails):
        """Test that signup to non-existent activity returns 404"""
        # ARRANGE
        activity_name = "Non-Existent Club"
        email = sample_emails["new"]

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # ASSERT
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_signup_updates_participant_count(self, client, sample_emails):
        """Test that participant count increases after signup"""
        # ARRANGE
        activity_name = "Programming Class"
        email = sample_emails["new"]
        initial_count = len(activities[activity_name]["participants"])

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # ASSERT
        assert response.status_code == 200
        final_count = len(activities[activity_name]["participants"])
        assert final_count == initial_count + 1

    def test_signup_with_special_characters_in_email(self, client):
        """Test signup with special characters in email"""
        # ARRANGE
        from urllib.parse import quote
        activity_name = "Chess Club"
        email = "student+test@mergington.edu"

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={quote(email, safe='')}"
        )

        # ASSERT
        assert response.status_code == 200
        assert email in activities[activity_name]["participants"]

    def test_signup_multiple_new_students(self, client):
        """Test that multiple new students can signup independently"""
        # ARRANGE
        activity_name = "Gym Class"
        emails = ["alice@mergington.edu", "bob@mergington.edu", "charlie@mergington.edu"]
        initial_count = len(activities[activity_name]["participants"])

        # ACT
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup?email={email}"
            )
            assert response.status_code == 200

        # ASSERT
        final_count = len(activities[activity_name]["participants"])
        assert final_count == initial_count + len(emails)
        for email in emails:
            assert email in activities[activity_name]["participants"]
