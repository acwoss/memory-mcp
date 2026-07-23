import time

import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_list_entities_returns_distinct_names(store):
    store.write_entity(name="checkout-api", content="First note", workspace="checkout-api", entity_type="service")
    store.write_entity(name="checkout-api", content="Second note", workspace="checkout-api", entity_type="service")
    store.write_entity(name="payments-api", content="Another entity", workspace="checkout-api", entity_type="service")

    results = store.list_entities()

    assert sorted(r["name"] for r in results) == ["checkout-api", "payments-api"]


def test_list_entities_includes_entity_type(store):
    store.write_entity(name="checkout-api", content="A note", workspace="checkout-api", entity_type="service")

    results = store.list_entities()

    assert results == [{"name": "checkout-api", "entity_type": "service"}]


def test_list_entities_filters_by_workspace(store):
    store.write_entity(name="checkout-api", content="Right workspace", workspace="checkout-api")
    store.write_entity(name="payments-api", content="Wrong workspace", workspace="other-workspace")

    results = store.list_entities(workspace="checkout-api")

    assert [r["name"] for r in results] == ["checkout-api"]


def test_list_entities_returns_empty_list_when_none_exist(store):
    assert store.list_entities() == []


def test_list_entities_uses_most_recent_entity_type(store):
    # Write two notes for the same entity with different entity_type values
    store.write_entity(name="checkout-api", content="First note", workspace="checkout-api", entity_type="")
    time.sleep(0.01)  # Ensure distinct timestamp
    store.write_entity(name="checkout-api", content="Second note", workspace="checkout-api", entity_type="service")

    results = store.list_entities()

    # Should return the most recent entity_type ("service"), not the first one ("")
    assert results == [{"name": "checkout-api", "entity_type": "service"}]
