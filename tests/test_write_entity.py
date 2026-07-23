import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_write_entity_returns_uuid_string(store):
    entity_id = store.write_entity(
        name="checkout-api",
        content="Handles cart and payment orchestration",
        workspace="checkout-api",
    )
    assert isinstance(entity_id, str)
    assert len(entity_id) == 36


def test_write_entity_persists_all_metadata(store):
    entity_id = store.write_entity(
        name="exponential-backoff-pattern",
        content="Retries double the wait time after each failure, capped at 30s",
        workspace="checkout-api",
        entity_type="pattern",
        source="manual",
        tags=["retry", "resilience"],
        refs=["some-event-id"],
    )
    result = store._entities.get(ids=[entity_id])
    metadata = result["metadatas"][0]
    assert metadata["name"] == "exponential-backoff-pattern"
    assert metadata["entity_type"] == "pattern"
    assert metadata["workspace"] == "checkout-api"
    assert metadata["source"] == "manual"
    assert metadata["tags"] == "retry,resilience"
    assert metadata["refs"] == "some-event-id"
    assert "timestamp" in metadata
    assert "timestamp_epoch" in metadata


def test_write_entity_defaults_entity_type_to_empty_string(store):
    entity_id = store.write_entity(name="checkout-api", content="A service", workspace="checkout-api")
    result = store._entities.get(ids=[entity_id])
    assert result["metadatas"][0]["entity_type"] == ""


def test_write_entity_accepts_arbitrary_entity_type(store):
    for entity_type in ["service", "person", "pattern", "library", "anything-goes"]:
        entity_id = store.write_entity(name="some-name", content="some content", workspace="checkout-api", entity_type=entity_type)
        result = store._entities.get(ids=[entity_id])
        assert result["metadatas"][0]["entity_type"] == entity_type


def test_write_entity_rejects_empty_name(store):
    with pytest.raises(ValueError, match="name must not be empty"):
        store.write_entity(name="", content="some content", workspace="checkout-api")


def test_write_entity_rejects_empty_content(store):
    with pytest.raises(ValueError, match="content must not be empty"):
        store.write_entity(name="checkout-api", content="", workspace="checkout-api")


def test_write_entity_rejects_empty_workspace(store):
    with pytest.raises(ValueError, match="workspace must not be empty"):
        store.write_entity(name="checkout-api", content="some content", workspace="")


def test_write_entity_does_not_overwrite_previous_notes(store):
    first_id = store.write_entity(name="checkout-api", content="First note", workspace="checkout-api")
    second_id = store.write_entity(name="checkout-api", content="Second note", workspace="checkout-api")

    result = store._entities.get(ids=[first_id, second_id])
    assert len(result["ids"]) == 2
