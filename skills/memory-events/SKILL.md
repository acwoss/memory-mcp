---
name: memory-events
description: Use when logging a finding, decision, piece of evidence, or open question during technical work, or when resuming a previous investigation/session — covers write_event, search_event, get_timeline, list_events_by_session, and list_event_types.
---

# Events: the Chronological Memory Log

Events are an append-only, chronological log. There is no edit or delete tool — to correct a past event, write a new one with `event_type="correction"` and `refs=[<id of the event being corrected>]`.

## Tools

- `write_event(content, workspace, event_type, session_id="", source="", tags=None, refs=None) -> str` — returns the new event's id.
- `search_event(query, workspace=None, session_id=None, event_type=None, date_from=None, date_to=None, n_results=10) -> list[dict]` — semantic search; each result has a `distance` field (lower = more similar; it's a distance, not a similarity score).
- `get_timeline(date_from, date_to, workspace=None, session_id=None, event_type=None) -> list[dict]` — chronological listing over a required date range, no semantic ranking.
- `list_events_by_session(session_id, workspace=None, event_type=None) -> list[dict]` — every event for a known `session_id`, chronologically, no date range needed.
- `list_event_types() -> list[dict]` — the current valid `event_type` values and when to use each.

## When to write an event

Write an event whenever a finding, piece of evidence, decision, action, correction, question, hypothesis, or recommendation worth persisting comes up during work. **Don't assume a fixed list of `event_type` values** — they can change over time. If in doubt, call `list_event_types()` first; it returns the authoritative, current list with a description of when to use each.

Always consider:
- `workspace`: the service/repository/area of work this event belongs to.
- `session_id`: an identifier for the ongoing session or task (e.g. a ticket key), omitted (`""`) if there isn't one.
- `source`: for `evidence` events, where the content came from (e.g. `new_relic`, `aws_cloudwatch`, `log_file:/path/to/file.log`).
- `tags`: optional free-form keywords (e.g. `["errors", "spike"]`) to improve later filtering and search.

Prefer several small, specific events over one large event that tries to cover everything — it improves semantic search later and gives finer-grained timelines/reports.

For `evidence` events, embed the full raw content (the log excerpt, the query result) in `content` — not just a summary.

## When to retrieve events

- Use `search_event` when you have a query but don't know exactly when or where the answer is — semantic similarity search across content.
- Use `get_timeline` when you need a chronological report over a known date range (`date_from`/`date_to` in ISO 8601, e.g. `2025-01-15T00:00:00Z`).
- Use `list_events_by_session` to resume a known session/task without needing to know a date range.
