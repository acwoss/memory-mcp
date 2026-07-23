import pytest

from memory_mcp.memory_store import MemoryStore


@pytest.fixture
def store(tmp_path):
    return MemoryStore(str(tmp_path / "chroma_db"))


def test_get_backlinks_finds_event_referencing_event(store):
    original_id = store.write_event(content="Original observation", workspace="checkout-api", event_type="observation")
    correction_id = store.write_event(content="Correcting the above", workspace="checkout-api", event_type="correction", refs=[original_id])

    results = store.get_backlinks(original_id)

    assert len(results) == 1
    assert results[0]["id"] == correction_id
    assert results[0]["collection"] == "events"


def test_get_backlinks_finds_entity_referencing_event(store):
    event_id = store.write_event(content="Deployed a fix", workspace="checkout-api", event_type="action")
    entity_id = store.write_entity(name="checkout-api", content="Fixed via a deploy", workspace="checkout-api", refs=[event_id])

    results = store.get_backlinks(event_id)

    assert len(results) == 1
    assert results[0]["id"] == entity_id
    assert results[0]["collection"] == "entities"


def test_get_backlinks_finds_event_referencing_entity(store):
    entity_id = store.write_entity(name="checkout-api", content="A backend service", workspace="checkout-api")
    event_id = store.write_event(content="Investigated checkout-api", workspace="checkout-api", event_type="observation", refs=[entity_id])

    results = store.get_backlinks(entity_id)

    assert len(results) == 1
    assert results[0]["id"] == event_id
    assert results[0]["collection"] == "events"


def test_get_backlinks_finds_entity_referencing_entity(store):
    first_id = store.write_entity(name="checkout-api", content="A backend service", workspace="checkout-api")
    second_id = store.write_entity(name="payments-api", content="Related to checkout-api", workspace="checkout-api", refs=[first_id])

    results = store.get_backlinks(first_id)

    assert len(results) == 1
    assert results[0]["id"] == second_id
    assert results[0]["collection"] == "entities"


def test_get_backlinks_returns_empty_list_when_unreferenced(store):
    lonely_id = store.write_event(content="Nobody references this", workspace="checkout-api", event_type="observation")

    assert store.get_backlinks(lonely_id) == []


def test_get_backlinks_rejects_empty_id(store):
    with pytest.raises(ValueError, match="id must not be empty"):
        store.get_backlinks("")
