---
name: memory-mcp
description: Use when you need persistent memory across sessions or projects — recalling context from a previous investigation, session, or workspace, or deciding whether to check existing memory before starting new work. Entry point for the memory-mcp tool family; points to memory-events, memory-entities, and memory-backlinks for details.
---

# Persistent Memory (memory-mcp)

`memory-mcp` is a local MCP server that gives you memory across sessions and projects, backed by a local ChromaDB instance (no network calls beyond a one-time embedding-model download). It organizes memory into two collections plus one cross-collection lookup:

- **Events** — an append-only, chronological log of findings, decisions, evidence, and questions. See `memory-events`.
- **Entities** — named, append-only knowledge pages about something with its own identity (a service, a person, a pattern, a library) that accumulate notes over time. See `memory-entities`.
- **Backlinks** — cross-references between events and entities, letting you find what points at a given record. See `memory-backlinks`.

## The one rule that applies everywhere

Before starting work tied to a known `workspace` (and `session_id`, if there is one), search existing memory first — don't start from a blank slate. Use `search_event`/`list_events_by_session`/`get_timeline` (see `memory-events`) and `get_entity`/`search_entity` (see `memory-entities`) to recover what's already known.

## Where to go next

- Logging or recalling a finding, decision, or piece of evidence tied to a point in time → `memory-events`.
- Documenting or looking up durable knowledge about a named thing (a service, a person, a pattern) → `memory-entities`.
- Figuring out what references a specific event or entity → `memory-backlinks`.
