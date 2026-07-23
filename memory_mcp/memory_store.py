import os
import uuid
from datetime import datetime, timezone

import chromadb
from chromadb.config import Settings

from .models import validate_event_type, parse_iso8601

EVENTS_COLLECTION_NAME = "events"
ENTITIES_COLLECTION_NAME = "entities"


def _list_to_csv(values):
    if not values:
        return ""
    return ",".join(values)


def _csv_to_list(value):
    if not value:
        return []
    return value.split(",")


def _require_non_empty(value, field_name):
    if not value or not value.strip():
        raise ValueError(f"{field_name} must not be empty")


def _combine_clauses(clauses):
    if not clauses:
        return None
    if len(clauses) == 1:
        return clauses[0]
    return {"$and": clauses}


def _metadata_to_event(id_, document, metadata, distance=None):
    event = {
        "id": id_,
        "content": document,
        "workspace": metadata["workspace"],
        "session_id": metadata.get("session_id", ""),
        "event_type": metadata["event_type"],
        "source": metadata.get("source", ""),
        "tags": _csv_to_list(metadata.get("tags", "")),
        "refs": _csv_to_list(metadata.get("refs", "")),
        "timestamp": metadata["timestamp"],
    }
    if distance is not None:
        event["distance"] = distance
    return event


def _metadata_to_entity(id_, document, metadata, distance=None):
    entity = {
        "id": id_,
        "content": document,
        "name": metadata["name"],
        "entity_type": metadata.get("entity_type", ""),
        "workspace": metadata["workspace"],
        "source": metadata.get("source", ""),
        "tags": _csv_to_list(metadata.get("tags", "")),
        "refs": _csv_to_list(metadata.get("refs", "")),
        "timestamp": metadata["timestamp"],
    }
    if distance is not None:
        entity["distance"] = distance
    return entity


def _build_events_where(*, workspace=None, session_id=None, event_type=None, date_from=None, date_to=None):
    clauses = []
    if workspace is not None:
        clauses.append({"workspace": workspace})
    if session_id is not None:
        clauses.append({"session_id": session_id})
    if event_type is not None:
        clauses.append({"event_type": event_type})
    if date_from:
        clauses.append({"timestamp_epoch": {"$gte": parse_iso8601(date_from).timestamp()}})
    if date_to:
        clauses.append({"timestamp_epoch": {"$lte": parse_iso8601(date_to).timestamp()}})
    return _combine_clauses(clauses)


def _build_entities_where(*, workspace=None, name=None, entity_type=None):
    clauses = []
    if workspace is not None:
        clauses.append({"workspace": workspace})
    if name is not None:
        clauses.append({"name": name})
    if entity_type is not None:
        clauses.append({"entity_type": entity_type})
    return _combine_clauses(clauses)


