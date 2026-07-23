import time

import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_list_events_by_session_filters_by_session_id(store):
    store.write_event(content="In scope", workspace="checkout-api", event_type="observation", session_id="PROJ-1")
    store.write_event(content="Out of scope session", workspace="checkout-api", event_type="observation", session_id="PROJ-2")
    store.write_event(content="No session at all", workspace="checkout-api", event_type="observation")

    results = store.list_events_by_session(session_id="PROJ-1")

    assert len(results) == 1
    assert results[0]["content"] == "In scope"


def test_list_events_by_session_orders_chronologically(store):
    first_id = store.write_event(content="First observation", workspace="checkout-api", event_type="observation", session_id="PROJ-1")
    time.sleep(0.01)
    second_id = store.write_event(content="Second observation", workspace="checkout-api", event_type="observation", session_id="PROJ-1")

    results = store.list_events_by_session(session_id="PROJ-1")

    assert [r["id"] for r in results] == [first_id, second_id]


def test_list_events_by_session_filters_by_workspace(store):
    store.write_event(content="Right workspace", workspace="checkout-api", event_type="observation", session_id="PROJ-1")
    store.write_event(content="Wrong workspace", workspace="payments-api", event_type="observation", session_id="PROJ-1")

    results = store.list_events_by_session(session_id="PROJ-1", workspace="checkout-api")

    assert len(results) == 1
    assert results[0]["content"] == "Right workspace"


def test_list_events_by_session_filters_by_event_type(store):
    store.write_event(content="A conclusion", workspace="checkout-api", event_type="conclusion", session_id="PROJ-1")
    store.write_event(content="An observation", workspace="checkout-api", event_type="observation", session_id="PROJ-1")

    results = store.list_events_by_session(session_id="PROJ-1", event_type="conclusion")

    assert len(results) == 1
    assert results[0]["content"] == "A conclusion"


def test_list_events_by_session_rejects_empty_session_id(store):
    with pytest.raises(ValueError, match="session_id must not be empty"):
        store.list_events_by_session(session_id="")


def test_list_events_by_session_rejects_whitespace_session_id(store):
    with pytest.raises(ValueError, match="session_id must not be empty"):
        store.list_events_by_session(session_id="   ")
