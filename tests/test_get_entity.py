import time

import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_get_entity_returns_all_notes_for_name(store):
    store.write_entity(name="checkout-api", content="In scope", workspace="checkout-api")
    store.write_entity(name="payments-api", content="Different entity", workspace="checkout-api")

    results = store.get_entity(name="checkout-api")

    assert len(results) == 1
    assert results[0]["content"] == "In scope"


def test_get_entity_orders_chronologically(store):
    first_id = store.write_entity(name="checkout-api", content="First note", workspace="checkout-api")
    time.sleep(0.01)
    second_id = store.write_entity(name="checkout-api", content="Second note", workspace="checkout-api")

    results = store.get_entity(name="checkout-api")

    assert [r["id"] for r in results] == [first_id, second_id]


def test_get_entity_filters_by_workspace(store):
    store.write_entity(name="checkout-api", content="Right workspace", workspace="checkout-api")
    store.write_entity(name="checkout-api", content="Wrong workspace", workspace="payments-api")

    results = store.get_entity(name="checkout-api", workspace="checkout-api")

    assert len(results) == 1
    assert results[0]["content"] == "Right workspace"


def test_get_entity_rejects_empty_name(store):
    with pytest.raises(ValueError, match="name must not be empty"):
        store.get_entity(name="")
