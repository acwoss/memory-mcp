import os

from fastmcp import FastMCP

from .memory_store import MemoryStore
from .models import list_event_types as _list_event_types

DEFAULT_DB_PATH = os.path.expanduser("~/.claude-memory/chroma_db")
DB_PATH = os.environ.get("MEMORY_DB_PATH", DEFAULT_DB_PATH)

mcp = FastMCP("memory-mcp")
store = MemoryStore(DB_PATH)


@mcp.tool()
def write_event(
    content: str,
    workspace: str,
    event_type: str,
    session_id: str = "",
    source: str = "",
    tags: list[str] | None = None,
    refs: list[str] | None = None,
) -> str:
    """Writes an event to the persistent log. Use list_event_types to see the valid types and when to use each one."""
    return store.write_event(
        content=content,
        workspace=workspace,
        event_type=event_type,
        session_id=session_id,
        source=source,
        tags=tags,
        refs=refs,
    )


@mcp.tool()
def search_event(
    query: str,
    workspace: str | None = None,
    session_id: str | None = None,
    event_type: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    n_results: int = 10,
) -> list[dict]:
    """Searches events by semantic similarity with optional metadata filters.

    Each result includes a "distance" field: the LOWER the value, the more similar the event
    (it is a distance, not a similarity score).
    """
    return store.search_event(
        query=query,
        workspace=workspace,
        session_id=session_id,
        event_type=event_type,
        date_from=date_from,
        date_to=date_to,
        n_results=n_results,
    )


@mcp.tool()
def get_timeline(
    date_from: str,
    date_to: str,
    workspace: str | None = None,
    session_id: str | None = None,
    event_type: str | None = None,
) -> list[dict]:
    """Lists events in chronological order within a date range, without semantic ranking."""
    return store.get_timeline(
        date_from=date_from,
        date_to=date_to,
        workspace=workspace,
        session_id=session_id,
        event_type=event_type,
    )


@mcp.tool()
def list_events_by_session(
    session_id: str,
    workspace: str | None = None,
    event_type: str | None = None,
) -> list[dict]:
    """Lists all events for a specific session_id, in chronological order, without requiring a date range."""
    return store.list_events_by_session(session_id=session_id, workspace=workspace, event_type=event_type)


@mcp.tool()
def list_event_types() -> list[dict]:
    """Lists the valid event types and a description of when to use each one."""
    return _list_event_types()


@mcp.tool()
def write_entity(
    name: str,
    content: str,
    workspace: str,
    entity_type: str = "",
    source: str = "",
    tags: list[str] | None = None,
    refs: list[str] | None = None,
) -> str:
    """Adds a new note about a named entity (append-only; does not overwrite previous notes)."""
    return store.write_entity(
        name=name,
        content=content,
        workspace=workspace,
        entity_type=entity_type,
        source=source,
        tags=tags,
        refs=refs,
    )


@mcp.tool()
def get_entity(
    name: str,
    workspace: str | None = None,
) -> list[dict]:
    """Returns all notes for an entity, in chronological order."""
    return store.get_entity(name=name, workspace=workspace)


@mcp.tool()
def search_entity(
    query: str,
    name: str | None = None,
    entity_type: str | None = None,
    workspace: str | None = None,
    n_results: int = 10,
) -> list[dict]:
    """Searches entity notes by semantic similarity with optional metadata filters."""
    return store.search_entity(
        query=query,
        name=name,
        entity_type=entity_type,
        workspace=workspace,
        n_results=n_results,
    )


@mcp.tool()
def list_entities(
    workspace: str | None = None,
) -> list[dict]:
    """Lists the distinct names of known entities (and their entity_type, when provided)."""
    return store.list_entities(workspace=workspace)


@mcp.tool()
def get_backlinks(id: str) -> list[dict]:
    """Returns events and entities whose refs contain the given id, indicating which collection they came from."""
    return store.get_backlinks(id=id)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
