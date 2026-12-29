# Arquitetura

## Fluxo de dados

```mermaid
flowchart LR
    API[API OpenF1] --> I[Ingestão] --> T[Transformação] --> V[Validação]
    V -->|válidos| W[(DuckDB)]
    V -->|rejeitados| L[Contagem e log]
```

Cada execução trata uma sessão completa em memória, cerca de 1.200 linhas. O modo anual repete esse fluxo para cada sessão.

## Camadas

| Módulo | Responsabilidade |
|---|---|
| `main.py` | Lê os argumentos, monta as dependências e define o código de saída |
| `config/` | Configurações e logging |
| `pipelines/race.py` | Ordem das etapas e métricas |
| `ingestion/race.py` | Coleta dos seis conjuntos |
| `transformations/` | Uma função pura por conjunto e as conversões de tipo |
| `validation/contracts.py` | Colunas, chaves e escopo aceito |
| `validation/quality.py` | Separação de inválidos e duplicados |
| `connectors/openf1_api.py` | HTTP, retry e intervalo entre requisições |
| `connectors/warehouse.py` | Transação e gravação no DuckDB |
| `connectors/race_reader.py` | Consultas somente leitura para o dashboard |
| `connectors/schema.py` | Definição das tabelas |
| `dashboard/app.py` | Página, filtros e cache |
| `dashboard/views.py` | Preparação dos dados para exibição, em funções puras |
| `dashboard/charts.py` | Gráficos e cores |

```text
main ──► pipelines ──► ingestion, transformations, validation
  ├────► connectors ──► exceptions
  └────► config

dashboard ──► connectors, config, exceptions
```

O pipeline depende de `RaceSource` e `RaceSink` (`Protocol`), e não de `httpx` ou `duckdb`.

## Sistemas externos

- **API OpenF1:** não oficial e sem garantia de estabilidade. Uma coluna que desaparece interrompe a carga.
- **DuckDB:** arquivo local. Aceita um único processo de escrita por vez.

## Principais dependências

| Pacote | Uso |
|---|---|
| `httpx` | Cliente HTTP |
| `tenacity` | Retry com espera exponencial |
| `pandas` | Transformação e validação |
| `duckdb` | Banco analítico |
| `streamlit` | Página do dashboard |
| `altair` | Gráficos |
| `pydantic-settings` | Leitura e validação das configurações |
