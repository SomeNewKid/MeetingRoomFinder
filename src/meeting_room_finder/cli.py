"""Command-line interface for the application."""

from __future__ import annotations

import sys

from meeting_room_finder.graph import run_meeting_room_finder_graph
from meeting_room_finder.state import MeetingRoomState

MAX_ITERATIONS = 7

VERBOSE_DEBUGGING = False


def main(argv: list[str] | None = None) -> int:
    """Run the command-line interface."""
    prompt = _get_prompt(argv)
    if not prompt:
        example = "For three people, with a projector, for Friday."
        raise SystemExit(f'Usage: python -m meeting_room_finder "{example}"')
    
    final_state: MeetingRoomState = (
        run_meeting_room_finder_graph(prompt, MAX_ITERATIONS)
    )

    final_room_names = final_state["final_room_names"]

    if final_room_names:
        plural_s = "" if len(final_room_names) == 1 else "s"
        plural_word = "is" if len(final_room_names) == 1 else "are"
        print(f"The following room{plural_s} {plural_word} available:")
        for room_name in final_room_names:
            print("- ", room_name)
        
        return 0

    meeting_request = final_state["meeting_request"]

    if not meeting_request:
        print("Meeting request could not be parsed.")
        return 1
    
    print("No meeting room available for those requirements.")
    if VERBOSE_DEBUGGING:
        print("- Number of attendees:", meeting_request.attendee_count)
        print("- Projector needed:", meeting_request.projector_required)
        print("- Day of the week:", meeting_request.day_of_week)

        _print_meeting_room_names(
            "Capacity rooms", 
            final_state["capacity_room_names"]
            )
        _print_meeting_room_names(
            "Projector rooms", 
            final_state["projector_room_names"]
            )
        _print_meeting_room_names(
            "Day of of week rooms", 
            final_state["day_room_names"]
            )

    return 0


def _get_prompt(argv: list[str] | None = None) -> str:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        return ""

    return args[0]

def _print_meeting_room_names(title: str, room_names: list[str] | None) -> None:
    buffer = title + ":"
    if room_names is None:
        buffer += " None"
    else:
        separator = " "
        for room_name in room_names:
            buffer += f"{separator}{room_name}"
            separator = " ,"
    
    print(buffer)
