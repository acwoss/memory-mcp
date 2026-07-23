import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_search_event_filters_by_workspace(store):
    store.write_event(content="Connection pool exhausted under load", workspace="checkout-api", event_type="conclusion")
    store.write_event(content="Connection pool exhausted under load", workspace="payments-api", event_type="conclusion")

    results = store.search_event(query="connection pool", workspace="checkout-api")

    assert len(results) == 1
    assert results[0]["workspace"] == "checkout-api"


def test_search_event_filters_by_session_id(store):
    store.write_event(content="Root cause identified", workspace="checkout-api", event_type="conclusion", session_id="PROJ-100")
    store.write_event(content="Root cause identified", workspace="checkout-api", event_type="conclusion", session_id="PROJ-200")

    results = store.search_event(query="root cause", session_id="PROJ-100")

    assert len(results) == 1
    assert results[0]["session_id"] == "PROJ-100"


def test_search_event_filters_by_event_type(store):
    store.write_event(content="Restarted the service", workspace="checkout-api", event_type="action")
    store.write_event(content="Restarted the service", workspace="checkout-api", event_type="observation")

    results = store.search_event(query="restarted", event_type="action")

    assert len(results) == 1
    assert results[0]["event_type"] == "action"


def test_search_event_filters_by_date_range(store):
    store.write_event(content="Old observation about latency", workspace="checkout-api", event_type="observation")

    results_in_range = store.search_event(query="latency", date_from="2000-01-01T00:00:00Z", date_to="2100-01-01T00:00:00Z")
    results_out_of_range = store.search_event(query="latency", date_from="2000-01-01T00:00:00Z", date_to="2000-06-01T00:00:00Z")

    assert len(results_in_range) == 1
    assert len(results_out_of_range) == 0


def test_search_event_most_similar_result_first(store):
    store.write_event(content="The database connection pool was exhausted causing 500 errors", workspace="checkout-api", event_type="conclusion")
    store.write_event(content="Updated the marketing landing page copy", workspace="checkout-api", event_type="action")

    results = store.search_event(query="database connection pool exhausted", workspace="checkout-api", n_results=2)

    assert "connection pool" in results[0]["content"]


def test_search_event_rejects_empty_query(store):
    with pytest.raises(ValueError, match="query must not be empty"):
        store.search_event(query="")


def test_search_event_returns_tags_and_refs_as_lists(store):
    store.write_event(
        content="Found in New Relic: 500 errors spike at 14:32 UTC",
        workspace="checkout-api",
        event_type="evidence",
        tags=["errors", "spike"],
        refs=["some-id"],
    )

    results = store.search_event(query="errors spike", workspace="checkout-api")

    assert len(results) == 1
    assert results[0]["tags"] == ["errors", "spike"]
    assert results[0]["refs"] == ["some-id"]
