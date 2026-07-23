import os

from fastmcp import FastMCP

from .memory_store import MemoryStore
from .models import list_event_types as _list_event_types

DEFAULT_DB_PATH = os.path.expanduser("~/.claude-memory/chroma_db")
DB_PATH = os.environ.get("MEMORY_DB_PATH", DEFAULT_DB_PATH)

mcp = FastMCP("memory-mcp")
store = MemoryStore(DB_PATH)


@mcp.tool()
def write_event(
    content: str,
    workspace: str,
    event_type: str,
    session_id: str = "",
    source: str = "",
    tags: list[str] | None = None,
    refs: list[str] | None = None,
) -> str:
    """Grava um evento no log persistente. Use list_event_types para ver os tipos validos e quando usar cada um."""
    return store.write_event(
        content=content,
        workspace=workspace,
        event_type=event_type,
        session_id=session_id,
        source=source,
        tags=tags,
        refs=refs,
    )


@mcp.tool()
def search_event(
    query: str,
    workspace: str | None = None,
    session_id: str | None = None,
    event_type: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    n_results: int = 10,
) -> list[dict]:
    """Busca eventos por similaridade semantica com filtros opcionais de metadados.

    Cada resultado inclui um campo "distance": quanto MENOR o valor, mais similar o evento
    (e uma distancia, nao um score de similaridade).
    """
    return store.search_event(
        query=query,
        workspace=workspace,
        session_id=session_id,
        event_type=event_type,
        date_from=date_from,
        date_to=date_to,
        n_results=n_results,
    )


@mcp.tool()
def get_timeline(
    date_from: str,
    date_to: str,
    workspace: str | None = None,
    session_id: str | None = None,
    event_type: str | None = None,
) -> list[dict]:
    """Lista eventos em ordem cronologica dentro de um periodo, sem ranking semantico."""
    return store.get_timeline(
        date_from=date_from,
        date_to=date_to,
        workspace=workspace,
        session_id=session_id,
        event_type=event_type,
    )


@mcp.tool()
def list_events_by_session(
    session_id: str,
    workspace: str | None = None,
    event_type: str | None = None,
) -> list[dict]:
    """Lista todos os eventos de um session_id especifico, em ordem cronologica, sem exigir range de datas."""
    return store.list_events_by_session(session_id=session_id, workspace=workspace, event_type=event_type)


@mcp.tool()
def list_event_types() -> list[dict]:
    """Lista os tipos de evento validos e uma descricao de quando usar cada um."""
    return _list_event_types()


@mcp.tool()
def write_entity(
    name: str,
    content: str,
    workspace: str,
    entity_type: str = "",
    source: str = "",
    tags: list[str] | None = None,
    refs: list[str] | None = None,
) -> str:
    """Adiciona uma nova nota sobre uma entidade nomeada (append-only; nao sobrescreve notas anteriores)."""
    return store.write_entity(
        name=name,
        content=content,
        workspace=workspace,
        entity_type=entity_type,
        source=source,
        tags=tags,
        refs=refs,
    )


@mcp.tool()
def get_entity(
    name: str,
    workspace: str | None = None,
) -> list[dict]:
    """Retorna todas as notas de uma entidade, em ordem cronologica."""
    return store.get_entity(name=name, workspace=workspace)


@mcp.tool()
def search_entity(
    query: str,
    name: str | None = None,
    entity_type: str | None = None,
    workspace: str | None = None,
    n_results: int = 10,
) -> list[dict]:
    """Busca notas de entidades por similaridade semantica com filtros opcionais de metadados."""
    return store.search_entity(
        query=query,
        name=name,
        entity_type=entity_type,
        workspace=workspace,
        n_results=n_results,
    )


@mcp.tool()
def list_entities(
    workspace: str | None = None,
) -> list[dict]:
    """Lista os nomes distintos de entidades conhecidas (e seu entity_type, quando informado)."""
    return store.list_entities(workspace=workspace)


@mcp.tool()
def get_backlinks(id: str) -> list[dict]:
    """Retorna eventos e entidades cujo refs contem o id informado, indicando de qual colecao vieram."""
    return store.get_backlinks(id=id)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
