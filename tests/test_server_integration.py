import importlib

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError


@pytest.fixture
def server_module(tmp_path, monkeypatch):
    monkeypatch.setenv("MEMORY_DB_PATH", str(tmp_path / "chroma_db"))
    import memory_mcp.server as server
    importlib.reload(server)
    return server


async def test_write_and_search_event_round_trip(server_module):
    async with Client(server_module.mcp) as client:
        write_result = await client.call_tool("write_event", {
            "content": "Root cause: thread pool starvation",
            "workspace": "checkout-api",
            "event_type": "conclusion",
        })
        event_id = write_result.data

        search_result = await client.call_tool("search_event", {
            "query": "thread pool starvation",
            "workspace": "checkout-api",
        })

    assert isinstance(event_id, str)
    assert len(search_result.data) == 1
    assert search_result.data[0]["id"] == event_id


async def test_get_timeline_requires_date_range_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        with pytest.raises(ToolError, match="date_from and date_to are required"):
            await client.call_tool("get_timeline", {"date_from": "", "date_to": ""})


async def test_list_event_types_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        result = await client.call_tool("list_event_types", {})

    values = [item["value"] for item in result.data]
    assert values == [
        "observation", "evidence", "conclusion", "action", "correction",
        "question", "hypothesis", "recommendation",
    ]
    for item in result.data:
        assert item["description"].strip() != ""


async def test_list_events_by_session_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        write_result = await client.call_tool("write_event", {
            "content": "Root cause identified for PROJ-1",
            "workspace": "checkout-api",
            "event_type": "conclusion",
            "session_id": "PROJ-1",
        })
        event_id = write_result.data

        list_result = await client.call_tool("list_events_by_session", {"session_id": "PROJ-1"})

    assert len(list_result.data) == 1
    assert list_result.data[0]["id"] == event_id


async def test_list_events_by_session_rejects_empty_session_id_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        with pytest.raises(ToolError, match="session_id must not be empty"):
            await client.call_tool("list_events_by_session", {"session_id": ""})


async def test_write_and_get_entity_round_trip(server_module):
    async with Client(server_module.mcp) as client:
        write_result = await client.call_tool("write_entity", {
            "name": "checkout-api",
            "content": "Handles cart and payment orchestration",
            "workspace": "checkout-api",
        })
        entity_id = write_result.data

        get_result = await client.call_tool("get_entity", {"name": "checkout-api"})

    assert isinstance(entity_id, str)
    assert len(get_result.data) == 1
    assert get_result.data[0]["id"] == entity_id


async def test_write_entity_rejects_empty_name_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        with pytest.raises(ToolError, match="name must not be empty"):
            await client.call_tool("write_entity", {"name": "", "content": "some content", "workspace": "checkout-api"})


async def test_search_entity_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        await client.call_tool("write_entity", {
            "name": "checkout-api",
            "content": "Handles cart and payment orchestration",
            "workspace": "checkout-api",
        })

        search_result = await client.call_tool("search_entity", {"query": "payment orchestration"})

    assert len(search_result.data) == 1
    assert search_result.data[0]["name"] == "checkout-api"


async def test_list_entities_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        await client.call_tool("write_entity", {
            "name": "checkout-api",
            "content": "Handles cart and payment orchestration",
            "workspace": "checkout-api",
            "entity_type": "service",
        })

        list_result = await client.call_tool("list_entities", {})

    assert list_result.data == [{"name": "checkout-api", "entity_type": "service"}]


async def test_get_backlinks_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        write_result = await client.call_tool("write_event", {
            "content": "Original observation",
            "workspace": "checkout-api",
            "event_type": "observation",
        })
        original_id = write_result.data

        await client.call_tool("write_event", {
            "content": "Correcting the above",
            "workspace": "checkout-api",
            "event_type": "correction",
            "refs": [original_id],
        })

        backlinks_result = await client.call_tool("get_backlinks", {"id": original_id})

    assert len(backlinks_result.data) == 1
    assert backlinks_result.data[0]["collection"] == "events"


async def test_get_backlinks_rejects_empty_id_via_mcp(server_module):
    async with Client(server_module.mcp) as client:
        with pytest.raises(ToolError, match="id must not be empty"):
            await client.call_tool("get_backlinks", {"id": ""})
