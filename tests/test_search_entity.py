import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_search_entity_filters_by_name(store):
    store.write_entity(name="checkout-api", content="Handles cart and payment orchestration", workspace="checkout-api")
    store.write_entity(name="payments-api", content="Handles cart and payment orchestration", workspace="checkout-api")

    results = store.search_entity(query="payment orchestration", name="checkout-api")

    assert len(results) == 1
    assert results[0]["name"] == "checkout-api"


def test_search_entity_filters_by_entity_type(store):
    store.write_entity(name="checkout-api", content="A backend service", workspace="checkout-api", entity_type="service")
    store.write_entity(name="retry-pattern", content="A backend service pattern", workspace="checkout-api", entity_type="pattern")

    results = store.search_entity(query="backend service", entity_type="service")

    assert len(results) == 1
    assert results[0]["entity_type"] == "service"


def test_search_entity_filters_by_workspace(store):
    store.write_entity(name="checkout-api", content="Handles cart orchestration", workspace="checkout-api")
    store.write_entity(name="checkout-api", content="Handles cart orchestration", workspace="payments-api")

    results = store.search_entity(query="cart orchestration", workspace="checkout-api")

    assert len(results) == 1
    assert results[0]["workspace"] == "checkout-api"


def test_search_entity_rejects_empty_query(store):
    with pytest.raises(ValueError, match="query must not be empty"):
        store.search_entity(query="")


def test_search_entity_returns_tags_and_refs_as_lists(store):
    store.write_entity(
        name="checkout-api",
        content="Handles cart and payment orchestration",
        workspace="checkout-api",
        tags=["backend", "critical"],
        refs=["some-id"],
    )

    results = store.search_entity(query="payment orchestration", name="checkout-api")

    assert len(results) == 1
    assert results[0]["tags"] == ["backend", "critical"]
    assert results[0]["refs"] == ["some-id"]
