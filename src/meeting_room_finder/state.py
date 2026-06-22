"""State management."""

from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel

from meeting_room_finder.models import DayOfWeek


class MeetingRequest(BaseModel):
    attendee_count: int | None = None
    projector_required: bool | None = None
    day_of_week: DayOfWeek | None = None
    missing_fields: list[str] = []


class MeetingRoomState(TypedDict):
    prompt: str
    messages: Annotated[list[AnyMessage], add_messages]

    meeting_request: MeetingRequest

    capacity_room_names: list[str] | None
    projector_room_names: list[str] | None
    day_room_names: list[str] | None
    final_room_names: list[str]

    iteration: int
    max_iterations: int

    stop_reason: str | None
