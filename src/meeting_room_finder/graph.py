"""LangGraph workflow for finding eligible meeting rooms."""

from __future__ import annotations

import ast
import json
from collections.abc import Sequence
from typing import Any, Literal, cast

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool, StructuredTool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from meeting_room_finder.state import MeetingRequest, MeetingRoomState
from meeting_room_finder.tools import (
    get_meeting_rooms_by_capacity,
    get_meeting_rooms_by_day_of_week,
    get_meeting_rooms_with_projector,
)

MODEL_NAME = "gpt-4o"

MEETING_ROOM_TOOLS: list[BaseTool] = [
    StructuredTool.from_function(get_meeting_rooms_by_capacity),
    StructuredTool.from_function(get_meeting_rooms_with_projector),
    StructuredTool.from_function(get_meeting_rooms_by_day_of_week),
]


def build_meeting_room_finder_graph():
    """Builds the meeting room finder graph."""

    graph = StateGraph(MeetingRoomState)

    graph.add_node("parser", _run_parser)
    graph.add_node("organizer", _run_organizer)
    graph.add_node("tools", ToolNode(MEETING_ROOM_TOOLS))
    graph.add_node("finalizer", _run_finalizer)

    graph.set_entry_point("parser")
    graph.add_edge("parser", "organizer")
    graph.add_conditional_edges(
        "organizer", 
        _decide_next_step, 
        { "tools": "tools", "finalizer": "finalizer" }
    )
    graph.add_edge("tools", "organizer")
    graph.add_edge("finalizer", END)

    return graph.compile()


def run_meeting_room_finder_graph(
    prompt: str,
    max_iterations: int,
) -> MeetingRoomState:
    """Run the meeting room finder graph until it succeeds or reaches the loop limit."""
    graph = build_meeting_room_finder_graph()

    initial_state: MeetingRoomState = {
        "prompt": prompt,
        "messages": [],
        "meeting_request": MeetingRequest(),
        "capacity_room_names": [],
        "projector_room_names": [],
        "day_room_names": [],
        "final_room_names": [],
        "iteration": 0,
        "max_iterations": max_iterations,
        "stop_reason": None
    }

    final_state = graph.invoke(initial_state)
    return cast(MeetingRoomState, final_state)


def _run_parser(state: MeetingRoomState) -> dict[str, object]:
    messages = [
        SystemMessage(content="""
You interpret a user's natural language request and return a structured meeting request.
If the user's request does not indicate the number of attendees or the day of the week,
note these fields in the missing_fields list. 
""".strip()),
        HumanMessage(content=state["prompt"]),
        *state["messages"]
    ]

    model = ChatOpenAI(model=MODEL_NAME, temperature=0)
    structured_model = model.with_structured_output(MeetingRequest)

    result = structured_model.invoke(messages)

    return {
        "meeting_request": cast(MeetingRequest, result)
    }


def _run_organizer(state: MeetingRoomState) -> dict[str, object]:
    messages = [
        SystemMessage(content=_get_system_prompt()),
        HumanMessage(content=_get_organizer_prompt(state)),
        *state["messages"]
    ]

    model = ChatOpenAI(model=MODEL_NAME, temperature=0).bind_tools(MEETING_ROOM_TOOLS)
    response = model.invoke(messages)
    return {
        "messages": [response],
        "iteration": state["iteration"] + 1,
    }


def _run_finalizer(state: MeetingRoomState) -> dict[str, object]:
    tool_results = _collect_tool_results(state["messages"])

    capacity_room_names = tool_results.get("get_meeting_rooms_by_capacity")
    projector_room_names = tool_results.get("get_meeting_rooms_with_projector")
    day_room_names = tool_results.get("get_meeting_rooms_by_day_of_week")

    room_name_sets = [
        set(room_names)
        for room_names in [
            capacity_room_names,
            projector_room_names,
            day_room_names,
        ]
        if room_names is not None
    ]

    final_room_names: list[str] = []
    if room_name_sets:
        final_room_names = sorted(set.intersection(*room_name_sets))

    return {
        "capacity_room_names": capacity_room_names,
        "projector_room_names": projector_room_names,
        "day_room_names": day_room_names,
        "final_room_names": final_room_names,
    }


def _get_system_prompt() -> str:
    return """
You help find meeting rooms. 
Use the available tools to determine rooms matching:
attendee count, projector requirement, and weekday. 
Call separate tools for separate criteria.
Do not invent rooms.
When all needed tool results have been returned, stop calling tools.
""".strip()


def _get_organizer_prompt(state: MeetingRoomState) -> str:
    meeting_request: MeetingRequest = state["meeting_request"]
    projector_instruction = (
        "Call get_meeting_rooms_with_projector because a projector is required."
        if meeting_request.projector_required
        else (
            "Do not call get_meeting_rooms_with_projector "
            "because a projector is not required."
        )
    )
    return f"""
The user's parsed meeting request is:
- attendee_count: {meeting_request.attendee_count}
- projector_required: {meeting_request.projector_required}
- day_of_week: {meeting_request.day_of_week}

Call get_meeting_rooms_by_capacity with the attendee count.
{projector_instruction}
Call get_meeting_rooms_by_day_of_week with the day of the week.
""".strip()


def _decide_next_step(state: MeetingRoomState) -> Literal["tools", "finalizer"]:
    if state["iteration"] >= state["max_iterations"]:
        state["stop_reason"] = "Reached maximum number of iterations."
        return "finalizer"
    
    last_message = state["messages"][-1] if state["messages"] else None
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"

    return "finalizer"


def _collect_tool_results(messages: Sequence[AnyMessage]) -> dict[str, list[str]]:
    tool_call_names_by_id: dict[str, str] = {}
    results: dict[str, list[str]] = {}

    for message in messages:
        if isinstance(message, AIMessage):
            for tool_call in message.tool_calls:
                tool_call_id = tool_call.get("id")
                if tool_call_id:
                    tool_call_names_by_id[tool_call_id] = tool_call["name"]
            continue

        if message.type != "tool":
            continue

        tool_call_id = cast(str | None, getattr(message, "tool_call_id", None))
        if not tool_call_id:
            continue

        tool_name = tool_call_names_by_id.get(tool_call_id)
        if not tool_name:
            continue

        results[tool_name] = _parse_room_names(message.content)

    return results


def _parse_room_names(content: Any) -> list[str]:
    if isinstance(content, list):
        return [str(item) for item in content]

    if not isinstance(content, str):
        return []

    for parser in (json.loads, ast.literal_eval):
        try:
            value = parser(content)
        except (SyntaxError, ValueError, TypeError, json.JSONDecodeError):
            continue

        if isinstance(value, list):
            return [str(item) for item in value]

    return []