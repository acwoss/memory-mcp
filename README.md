# memory-mcp

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/acwoss/memory-mcp/actions/workflows/test.yml/badge.svg)](https://github.com/acwoss/memory-mcp/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)

Persistent memory for AI coding agents — backed by a local ChromaDB instance, 100% offline after a one-time embedding-model download. No cloud service, no API keys, no data leaving your machine.

## How it thinks about memory

`memory-mcp` organizes memory into two collections plus one cross-collection lookup:

- **Events** — an append-only, chronological log of findings, decisions, evidence, and questions.
- **Entities** — named, append-only knowledge pages about something with its own identity (a service, a person, a pattern, a library) that accumulate notes over time.
- **Backlinks** — cross-references between events and entities.

This README stays high-level on purpose — the full usage guidance ships as Claude Code skills (`skills/memory-mcp`, `skills/memory-events`, `skills/memory-entities`, `skills/memory-backlinks`), so the two don't drift out of sync.

## Installation

Add the marketplace and install the plugin from within Claude Code:

```
/plugin marketplace add acwoss/marketplace
/plugin install memory-mcp
```

This registers the MCP server (run locally via `uvx`, no extra setup) and the four skills above.

## Configuration

By default, the database is stored at `~/.claude-memory/chroma_db`. To use a different path, set the `MEMORY_DB_PATH` environment variable before starting Claude Code.

The first time `write_event` or `search_event` runs, ChromaDB downloads the `all-MiniLM-L6-v2` embedding model (~80MB, ONNX format) if it isn't already cached at `~/.cache/chroma/onnx_models/`. This is a one-time download; every call after that is fully offline.

## Development

```bash
uv sync --extra dev
uv run pytest -v
```

## Tools

### Events (chronological log)

| Tool | Signature | Purpose |
|---|---|---|
| `write_event` | `(content, workspace, event_type, session_id="", source="", tags=None, refs=None) -> str` | Log a finding, decision, or piece of evidence |
| `search_event` | `(query, workspace=None, session_id=None, event_type=None, date_from=None, date_to=None, n_results=10) -> list[dict]` | Semantic search over events |
| `get_timeline` | `(date_from, date_to, workspace=None, session_id=None, event_type=None) -> list[dict]` | Chronological report over a date range |
| `list_events_by_session` | `(session_id, workspace=None, event_type=None) -> list[dict]` | Every event for a known session |
| `list_event_types` | `() -> list[dict]` | The current valid `event_type` values |

### Entities (durable knowledge pages)

| Tool | Signature | Purpose |
|---|---|---|
| `write_entity` | `(name, content, workspace, entity_type="", source="", tags=None, refs=None) -> str` | Add a note to a named entity |
| `get_entity` | `(name, workspace=None) -> list[dict]` | All notes for a known entity name |
| `search_entity` | `(query, name=None, entity_type=None, workspace=None, n_results=10) -> list[dict]` | Semantic search over entity notes |
| `list_entities` | `(workspace=None) -> list[dict]` | Distinct entity names known so far |

### Cross-collection

| Tool | Signature | Purpose |
|---|---|---|
| `get_backlinks` | `(id) -> list[dict]` | Everything that references a given event or entity id |

See the skills in `skills/` for detailed guidance on when and how to use each tool.

## License

MIT — see [LICENSE](LICENSE).
