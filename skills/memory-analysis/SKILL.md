---
name: memory-analysis
description: Use durante qualquer analise tecnica (bugs, performance, incidentes) para registrar achados na memoria persistente (memory-mcp) e retomar contexto de investigacoes anteriores pelo mesmo workspace/session_id.
---

# Memoria Persistente de Eventos e Entidades

Este ambiente tem acesso a um servidor MCP (`memory-mcp`) com memoria persistente entre sessoes e projetos, organizada em dois tipos de registro: **eventos** (log cronologico de achados/decisoes/acoes) e **entidades** (paginas nomeadas que acumulam conhecimento sobre um servico, pessoa, conceito ou padrao ao longo do tempo).

## Quando buscar memoria existente

- No inicio de um trabalho vinculado a um `workspace`/`session_id` ja conhecido, chame `search_event` ou `get_timeline` filtrando por esses campos **antes** de comecar do zero - pode ja existir contexto de sessoes anteriores.
- Quando o usuario pedir um resumo/relatorio do que foi feito em um periodo, chame `get_timeline` com `date_from`/`date_to` (e `workspace`/`session_id` se souber), e escreva o relatorio em Markdown a partir dos resultados retornados. `date_from`/`date_to` devem estar em formato ISO 8601 (ex: `2025-01-15T00:00:00Z`).
- Antes de escrever sobre um servico, conceito ou padrao que ja pode ter sido documentado antes, chame `get_entity` (se souber o nome exato) ou `search_entity`/`list_entities` (se nao souber) para ver o que ja existe.

## Quando escrever um evento

Chame `write_event` sempre que um achado, evidencia, decisao ou pergunta relevante surgir durante o trabalho. Os tipos validos de `event_type` podem mudar ao longo do tempo — **nao assuma uma lista fixa**. Se estiver em duvida sobre qual `event_type` usar, chame a ferramenta `list_event_types` (sem parametros): ela retorna a lista atual de tipos validos, cada um com uma descricao de quando usa-lo.

Exemplos de tipos comuns no momento (apenas ilustrativo — consulte `list_event_types` para a lista autoritativa): uma conclusao fechada do trabalho, uma evidencia coletada de uma fonte externa, um achado intermediario ainda nao conclusivo, uma pergunta importante levantada no processo, ou uma hipotese ainda nao confirmada discutida com o usuario.

Sempre informe:
- `workspace`: nome do servico/repositorio/area de trabalho.
- `session_id`: identificador da sessao ou tarefa continua (ex: uma chave Jira, um numero de ticket), quando houver. Omita (`""`) se nao houver.
- `source`: para `evidence`, identifique a origem (ex: `new_relic`, `aws_cloudwatch`, `log_file:/caminho/arquivo.log`).
- `tags`: opcionalmente, uma lista de palavras-chave livres (ex: `["errors", "spike"]`) para melhorar filtragem e busca posterior.

## Quando escrever/atualizar uma entidade

Use `write_entity` para registrar conhecimento duravel e reutilizavel sobre algo com identidade propria - um servico, uma pessoa, um conceito, um padrao de codigo - que faca sentido consultar alem do trabalho atual. Cada chamada de `write_entity` adiciona uma nova nota aquela entidade (identificada por `name`); nunca sobrescreve notas anteriores. Para ler o conhecimento acumulado sobre uma entidade, chame `get_entity(name)` e sintetize as notas retornadas (em ordem cronologica) numa visao atual.

`entity_type` e livre (ex: `service`, `person`, `pattern`, `library`) - use o que fizer sentido, sem se preocupar em bater com uma lista fixa.

## Backlinks

Para descobrir o que referencia um evento ou entidade especifico (equivalente ao painel de backlinks de uma ferramenta de notas), chame `get_backlinks(id)` com o `id` do evento/entidade. Isso retorna todos os eventos e entidades cujo `refs` aponta para aquele `id`.

## Regras importantes

- **Nunca** tente "editar" ou "apagar" um evento ou uma nota de entidade. Nao existem essas ferramentas. Para corrigir um evento, escreva um novo evento com `event_type="correction"` e `refs=[id_do_evento_anterior]`. Para atualizar o entendimento sobre uma entidade, escreva uma nova nota com `write_entity` usando o mesmo `name`.
- Prefira varios registros pequenos e especificos a um unico registro grande cobrindo tudo - isso melhora a busca semantica depois e a granularidade do relatorio final.
- Para evidencias, embuta o conteudo tecnico completo relevante (o trecho de log, o resultado da query) no campo `content` - nao apenas um resumo.