class MemoryStore:
    def __init__(self, db_path):
        self._ensure_writable(db_path)
        self._client = chromadb.PersistentClient(path=db_path, settings=Settings(anonymized_telemetry=False))
        self._events = self._client.get_or_create_collection(name=EVENTS_COLLECTION_NAME)
        self._entities = self._client.get_or_create_collection(name=ENTITIES_COLLECTION_NAME)

    @staticmethod
    def _ensure_writable(db_path):
        try:
            os.makedirs(db_path, exist_ok=True)
            probe = os.path.join(db_path, ".write_test")
            with open(probe, "w") as fh:
                fh.write("ok")
            os.remove(probe)
        except OSError as exc:
            raise RuntimeError(f"Memory database directory is not writable: {db_path}") from exc

    def write_event(self, content, workspace, event_type, session_id="", source="", tags=None, refs=None):
        _require_non_empty(content, "content")
        _require_non_empty(workspace, "workspace")
        event_type = validate_event_type(event_type)

        event_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        metadata = {
            # timestamp_epoch (float) enables numeric range filtering in Chroma's where clause;
            # timestamp (ISO string) is for human-readable output
            "timestamp": now.isoformat(),
            "timestamp_epoch": now.timestamp(),
            "workspace": workspace,
            "session_id": session_id or "",
            "event_type": event_type,
            "source": source or "",
            "tags": _list_to_csv(tags),
            "refs": _list_to_csv(refs),
        }
        self._events.add(ids=[event_id], documents=[content], metadatas=[metadata])
        return event_id

    def search_event(self, query, workspace=None, session_id=None, event_type=None, date_from=None, date_to=None, n_results=10):
        _require_non_empty(query, "query")
        where = _build_events_where(workspace=workspace, session_id=session_id, event_type=event_type, date_from=date_from, date_to=date_to)
        result = self._events.query(query_texts=[query], n_results=n_results, where=where)
        return [
            _metadata_to_event(id_, document, metadata, distance)
            for id_, document, metadata, distance in zip(
                result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
            )
        ]

    def get_timeline(self, date_from, date_to, workspace=None, session_id=None, event_type=None):
        if not date_from or not date_to:
            raise ValueError("date_from and date_to are required")
        where = _build_events_where(workspace=workspace, session_id=session_id, event_type=event_type, date_from=date_from, date_to=date_to)
        return self._get_sorted_events(where)

    def list_events_by_session(self, session_id, workspace=None, event_type=None):
        _require_non_empty(session_id, "session_id")
        where = _build_events_where(workspace=workspace, session_id=session_id, event_type=event_type)
        return self._get_sorted_events(where)

    def _get_sorted_events(self, where):
        result = self._events.get(where=where)
        rows = sorted(
            zip(result["ids"], result["documents"], result["metadatas"]),
            key=lambda row: row[2]["timestamp_epoch"],
        )
        return [_metadata_to_event(id_, document, metadata) for id_, document, metadata in rows]

    def write_entity(self, name, content, workspace, entity_type="", source="", tags=None, refs=None):
        _require_non_empty(name, "name")
        _require_non_empty(content, "content")
        _require_non_empty(workspace, "workspace")

        entity_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        metadata = {
            "timestamp": now.isoformat(),
            "timestamp_epoch": now.timestamp(),
            "name": name,
            "entity_type": entity_type or "",
            "workspace": workspace,
            "source": source or "",
            "tags": _list_to_csv(tags),
            "refs": _list_to_csv(refs),
        }
        self._entities.add(ids=[entity_id], documents=[content], metadatas=[metadata])
        return entity_id

    def get_entity(self, name, workspace=None):
        _require_non_empty(name, "name")
        where = _build_entities_where(workspace=workspace, name=name)
        return self._get_sorted_entities(where)

    def search_entity(self, query, name=None, entity_type=None, workspace=None, n_results=10):
        _require_non_empty(query, "query")
        where = _build_entities_where(workspace=workspace, name=name, entity_type=entity_type)
        result = self._entities.query(query_texts=[query], n_results=n_results, where=where)
        return [
            _metadata_to_entity(id_, document, metadata, distance)
            for id_, document, metadata, distance in zip(
                result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
            )
        ]

    def list_entities(self, workspace=None):
        where = _build_entities_where(workspace=workspace)
        result = self._entities.get(where=where)
        rows = sorted(result["metadatas"], key=lambda metadata: metadata["timestamp_epoch"])
        seen = {}
        for metadata in rows:
            name = metadata["name"]
            seen[name] = metadata.get("entity_type", "")
        return [{"name": name, "entity_type": entity_type} for name, entity_type in sorted(seen.items())]

    def _get_sorted_entities(self, where):
        result = self._entities.get(where=where)
        rows = sorted(
            zip(result["ids"], result["documents"], result["metadatas"]),
            key=lambda row: row[2]["timestamp_epoch"],
        )
        return [_metadata_to_entity(id_, document, metadata) for id_, document, metadata in rows]

    def get_backlinks(self, id):
        _require_non_empty(id, "id")
        results = []

        events = self._events.get()
        for id_, document, metadata in zip(events["ids"], events["documents"], events["metadatas"]):
            if id in _csv_to_list(metadata.get("refs", "")):
                results.append({**_metadata_to_event(id_, document, metadata), "collection": "events"})

        entities = self._entities.get()
        for id_, document, metadata in zip(entities["ids"], entities["documents"], entities["metadatas"]):
            if id in _csv_to_list(metadata.get("refs", "")):
                results.append({**_metadata_to_entity(id_, document, metadata), "collection": "entities"})

        return sorted(results, key=lambda item: item["timestamp"])
