# memory-mcp

Servidor MCP local para memoria persistente de analises tecnicas do Claude, usando ChromaDB (100% local, sem chamadas de rede).

## Setup

```bash
cd memory-mcp
pip install fastmcp chromadb pytest pytest-asyncio
```

## Configuracao

Por padrao, o banco e salvo em `~/.claude-memory/chroma_db`. Para usar outro caminho, defina a variavel de ambiente `MEMORY_DB_PATH` antes de iniciar o servidor.

## Aviso: Download Inicial do Modelo

Na primeira vez que `write_event` ou `search_event` sao chamadas, o ChromaDB baixa automaticamente o modelo de embedding all-MiniLM-L6-v2 (~80MB em formato ONNX) da rede, se ainda nao estiver em cache local em `~/.cache/chroma/onnx_models/`. Este e um download unico e necessario. Apos esta primeira execucao, o servidor operara completamente offline, sem fazer nenhuma chamada de rede adicional. O tempo de download depende da velocidade da sua conexao, mas subsequentes chamadas utilizam o modelo em cache localmente.

## Rodando os testes

```bash
cd memory-mcp
pytest -v
```

## Registrando no Claude Code

Adicione o servidor ao escopo global (nao por projeto, ja que a memoria e cross-project):

```bash
claude mcp add --scope user memory-mcp -- python /caminho/absoluto/para/memory-mcp/server.py
```

E vincule a skill de auto-populacao ao diretorio global de skills:

```bash
ln -s /caminho/absoluto/para/memory-mcp/skills/memory-analysis ~/.claude/skills/memory-analysis
```

## Ferramentas expostas

### Eventos (log cronologico)

- `write_event(content, workspace, event_type, session_id="", source="", tags=None, refs=None) -> str`
- `search_event(query, workspace=None, session_id=None, event_type=None, date_from=None, date_to=None, n_results=10) -> list[dict]`
- `get_timeline(date_from, date_to, workspace=None, session_id=None, event_type=None) -> list[dict]`
- `list_events_by_session(session_id, workspace=None, event_type=None) -> list[dict]`
- `list_event_types() -> list[dict]`

### Entidades (paginas nomeadas, append-only)

- `write_entity(name, content, workspace, entity_type="", source="", tags=None, refs=None) -> str`
- `get_entity(name, workspace=None) -> list[dict]`
- `search_entity(query, name=None, entity_type=None, workspace=None, n_results=10) -> list[dict]`
- `list_entities(workspace=None) -> list[dict]`

### Cross-collection

- `get_backlinks(id) -> list[dict]`
