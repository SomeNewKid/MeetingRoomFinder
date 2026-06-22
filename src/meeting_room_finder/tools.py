"""Provides tools for use by the AI agent."""

from __future__ import annotations

from meeting_room_finder.models import AllRooms


def get_meeting_rooms_by_capacity(attendee_count: int) -> list[str]:
    """
    Returns the names of meeting rooms which can accommodate 
    the specified number of attendees.

    Args:
        attendee_count (int): the number of meeting attendees.
    
    Returns:
        (list[str]): the names of meeting rooms with sufficient capacity.
    """
    return [
        meeting_room.name 
        for meeting_room in AllRooms 
        if meeting_room.capacity >= attendee_count
    ]


def get_meeting_rooms_with_projector() -> list[str]:
    """
    Returns the names of meeting rooms with a projector.
    
    Returns:
        (list[str]): the names of meeting rooms with a projector.
    """
    return [
        meeting_room.name 
        for meeting_room in AllRooms 
        if meeting_room.has_projector
    ]


def get_meeting_rooms_by_day_of_week(day_of_week: str) -> list[str]:
    """
    Returns the names of meeting rooms which are available on
    the specified day of the week.

    Args:
        day_of_week (str): 
            within ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    
    Returns:
        (list[str]): the names of meeting rooms avilable on the day.
    """
    return [
        meeting_room.name 
        for meeting_room in AllRooms 
        if day_of_week in meeting_room.available_days
    ]
