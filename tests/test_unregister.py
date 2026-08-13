"""Tests for DELETE /activities/{activity_name}/unregister endpoint"""

import pytest


def test_successful_unregister(client, reset_activities):
    """Test successfully unregistering a student from an activity"""
    email = "michael@mergington.edu"
    activity_name = "Chess Club"
    
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]
    
    # Verify student was removed
    activities_response = client.get("/activities")
    activities_data = activities_response.json()
    assert email not in activities_data[activity_name]["participants"]


def test_unregister_nonexistent_participant_returns_400(client, reset_activities):
    """Test that unregistering a student not in the activity returns 400 error"""
    email = "notregistered@mergington.edu"
    activity_name = "Chess Club"
    
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "not registered" in data["detail"].lower()


def test_unregister_from_nonexistent_activity_returns_404(client, reset_activities):
    """Test that unregistering from a non-existent activity returns 404 error"""
    email = "michael@mergington.edu"
    activity_name = "Nonexistent Activity"
    
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_unregister_decrements_participant_count(client, reset_activities):
    """Test that participant count decreases after unregister"""
    activity_name = "Chess Club"
    email = "michael@mergington.edu"
    
    # Get initial count
    response = client.get("/activities")
    initial_participants = len(response.json()[activity_name]["participants"])
    
    # Unregister
    client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email}
    )
    
    # Get updated count
    response = client.get("/activities")
    updated_participants = len(response.json()[activity_name]["participants"])
    
    assert updated_participants == initial_participants - 1


def test_unregister_multiple_students(client, reset_activities):
    """Test that unregistering multiple students works correctly"""
    activity_name = "Programming Class"
    email1 = "emma@mergington.edu"
    email2 = "sophia@mergington.edu"
    
    # Unregister first student
    response1 = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email1}
    )
    assert response1.status_code == 200
    
    # Unregister second student
    response2 = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email2}
    )
    assert response2.status_code == 200
    
    # Verify both were removed
    activities_response = client.get("/activities")
    activities_data = activities_response.json()
    participants = activities_data[activity_name]["participants"]
    
    assert email1 not in participants
    assert email2 not in participants


def test_unregister_then_signup_again(client, reset_activities):
    """Test that a student can unregister and then sign up again"""
    email = "michael@mergington.edu"
    activity_name = "Chess Club"
    
    # Unregister
    response1 = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email}
    )
    assert response1.status_code == 200
    
    # Verify removed
    activities_response = client.get("/activities")
    assert email not in activities_response.json()[activity_name]["participants"]
    
    # Sign up again
    response2 = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email}
    )
    assert response2.status_code == 200
    
    # Verify re-added
    activities_response = client.get("/activities")
    assert email in activities_response.json()[activity_name]["participants"]
