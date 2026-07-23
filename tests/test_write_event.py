import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_write_event_returns_uuid_string(store):
    event_id = store.write_event(
        content="Root cause: connection pool exhaustion",
        workspace="checkout-api",
        event_type="conclusion",
    )
    assert isinstance(event_id, str)
    assert len(event_id) == 36


def test_write_event_persists_all_metadata(store):
    event_id = store.write_event(
        content="Found in New Relic: 500 errors spike at 14:32 UTC",
        workspace="checkout-api",
        event_type="evidence",
        session_id="PROJ-123",
        source="new_relic",
        tags=["errors", "spike"],
        refs=["some-other-id"],
    )
    result = store._events.get(ids=[event_id])
    metadata = result["metadatas"][0]
    assert metadata["workspace"] == "checkout-api"
    assert metadata["session_id"] == "PROJ-123"
    assert metadata["event_type"] == "evidence"
    assert metadata["source"] == "new_relic"
    assert metadata["tags"] == "errors,spike"
    assert metadata["refs"] == "some-other-id"
    assert "timestamp" in metadata
    assert "timestamp_epoch" in metadata


def test_write_event_rejects_empty_content(store):
    with pytest.raises(ValueError, match="content must not be empty"):
        store.write_event(content="", workspace="checkout-api", event_type="observation")


def test_write_event_rejects_empty_workspace(store):
    with pytest.raises(ValueError, match="workspace must not be empty"):
        store.write_event(content="some observation", workspace="", event_type="observation")


def test_write_event_rejects_invalid_event_type(store):
    with pytest.raises(ValueError, match="Invalid event_type"):
        store.write_event(content="some observation", workspace="checkout-api", event_type="not_a_type")


def test_write_event_accepts_all_types(store):
    for event_type in ["observation", "evidence", "conclusion", "action", "correction", "question", "hypothesis", "recommendation"]:
        event_id = store.write_event(
            content=f"Testing {event_type} type",
            workspace="checkout-api",
            event_type=event_type,
        )
        result = store._events.get(ids=[event_id])
        assert result["metadatas"][0]["event_type"] == event_type
