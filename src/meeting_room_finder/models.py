"""Provides the data models for the Meeting Room Finder application."""

from __future__ import annotations

from typing import Literal, TypeAlias

from pydantic import BaseModel

DayOfWeek: TypeAlias = Literal[
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
]


class MeetingRoom(BaseModel):
    """Represents a meeting room."""

    name: str
    capacity: int
    has_projector: bool
    available_days: set[DayOfWeek]


AllRooms: list[MeetingRoom] = [
    MeetingRoom(
        name="Banksia Room", 
        capacity=4, 
        has_projector=True, 
        available_days={"Monday", "Wednesday", "Friday"},
    ),
    MeetingRoom(
        name="Jarrah Room", 
        capacity=8, 
        has_projector=False, 
        available_days={"Tuesday", "Thursday"},
    ),
    MeetingRoom(
        name="Quokka Room", 
        capacity=12, 
        has_projector=True, 
        available_days={"Monday", "Tuesday", "Wednesday", "Thursday", "Friday"},
    )
]
