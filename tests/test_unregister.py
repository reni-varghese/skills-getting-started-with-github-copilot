import pytest
from src.app import activities


class TestUnregister:
    """Test suite for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_successful_unregister(self, client, sample_emails):
        """Test successful unregistration of an existing participant"""
        # ARRANGE
        activity_name = "Chess Club"
        email = sample_emails["existing_chess"]
        initial_count = len(activities[activity_name]["participants"])
        assert email in activities[activity_name]["participants"]

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]
        assert email not in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == initial_count - 1

    def test_unregister_nonexistent_activity(self, client, sample_emails):
        """Test that unregister from non-existent activity returns 404"""
        # ARRANGE
        activity_name = "Non-Existent Club"
        email = sample_emails["new"]

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # ASSERT
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_unregister_nonregistered_participant(self, client, sample_emails):
        """Test that unregistering non-registered participant returns 400"""
        # ARRANGE
        activity_name = "Chess Club"
        email = sample_emails["unregistered"]  # Not registered for this activity
        assert email not in activities[activity_name]["participants"]

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # ASSERT
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "not registered" in data["detail"].lower()

    def test_unregister_updates_participant_count(self, client, sample_emails):
        """Test that participant count decreases after unregister"""
        # ARRANGE
        activity_name = "Programming Class"
        email = sample_emails["existing_programming"]
        initial_count = len(activities[activity_name]["participants"])

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )

        # ASSERT
        assert response.status_code == 200
        final_count = len(activities[activity_name]["participants"])
        assert final_count == initial_count - 1

    def test_unregister_then_resign(self, client, sample_emails):
        """Test that unregistered participant can re-sign up"""
        # ARRANGE
        activity_name = "Chess Club"
        email = sample_emails["existing_chess"]

        # ACT - Unregister
        response1 = client.delete(
            f"/activities/{activity_name}/unregister?email={email}"
        )
        assert response1.status_code == 200
        assert email not in activities[activity_name]["participants"]

        # ACT - Re-signup
        response2 = client.post(
            f"/activities/{activity_name}/signup?email={email}"
        )

        # ASSERT
        assert response2.status_code == 200
        assert email in activities[activity_name]["participants"]

    def test_unregister_multiple_participants(self, client):
        """Test unregistering multiple participants from same activity"""
        # ARRANGE
        activity_name = "Gym Class"
        emails_to_remove = ["john@mergington.edu", "olivia@mergington.edu"]
        initial_count = len(activities[activity_name]["participants"])

        # ACT
        for email in emails_to_remove:
            response = client.delete(
                f"/activities/{activity_name}/unregister?email={email}"
            )
            assert response.status_code == 200

        # ASSERT
        final_count = len(activities[activity_name]["participants"])
        assert final_count == initial_count - len(emails_to_remove)
        for email in emails_to_remove:
            assert email not in activities[activity_name]["participants"]

    def test_unregister_other_activities_unaffected(self, client, sample_emails):
        """Test that unregistering from one activity doesn't affect others"""
        # ARRANGE
        email = sample_emails["existing_chess"]
        chess_initial = len(activities["Chess Club"]["participants"])

        # ACT
        response = client.delete(
            f"/activities/Chess Club/unregister?email={email}"
        )

        # ASSERT
        assert response.status_code == 200
        assert email not in activities["Chess Club"]["participants"]
        # Email should still be in Programming Class if registered (it's not in this case)
        assert len(activities["Programming Class"]["participants"]) == 2

    def test_unregister_special_characters_in_email(self, client, sample_emails):
        """Test unregister with special characters in email"""
        # ARRANGE
        from urllib.parse import quote
        activity_name = "Chess Club"
        email = "student+special@mergington.edu"
        
        # First, sign up
        client.post(
            f"/activities/{activity_name}/signup?email={quote(email, safe='')}"
        )
        assert email in activities[activity_name]["participants"]

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={quote(email, safe='')}"
        )

        # ASSERT
        assert response.status_code == 200
        assert email not in activities[activity_name]["participants"]
