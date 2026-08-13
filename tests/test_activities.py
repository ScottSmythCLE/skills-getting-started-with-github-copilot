"""Tests for GET /activities endpoint"""

import pytest


def test_get_activities_returns_all_activities(client, reset_activities):
    """Test that GET /activities returns all activities"""
    response = client.get("/activities")
    
    assert response.status_code == 200
    activities_data = response.json()
    
    # Verify we have all 9 activities
    assert len(activities_data) == 9
    
    # Verify some expected activities exist
    assert "Chess Club" in activities_data
    assert "Programming Class" in activities_data
    assert "Basketball Team" in activities_data


def test_activity_structure(client, reset_activities):
    """Test that activities have the correct structure"""
    response = client.get("/activities")
    activities_data = response.json()
    
    chess_club = activities_data["Chess Club"]
    
    # Verify required fields exist
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club
    
    # Verify field types
    assert isinstance(chess_club["description"], str)
    assert isinstance(chess_club["schedule"], str)
    assert isinstance(chess_club["max_participants"], int)
    assert isinstance(chess_club["participants"], list)


def test_participants_list_contains_emails(client, reset_activities):
    """Test that participants list contains expected email addresses"""
    response = client.get("/activities")
    activities_data = response.json()
    
    chess_club_participants = activities_data["Chess Club"]["participants"]
    
    # Verify initial participants
    assert "michael@mergington.edu" in chess_club_participants
    assert "daniel@mergington.edu" in chess_club_participants


def test_activity_spots_calculation(client, reset_activities):
    """Test that activity capacity and participants are consistent"""
    response = client.get("/activities")
    activities_data = response.json()
    
    for activity_name, activity_data in activities_data.items():
        max_participants = activity_data["max_participants"]
        current_participants = len(activity_data["participants"])
        
        # Participants should not exceed max
        assert current_participants <= max_participants, \
            f"{activity_name} has {current_participants} participants but max is {max_participants}"
