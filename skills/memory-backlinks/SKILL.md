---
name: memory-backlinks
description: Use when you need to find what references a specific event or entity — e.g. before changing or correcting something, to see what depends on it. Covers get_backlinks.
---

# Backlinks: Cross-Collection References

`get_backlinks(id) -> list[dict]` returns every event and entity whose `refs` field contains the given `id`, each tagged with a `collection` field (`"events"` or `"entities"`) showing where it came from. It's the equivalent of a "linked mentions" panel in a notes tool.

## When to use it

Before changing your understanding of something — correcting an event, adding a note to an entity — call `get_backlinks` on the id you're about to touch to see what already points at it. This is impact analysis: it tells you what other events or entities were built on top of the thing you're reconsidering.

## Where the id comes from

The `id` passed to `get_backlinks` always comes from a previous call:
- `write_event` and `write_entity` return the new record's id directly.
- `get_entity`, `search_event`, `search_entity`, `get_timeline`, and `list_events_by_session` all return records that carry an `id` field.
