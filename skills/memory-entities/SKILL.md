---
name: memory-entities
description: Use when documenting or looking up durable knowledge about something with its own identity — a service, a person, a concept, a code pattern — that's worth consulting beyond the current task. Covers write_entity, get_entity, search_entity, and list_entities.
---

# Entities: Durable Knowledge Pages

Entities are named, append-only knowledge pages. Each `write_entity` call adds a new note to that entity (identified by `name`); it never overwrites or deletes a previous note. There is no edit or delete tool for entities, mirroring events.

## Tools

- `write_entity(name, content, workspace, entity_type="", source="", tags=None, refs=None) -> str` — returns the new note's id.
- `get_entity(name, workspace=None) -> list[dict]` — every note for that exact `name`, chronologically.
- `search_entity(query, name=None, entity_type=None, workspace=None, n_results=10) -> list[dict]` — semantic search over entity notes; results carry a `distance` field (lower = more similar).
- `list_entities(workspace=None) -> list[dict]` — distinct entity names known so far, with their `entity_type` when set.

## When to write a note

Use `write_entity` for durable, reusable knowledge about something with its own identity — a service, a person, a concept, a code pattern — worth consulting beyond the current task. `entity_type` is free-form (e.g. `service`, `person`, `pattern`, `library`) — use whatever fits, there's no fixed list to match.

Before writing about something that might already be documented, check first:
- `get_entity(name)` if you already know the exact name.
- `search_entity`/`list_entities` if you don't.

## When to read notes

Call `get_entity(name)` and synthesize the chronologically-ordered notes it returns into a single, current understanding — don't treat each note in isolation, since later notes may refine or update earlier ones without replacing them.
