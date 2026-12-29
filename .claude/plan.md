# Plano do projeto F1: pipeline de dados OpenF1

## Contexto

O repositório tem apenas o esqueleto do Poetry (`pyproject.toml` sem dependências, `src/f1/__init__.py` vazio). O objetivo é criar um pipeline que lê dados históricos da API OpenF1 (`doc_api.md`), valida, padroniza e grava em um banco local para análise de ritmo e estratégia de corrida. O projeto segue `.claude/skills/python-data-engineering/SKILL.md`.

## Decisões adotadas

| Tema | Decisão | Motivo |
|---|---|---|
| Escopo | Sessões, pilotos, resultados, voltas, stints e pit stops | Cobre ritmo e estratégia com volume que cabe em memória |
| Sessões | Somente `session_type=Race` | Em classificações, `duration` e `gap_to_leader` são arrays |
| Período | 2023 em diante, só histórico | Gratuito e sem autenticação |
| Destino | DuckDB, em `data/f1.duckdb` | SQL analítico e transações, sem servidor para instalar |
| Partição | `session_key` | É a unidade completa que a API entrega |
| Uso | Linha de comando | Consumo por SQL ou notebook |

**Fora da primeira versão:** telemetria (`/car_data`, `/location`), tempo real, treinos e classificações, demais endpoints, dashboard, API própria e guarda dos dados brutos.

## Uso previsto

```bash
poetry run f1 --session-key 9165   # uma corrida
poetry run f1 --year 2024          # todas as corridas encerradas do ano
```

Os argumentos são mutuamente exclusivos. No modo `--year`, sessões canceladas ou ainda não encerradas são ignoradas com registro em log. Se uma sessão falhar, as demais continuam e o processo termina com código 1.

## Arquitetura

```text
main ──► pipelines ──► ingestion, transformations, validation
  ├────► connectors ──► exceptions
  └────► config
```

```text
src/f1/
├── exceptions.py             # PipelineError, IngestionError, DataValidationError, LoadError
├── config/                   # settings.py (prefixo F1_), logging_config.py
├── connectors/               # openf1_api.py (HTTP), warehouse.py (DuckDB)
├── ingestion/race.py         # Protocol da origem e coleta dos seis conjuntos
├── transformations/          # sessions, drivers, results, laps, stints, pit_stops
├── validation/               # contracts.py (colunas, chaves), quality.py (rejeição)
├── pipelines/race.py         # ordem das etapas, métricas, Protocol do destino
└── main.py                   # CLI e montagem das dependências
```

`tests/unit/` espelha `src/f1/`; `tests/integration/` testa o DuckDB em arquivo temporário. Cada subpacote de `src/f1/` tem `__init__.py` com docstring.

## Modelo de dados

| Tabela | Endpoint | Chave |
|---|---|---|
| `sessions` | `/sessions` | `session_key` |
| `drivers` | `/drivers` | `session_key`, `driver_number` |
| `session_results` | `/session_result` | `session_key`, `driver_number` |
| `laps` | `/laps` | `session_key`, `driver_number`, `lap_number` |
| `stints` | `/stints` | `session_key`, `driver_number`, `stint_number` |
| `pit_stops` | `/pit` | `session_key`, `driver_number`, `lap_number` |

- Todas as tabelas recebem `run_id` e `loaded_at` (UTC).
- Tempos são gravados em milissegundos inteiros, com sufixo `_ms`.
- `gap_to_leader` vira duas colunas: `gap_to_leader_ms` (número) e `laps_behind` (extraído de `+N LAP(S)`).
- Não usar `pit_duration` nem `country_code` de `/drivers`, que estão obsoletos. Usar `lane_duration`.
- Minissetores não são gravados: são indisponíveis em corridas.

## Regras de qualidade

| Situação | Tratamento |
|---|---|
| HTTP 404 com `No results found.` | Resultado vazio, não erro. Comportamento observado na API e ausente do `doc_api.md` |
| Sessões, pilotos, resultados ou voltas vazios | Interromper a sessão, sem alterar o destino |
| Stints ou pit stops vazios | Aceitar com `WARNING`; interromper se já houver linhas gravadas para a sessão |
| Coluna obrigatória ausente | Interromper |
| Chave nula, tipo inválido ou tempo negativo | Separar, contar e registrar |
| Nulos em `position`, `lap_duration`, setores e `stop_duration` | Aceitar: são ausências legítimas |
| Chave duplicada idêntica | Manter uma e contar |
| Chave duplicada com valores diferentes | Rejeitar todas as versões: a origem não oferece critério de desempate |
| Rejeição acima de `F1_MAX_REJECTION_RATE` em qualquer conjunto | Interromper a sessão |

