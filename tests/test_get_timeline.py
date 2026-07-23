import time

import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_get_timeline_orders_chronologically(store):
    first_id = store.write_event(content="First observation", workspace="checkout-api", event_type="observation")
    time.sleep(0.01)
    second_id = store.write_event(content="Second observation", workspace="checkout-api", event_type="observation")

    results = store.get_timeline(date_from="2000-01-01T00:00:00Z", date_to="2100-01-01T00:00:00Z", workspace="checkout-api")

    assert [r["id"] for r in results] == [first_id, second_id]


def test_get_timeline_filters_by_workspace_and_session_id(store):
    store.write_event(content="In scope", workspace="checkout-api", event_type="observation", session_id="PROJ-1")
    store.write_event(content="Out of scope workspace", workspace="payments-api", event_type="observation", session_id="PROJ-1")
    store.write_event(content="Out of scope session", workspace="checkout-api", event_type="observation", session_id="PROJ-2")

    results = store.get_timeline(date_from="2000-01-01T00:00:00Z", date_to="2100-01-01T00:00:00Z", workspace="checkout-api", session_id="PROJ-1")

    assert len(results) == 1
    assert results[0]["content"] == "In scope"


def test_get_timeline_requires_date_from(store):
    with pytest.raises(ValueError, match="date_from and date_to are required"):
        store.get_timeline(date_from="", date_to="2100-01-01T00:00:00Z")


def test_get_timeline_requires_date_to(store):
    with pytest.raises(ValueError, match="date_from and date_to are required"):
        store.get_timeline(date_from="2000-01-01T00:00:00Z", date_to="")
