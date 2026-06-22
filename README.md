# Meeting Room Finder

Meeting Room Finder is a small Python command-line sample for exploring
LangGraph tool calling. It accepts a natural-language meeting request, calls
local room-filtering tools, and prints the meeting rooms that match the
requested requirements.

> [!WARNING]
> This is an experimental project and should not be considered production-ready.

The project was created to make the mechanics of a tool-using LangGraph agent
visible. The business domain is intentionally small: meeting rooms are
hard-coded, availability is based on weekdays only, and the final answer is
computed deterministically from tool results.

## What It Does

The CLI accepts a prompt such as:

```powershell
.\.venv\Scripts\python.exe -m meeting_room_finder "I need to find a room for three people, with a projector, for Friday."
```

The graph then:

- parses the user's natural-language request into structured meeting criteria
- asks a GPT-4o-backed organizer node to call room-filtering tools
- calls separate tools for capacity, projector availability, and weekday
  availability
- records the tool results in the LangGraph message state
- intersects the returned room lists
- prints the qualifying meeting rooms

The sample supports three criteria:

- the number of attendees
- whether a projector is required
- the meeting day, from Monday to Friday

## Requirements

- Python 3.11.
- PowerShell on Windows.
- An `OPENAI_API_KEY` environment variable for OpenAI model calls.

## Setup

Create the virtual environment and install the project with development
dependencies:

```powershell
.\scripts\setup-dev.ps1
```

The setup script expects Python 3.11 at the path configured in
`scripts\setup-dev.ps1`.

## Running

Run the meeting room finder from the repository root:

```powershell
.\.venv\Scripts\python.exe -m meeting_room_finder "I need to find a room for three people, with a projector, for Friday."
```

Example output:

```text
The following rooms are available:
- Banksia Room
- Quokka Room
```

The exact model behavior can vary between runs, but the room inventory and tool
results are local and deterministic.

## Development Checks

Run formatting, linting, type checking, and tests:

```powershell
.\scripts\check.ps1
```

This runs:

- `ruff format .`
- `ruff check .`
- `pyright`
- `pytest`

## Project Structure

```text
src/meeting_room_finder/
  __main__.py  Package entry point for python -m meeting_room_finder
  cli.py       Command-line entry point and console output
  graph.py     LangGraph workflow, LLM nodes, ToolNode, and finalizer
  models.py    Meeting room model and hard-coded room inventory
  state.py     LangGraph state and structured meeting request model
  tools.py     Local meeting-room filtering tools

tests/
  test_smoke.py

scripts/
  setup-dev.ps1
  check.ps1
```

## Notes

This project is a LangGraph learning exercise, not a real room-booking system.
It deliberately uses three separate tools even though the same filtering could
be implemented more simply in one deterministic function.

The graph separates natural-language parsing, tool-calling, tool execution, and
final result calculation so the agent harness loop is easy to inspect. OpenAI
API calls may incur usage costs.

## Third-Party Notices

This project has direct runtime dependencies on third-party Python packages,
including `langgraph` (MIT), `langchain` (MIT), `langchain-openai` (MIT), and
`pydantic` (MIT). See each package's PyPI license metadata for full license and
notice terms.

## License

GNU General Public License v3.0. See the `LICENSE` file for details.