**Carga:** as seis tabelas são substituídas para o `session_key` em uma única transação. Uma falha preserva a versão anterior.

**HTTP:** `httpx` com timeout e intervalo mínimo entre requisições, pois os limites da API não estão documentados. Retry com espera exponencial só para timeout, conexão, 429 e 5xx.

## Etapas

### 1. Fundação

- Completar o `pyproject.toml` a partir da referência da skill, com `f1` no lugar de `projeto`: Ruff, Pytest, cobertura, mypy e o script `f1 = "f1.main:main"`. Manter o autor atual.
- Adicionar com `poetry add`: `duckdb`, `httpx`, `pandas`, `pydantic`, `pydantic-settings`, `tenacity`. No grupo `dev`: `mkdocs-material`, `mypy`, `pandas-stubs`, `pytest`, `pytest-cov`, `ruff`.
- Criar `.gitignore` e `.env.example`; versionar o `poetry.lock`.
- Regravar o `README.md` em UTF-8 (hoje está em UTF-16) e remover `tests/__init__.py`, desnecessário com `importlib`.
- **Pronto quando:** `poetry check --lock` e `ruff check` passam.

### 2. Configuração e conector da API

- Criar exceções, logging e `Settings`: `F1_API_BASE_URL`, `F1_DATABASE_PATH`, `F1_REQUEST_TIMEOUT_SECONDS`, `F1_REQUEST_INTERVAL_SECONDS`, `F1_MAX_REJECTION_RATE`, `F1_LOG_LEVEL`.
- Criar o cliente OpenF1 e a ingestão.
- **Pronto quando:** testes com `httpx.MockTransport` cobrem sucesso, 404 vazio, outro 404, 429, 5xx e timeout.

### 3. Transformação e validação

- Criar uma função pura por conjunto, os contratos e a separação de rejeitados.
- **Pronto quando:** testes cobrem vazio, nulo, duplicado, tipo inválido, limites e `+N LAP(S)`.

### 4. Carga no DuckDB

- Criar as tabelas com chaves primárias e `CREATE TABLE IF NOT EXISTS`. Migrações ficam para quando o esquema mudar.
- Implementar `replace_session` com SQL parametrizado.
- **Pronto quando:** testes de integração provam que recarregar não duplica e que uma falha faz rollback.

### 5. Pipeline e CLI

- Orquestrar as etapas; registrar `run_id`, `session_key`, duração e linhas lidas, rejeitadas e carregadas.
- Implementar `--session-key` e `--year`. O instante atual é obtido em `main.py` e passado como argumento.
- **Pronto quando:** a sessão 9165 é carregada duas vezes com as mesmas contagens.

### 6. Documentação e CI

- Criar `mkdocs.yml`, as páginas exigidas pela skill (início, arquitetura, desenvolvimento, configuração, módulo de corridas) e a decisão `0001` sobre DuckDB e partição por sessão.
- Acrescentar ao `doc_api.md` o comportamento do 404.
- Criar `.github/workflows/ci.yml` conforme a skill.
- **Pronto quando:** `mkdocs build --strict` passa e o CI fica verde no PR.

Cada etapa é um PR pequeno, com seus próprios testes.

## Verificação final

```bash
poetry check --lock
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy
poetry run pytest
poetry run pytest tests/integration -m integration --no-cov
poetry run mkdocs build --strict
poetry run f1 --session-key 9165
poetry run f1 --session-key 9165   # repetição: mesmas contagens
```

Conferir no banco que o piloto 63 tem 3 stints e 2 pit stops na sessão 9165, valores observados na API em 2026-12-29. A cobertura mínima é de 50%, com meta maior em transformações e validações.

## Riscos

- **API não oficial:** campos podem mudar. Os contratos de entrada fazem a carga falhar de forma explícita.
- **Limites de requisição desconhecidos:** ajustar `F1_REQUEST_INTERVAL_SECONDS` se surgirem respostas 429.
- **`stop_duration` tardio:** pode aparecer horas após a corrida. Recarregar a sessão atualiza o valor.
- **Um processo de escrita por vez:** limitação do DuckDB. Migrar para PostgreSQL se houver escrita concorrente.
