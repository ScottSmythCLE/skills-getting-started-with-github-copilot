"""Tests for POST /activities/{activity_name}/signup endpoint"""

import pytest


def test_successful_signup(client, reset_activities):
    """Test successfully signing up a student for an activity"""
    email = "newstudent@mergington.edu"
    activity_name = "Chess Club"
    
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert email in data["message"]
    assert activity_name in data["message"]
    
    # Verify student was added
    activities_response = client.get("/activities")
    activities_data = activities_response.json()
    assert email in activities_data[activity_name]["participants"]


def test_duplicate_signup_returns_400(client, reset_activities):
    """Test that signing up twice for the same activity returns 400 error"""
    email = "michael@mergington.edu"
    activity_name = "Chess Club"
    
    # Try to sign up for an activity they're already in
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already signed up" in data["detail"].lower()


def test_signup_for_nonexistent_activity_returns_404(client, reset_activities):
    """Test that signing up for a non-existent activity returns 404 error"""
    email = "newstudent@mergington.edu"
    activity_name = "Nonexistent Activity"
    
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data
    assert "not found" in data["detail"].lower()


def test_signup_multiple_students_same_activity(client, reset_activities):
    """Test that multiple different students can sign up for the same activity"""
    activity_name = "Programming Class"
    
    # Sign up two new students
    email1 = "student1@mergington.edu"
    email2 = "student2@mergington.edu"
    
    response1 = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email1}
    )
    assert response1.status_code == 200
    
    response2 = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email2}
    )
    assert response2.status_code == 200
    
    # Verify both were added
    activities_response = client.get("/activities")
    activities_data = activities_response.json()
    participants = activities_data[activity_name]["participants"]
    
    assert email1 in participants
    assert email2 in participants


def test_signup_increments_participant_count(client, reset_activities):
    """Test that participant count increases after signup"""
    activity_name = "Art Club"
    email = "newstudent@mergington.edu"
    
    # Get initial count
    response = client.get("/activities")
    initial_participants = len(response.json()[activity_name]["participants"])
    
    # Sign up
    client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email}
    )
    
    # Get updated count
    response = client.get("/activities")
    updated_participants = len(response.json()[activity_name]["participants"])
    
    assert updated_participants == initial_participants + 1
