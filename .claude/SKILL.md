---
name: python-data-engineering
description: Padrões obrigatórios do time para projetos Python de Engenharia de Dados com Poetry, layout src/, Ruff, Pytest (cobertura mínima de 50%) e MkDocs Material. Use sempre que for criar, alterar, revisar, testar ou documentar código Python, pipelines ETL/ELT, conectores, validações de dados, dependências, pyproject.toml ou CI neste projeto, mesmo que o pedido não cite esses padrões.
---

# Padrões de Desenvolvimento Python para Engenharia de Dados

Guia de referência para desenvolvedores e agentes de IA. Agentes devem ler primeiro a [seção 9](#9-regras-para-agentes-de-ia).

## Como ler este documento

| Marcador | Significado |
|---|---|
| **OBRIGATÓRIO** | Deve ser cumprido. Uma exceção exige justificativa técnica registrada no PR. |
| **PROIBIDO** | Não deve ser feito. |
| **RECOMENDADO** | É o padrão esperado. Pode ser dispensado quando não trouxer benefício ao caso. |

Convenções dos exemplos:

- `projeto` é um nome fictício. Substitua-o pelo nome real do pacote em caminhos, imports, `pyproject.toml` e comandos.
- Todos os exemplos fazem parte do mesmo pipeline de pedidos (`orders`). A primeira linha de cada arquivo indica seu caminho.
- Os exemplos exigem Python 3.12+ e Poetry 2.2+.

**Idioma (OBRIGATÓRIO):** identificadores em inglês; docstrings, comentários, logs e documentação em português.

## Sumário

1. [Projeto e ambiente virtual: Poetry](#1-projeto-e-ambiente-virtual-poetry)
2. [Arquitetura e organização](#2-arquitetura-e-organizacao)
3. [Qualidade de código: Ruff](#3-qualidade-de-codigo-ruff)
4. [Testes: Pytest](#4-testes-pytest)
5. [Documentação: MkDocs Material](#5-documentacao-mkdocs-material)
6. [Boas práticas de Python](#6-boas-praticas-de-python)
7. [Boas práticas de Engenharia de Dados](#7-boas-praticas-de-engenharia-de-dados)
8. [Fluxo de desenvolvimento e CI](#8-fluxo-de-desenvolvimento-e-ci)
9. [Regras para agentes de IA](#9-regras-para-agentes-de-ia)
10. [Checklists](#10-checklists)

---

## 1. Projeto e ambiente virtual: Poetry

### Regras

**OBRIGATÓRIO**

- Gerenciar dependências, pacote e ambiente virtual exclusivamente com o Poetry.
- Declarar toda dependência no `pyproject.toml`: as de produção em `[project].dependencies` e as de desenvolvimento em `[dependency-groups].dev`.
- Versionar o `poetry.lock` e incluí-lo no mesmo commit que altera o `pyproject.toml`.
- Executar Python e ferramentas com `poetry run`.

**PROIBIDO**

- Usar `pip install`, `pip uninstall` ou `poetry run pip ...`. O pip altera o ambiente sem atualizar o `poetry.lock`, e o ambiente deixa de ser reproduzível.
- Manter um `requirements.txt` como fonte de dependências.
- Instalar pacotes globalmente para resolver um import do projeto.
- Editar o `poetry.lock` manualmente.

O próprio Poetry é instalado fora do projeto, com `pipx install poetry` ou o [instalador oficial](https://python-poetry.org/docs/#installation).

### Comandos padronizados

| Objetivo | Comando |
|---|---|
| Criar um projeto com layout `src/` | `poetry new projeto` |
| Manter o ambiente em `.venv/` na raiz | `poetry config virtualenvs.in-project true --local` |
| Instalar tudo | `poetry install` |
| Igualar o ambiente ao lock, removendo pacotes extras | `poetry sync` |
| Instalar só as dependências de produção | `poetry sync --only main` |
| Adicionar dependência de produção | `poetry add pandas` |
| Adicionar dependência de desenvolvimento | `poetry add --group dev pytest` |
| Remover dependência | `poetry remove pandas` |
| Remover dependência de desenvolvimento | `poetry remove --group dev pytest` |
| Ver pacotes desatualizados | `poetry show --outdated` |
| Atualizar um pacote dentro da faixa declarada | `poetry update pandas` |
| Refazer o lock após editar o `pyproject.toml` | `poetry lock` |
| Validar o `pyproject.toml` e o lock | `poetry check --lock` |
| Executar o projeto | `poetry run projeto --reference-date 2026-01-31` |
| Executar um módulo | `poetry run python -m projeto.main --reference-date 2026-01-31` |

**RECOMENDADO:** atualizar dependências em um PR próprio, um pacote ou grupo relacionado por vez, para isolar regressões.

<a id="pyproject-de-referencia"></a>

### `pyproject.toml` de referência

Este arquivo centraliza a configuração de todas as ferramentas. As seções 3 e 4 explicam os blocos do Ruff e do Pytest.

```toml
# pyproject.toml
[project]
name = "projeto"
version = "0.1.0"
description = "Pipelines de dados de pedidos"
authors = [{ name = "Time de Engenharia de Dados" }]
readme = "README.md"
requires-python = ">=3.12,<4.0"
dependencies = [
    "httpx (>=0.28,<1.0)",
    "pandas (>=3.0,<4.0)",
    "pydantic (>=2.12,<3.0)",
    "pydantic-settings (>=2.12,<3.0)",
    "sqlalchemy (>=2.0,<3.0)",
    "tenacity (>=9.0,<10.0)",
]

[project.scripts]
projeto = "projeto.main:main"

[dependency-groups]
dev = [
    "mkdocs-material (>=9.7,<10.0)",
    "mypy (>=2.0,<3.0)",
    "pandas-stubs (>=3.0,<4.0)",
    "pytest (>=9.0,<10.0)",
    "pytest-cov (>=7.0,<8.0)",
    "ruff (>=0.15,<1.0)",
]

[tool.poetry]
packages = [{ include = "projeto", from = "src" }]

[build-system]
requires = ["poetry-core>=2.2,<3.0"]
build-backend = "poetry.core.masonry.api"

[tool.ruff]
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = [
    "E", "W",   # pycodestyle: PEP 8
    "F",        # Pyflakes: imports e variáveis não utilizados, nomes indefinidos
    "I",        # isort: ordenação de imports
    "N",        # pep8-naming: convenções de nomes
    "D",        # pydocstyle: docstrings (PEP 257)
    "ANN",      # flake8-annotations: type hints obrigatórios
    "UP",       # pyupgrade: sintaxe moderna
    "B",        # bugbear: bugs prováveis
    "BLE",      # captura genérica de exceções
    "TRY",      # tryceratops: tratamento de exceções
    "S",        # bandit: segurança
    "C4",       # comprehensions
    "SIM",      # simplificações
    "RET",      # fluxo de return
    "ARG",      # argumentos não utilizados
    "PTH",      # pathlib em vez de os.path
    "DTZ",      # datetime sem timezone
    "LOG", "G", # uso correto de logging
    "T20",      # proíbe print
    "ERA",      # código comentado
    "PT",       # estilo do Pytest
    "TID",      # imports relativos
    "C90",      # complexidade ciclomática
    "PLR",      # limites de complexidade e valores mágicos
    "PGH",      # noqa e type: ignore sem código específico
    "RUF",      # regras próprias, inclusive noqa desnecessário
]
ignore = [
    "TRY003",   # mensagens descritivas diretamente no raise são aceitas
]

[tool.ruff.lint.per-file-ignores]
"tests/**" = [
    "ANN",      # anotações em testes são opcionais
    "D",        # o nome do teste já descreve o comportamento
    "PLR2004",  # valores literais são esperados em asserts
    "S101",     # assert é a base do Pytest
    "S105", "S106", # credenciais fictícias
]

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.format]
docstring-code-format = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = [
    "--import-mode=importlib",
    "--strict-markers",
    "--strict-config",
    "--cov=projeto",
    "--cov-report=term-missing",
    "-m", "not integration",
]
markers = [
    "integration: testes que usam banco, rede, disco ou outro recurso real",
]

[tool.coverage.run]
branch = true

[tool.coverage.report]
fail_under = 50
show_missing = true

[tool.mypy]
packages = ["projeto"]
mypy_path = "src"
strict = true
plugins = ["pydantic.mypy"]
```

---

<a id="2-arquitetura-e-organizacao"></a>

## 2. Arquitetura e organização

### Estrutura de referência

```text
projeto/
├── pyproject.toml
├── poetry.lock
├── README.md
├── .gitignore
├── .env.example              # nomes das variáveis, sem valores reais
├── mkdocs.yml
├── .github/workflows/ci.yml
├── src/
│   └── projeto/
│       ├── __init__.py
│       ├── exceptions.py     # exceções de domínio
│       ├── config/           # settings e configuração de logging
│       ├── connectors/       # clientes de API, banco, storage e filas
│       ├── ingestion/        # obtenção dos dados brutos
│       ├── transformations/  # regras de negócio puras
│       ├── validation/       # contratos e qualidade dos dados
│       ├── pipelines/        # orquestração das etapas
│       ├── utils/            # funções genéricas usadas por 2+ módulos
│       └── main.py           # ponto de entrada (CLI)
├── tests/
│   ├── conftest.py
│   ├── unit/                 # espelha src/projeto/
│   └── integration/
└── docs/
    ├── index.md
    ├── architecture.md
    ├── development.md
    ├── configuration.md
    ├── decisions/
    └── modules/
```

O layout `src/` obriga os testes a usar o pacote instalado, e não uma pasta que por acaso está no diretório atual. Isso revela erros de empacotamento cedo.

**OBRIGATÓRIO:** cada subpacote de `src/projeto/` tem um `__init__.py` com uma docstring de uma linha. Crie diretórios apenas quando houver código para eles.

### Responsabilidades por módulo

| Módulo | Faz | Não faz |
|---|---|---|
| `config/` | Lê e valida configurações; configura logging | Regras de negócio, I/O de dados |
| `connectors/` | Conexão, autenticação, retry, paginação, leitura e **persistência** | Regras de negócio |
| `ingestion/` | Obtém dados de um conector e os entrega em formato tabular | Limpeza ou regras de negócio |
| `transformations/` | Recebe DataFrame, devolve DataFrame | Acesso a rede, banco, disco ou variáveis de ambiente |
| `validation/` | Verifica contratos e separa registros inválidos | Corrigir dados silenciosamente |
| `pipelines/` | Define a ordem das etapas, registra métricas | Detalhes de SQL, HTTP ou cálculo |
| `main.py` | Lê argumentos, monta as dependências e chama o pipeline | Lógica de processamento |

### Direção das dependências

```text
main ──► pipelines ──► ingestion, transformations, validation
  ├────► connectors ──► exceptions
  └────► config
```

**OBRIGATÓRIO**

- Respeitar essa direção. `transformations/` e `validation/` nunca importam `connectors/`, `pipelines/` ou `config/`.
- Resolver dependência circular movendo o código compartilhado para um módulo de nível inferior. É **PROIBIDO** contorná-la com import dentro de função.
- Criar clientes e conexões em `main.py` e passá-los como argumento (injeção de dependência).
- Dividir a função que executa mais de uma etapa e o arquivo que acumula mais de um assunto.

**RECOMENDADO**

- Funções com até cerca de 40 linhas e arquivos com até cerca de 300. São sinais para revisar o desenho, não limites rígidos.
- Um arquivo por domínio dentro de cada camada: `transformations/orders.py`, `transformations/customers.py`.
- Funções para transformações sem estado. Classes para recursos com ciclo de vida, como conexões.
- `Protocol` na fronteira com sistemas externos, onde há de fato duas implementações: a real e a de teste.
- Extrair duplicação quando os trechos mudam pelo mesmo motivo. Dois trechos parecidos com motivos diferentes para mudar podem continuar separados.

**PROIBIDO**

- Classe base, factory ou sistema de plugins para uma única implementação.
- Nomes vagos como `helpers.py`, `common.py`, `process_data()`, `df2` ou `data_final`.
- Usar `utils/` como depósito. Se a função conhece o domínio, ela pertence ao módulo do domínio.

### SOLID aplicado a pipelines

| Princípio | Na prática |
|---|---|
| Responsabilidade única | `normalize_orders` não grava no banco |
| Aberto/fechado | Uma nova fonte é um novo conector, sem alterar as transformações |
| Substituição de Liskov | Um conector falso nos testes respeita o mesmo contrato do real |
| Segregação de interfaces | `OrdersSource` só expõe leitura; `OrdersSink`, só escrita |
| Inversão de dependência | O pipeline depende de `OrdersSource`, não de `httpx` |

### Exemplo completo

**Exceções de domínio**

```python
# src/projeto/exceptions.py
"""Exceções de domínio do projeto."""


class PipelineError(Exception):
    """Erro base dos pipelines."""


class IngestionError(PipelineError):
    """Falha ao obter dados da origem."""


class DataValidationError(PipelineError):
    """Dados fora do contrato esperado."""
```

**Ingestão:** define o contrato da origem e não conhece HTTP.

```python
# src/projeto/ingestion/orders.py
"""Ingestão de pedidos."""

from collections.abc import Iterator
from datetime import date
from typing import Any, Protocol

import pandas as pd


class OrdersSource(Protocol):
    """Origem capaz de fornecer pedidos paginados."""

    def iter_pages(self, reference_date: date) -> Iterator[list[dict[str, Any]]]:
        """Itera sobre as páginas de pedidos de uma data."""
        ...


def ingest_orders(source: OrdersSource, reference_date: date) -> pd.DataFrame:
    """Obtém os pedidos brutos de uma data, sem aplicar regras de negócio."""
    records = [record for page in source.iter_pages(reference_date) for record in page]
    return pd.DataFrame.from_records(records)
```

**Transformação:** funções puras, que não alteram o DataFrame recebido.

```python
# src/projeto/transformations/orders.py
"""Regras de transformação de pedidos."""

import pandas as pd

CENTS_PER_UNIT = 100


def normalize_orders(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza tipos e textos dos pedidos.

    Valores que não podem ser convertidos viram nulos, para que a etapa de
    validação os rejeite de forma explícita.

    Args:
        raw: Pedidos brutos, já com as colunas obrigatórias verificadas.

    Returns:
        Novo DataFrame com valores em centavos e datas em UTC.
    """
    amount = pd.to_numeric(raw["amount"], errors="coerce")
    return pd.DataFrame(
        {
            "order_id": _clean_text(raw["order_id"]),
            "customer_id": _clean_text(raw["customer_id"]),
            "amount_cents": (amount * CENTS_PER_UNIT).round().astype("Int64"),
            "updated_at": pd.to_datetime(
                raw["updated_at"], errors="coerce", utc=True, format="ISO8601"
            ),
        }
    )


def deduplicate_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Mantém somente a versão mais recente de cada pedido."""
    return (
        orders.sort_values("updated_at", kind="stable")
        .drop_duplicates(subset="order_id", keep="last")
        .reset_index(drop=True)
    )


def _clean_text(values: pd.Series) -> pd.Series:
    text = values.astype("string").str.strip()
    return text.mask(text == "")
```

**Validação:** o contrato de entrada interrompe o pipeline; registros inválidos são separados.

```python
# src/projeto/validation/orders.py
"""Validação de pedidos."""

from dataclasses import dataclass

import pandas as pd

from projeto.exceptions import DataValidationError

REQUIRED_COLUMNS = frozenset({"order_id", "customer_id", "amount", "updated_at"})


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Pedidos separados entre válidos e rejeitados."""

    valid: pd.DataFrame
    rejected: pd.DataFrame

    @property
    def rejection_rate(self) -> float:
        """Proporção de registros rejeitados, entre 0 e 1."""
        total = len(self.valid) + len(self.rejected)
        return len(self.rejected) / total if total else 0.0


def validate_raw_orders(raw: pd.DataFrame) -> None:
    """Verifica o contrato dos dados brutos.

    Raises:
        DataValidationError: Se não houver registros ou faltarem colunas.
    """
    if raw.empty:
        raise DataValidationError("A origem não retornou pedidos")
    missing = REQUIRED_COLUMNS - set(raw.columns)
    if missing:
        raise DataValidationError(f"Colunas ausentes: {sorted(missing)}")


def split_invalid_orders(orders: pd.DataFrame) -> ValidationResult:
    """Separa pedidos com campos nulos ou valor negativo."""
    has_nulls = orders.isna().any(axis="columns")
    is_negative = orders["amount_cents"].lt(0).fillna(value=False).astype(bool)
    is_invalid = has_nulls | is_negative
    return ValidationResult(valid=orders[~is_invalid], rejected=orders[is_invalid])
```

**Orquestração:** mostra a ordem das etapas e nada além disso.

```python
# src/projeto/pipelines/orders.py
"""Pipeline de pedidos."""

import logging
import time
from dataclasses import dataclass
from datetime import date
from typing import Protocol
from uuid import uuid4

import pandas as pd

from projeto.exceptions import DataValidationError
from projeto.ingestion.orders import OrdersSource, ingest_orders
from projeto.transformations.orders import deduplicate_orders, normalize_orders
from projeto.validation.orders import split_invalid_orders, validate_raw_orders

logger = logging.getLogger(__name__)


class OrdersSink(Protocol):
    """Destino capaz de persistir pedidos."""

    def replace_partition(self, orders: pd.DataFrame, reference_date: date) -> None:
        """Substitui todos os pedidos de uma data."""
        ...


@dataclass(frozen=True, slots=True)
class PipelineResult:
    """Métricas de uma execução."""

    run_id: str
    rows_read: int
    rows_rejected: int
    rows_loaded: int


def run_orders_pipeline(
    source: OrdersSource,
    sink: OrdersSink,
    reference_date: date,
    max_rejection_rate: float,
) -> PipelineResult:
    """Executa ingestão, validação, transformação e carga de uma data.

    Raises:
        DataValidationError: Se os dados violarem o contrato ou a taxa de
            rejeição ultrapassar o limite.
    """
    run_id = uuid4().hex
    started_at = time.perf_counter()
    logger.info("Pipeline iniciado run_id=%s reference_date=%s", run_id, reference_date)

    raw = ingest_orders(source, reference_date)
    validate_raw_orders(raw)

    checked = split_invalid_orders(normalize_orders(raw))
    if checked.rejection_rate > max_rejection_rate:
        raise DataValidationError(
            f"Taxa de rejeição {checked.rejection_rate:.1%} acima do limite "
            f"{max_rejection_rate:.1%} (run_id={run_id})"
        )

    orders = deduplicate_orders(checked.valid)
    sink.replace_partition(orders, reference_date)

    result = PipelineResult(
        run_id=run_id,
        rows_read=len(raw),
        rows_rejected=len(checked.rejected),
        rows_loaded=len(orders),
    )
    logger.info(
        "Pipeline concluído run_id=%s rows_read=%d rows_rejected=%d rows_loaded=%d duration_s=%.2f",
        run_id,
        result.rows_read,
        result.rows_rejected,
        result.rows_loaded,
        time.perf_counter() - started_at,
    )
    return result
```

**Ponto de entrada:** único lugar que conhece as implementações concretas.

```python
# src/projeto/main.py
"""Ponto de entrada da linha de comando."""

import argparse
import logging
from collections.abc import Sequence
from datetime import date

from projeto.config.logging_config import configure_logging
from projeto.config.settings import get_settings
from projeto.connectors.orders_api import OrdersApiClient
from projeto.connectors.warehouse import OrdersWarehouse
from projeto.pipelines.orders import run_orders_pipeline

logger = logging.getLogger(__name__)


def main(argv: Sequence[str] | None = None) -> int:
    """Executa o pipeline e devolve o código de saída do processo."""
    parser = argparse.ArgumentParser(description="Pipeline de pedidos")
    parser.add_argument("--reference-date", type=date.fromisoformat, required=True)
    args = parser.parse_args(argv)

    settings = get_settings()
    configure_logging(settings.log_level)

    try:
        with (
            OrdersApiClient(
                base_url=settings.api_base_url,
                token=settings.api_token.get_secret_value(),
                timeout_seconds=settings.request_timeout_seconds,
            ) as source,
            OrdersWarehouse(
                database_url=settings.database_url.get_secret_value(),
                batch_size=settings.batch_size,
            ) as sink,
        ):
            run_orders_pipeline(source, sink, args.reference_date, settings.max_rejection_rate)
    except Exception:
        logger.exception("Pipeline falhou reference_date=%s", args.reference_date)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Os módulos `config/` estão na [seção 6](#configuracao-e-segredos) e os `connectors/`, na [seção 7](#conexoes-e-retry).

---

<a id="3-qualidade-de-codigo-ruff"></a>

## 3. Qualidade de código: Ruff

O Ruff é a única ferramenta de lint, formatação e organização de imports. Não adicione Black, isort, Flake8 ou Pylint: eles se sobrepõem ao Ruff e podem gerar resultados conflitantes.

### Comandos obrigatórios

```bash
poetry run ruff check .            # verifica
poetry run ruff check . --fix      # corrige o que for seguro e ordena imports
poetry run ruff format .           # formata
poetry run ruff format --check .   # verifica a formatação sem alterar (CI)
```

Durante o desenvolvimento, execute `check --fix` e depois `format`, porque uma correção pode exigir nova formatação. Ordenar imports é tarefa do `check` (regras `I`), não do `format`.

### Regras

**OBRIGATÓRIO**

- Manter a configuração somente no `pyproject.toml` ([seção 1](#pyproject-de-referencia)). Não crie `ruff.toml`.
- Corrigir a causa do alerta antes de pensar em suprimi-lo.
- Em uma supressão inevitável, informar o código da regra e o motivo na mesma linha:

```python
subprocess.run(command, check=True)  # noqa: S603 - comando fixo, sem entrada do usuário
```

- Revisar o diff ao usar `--unsafe-fixes`, pois essas correções podem mudar o comportamento.

**PROIBIDO**

- `# noqa` sem código, ou `# ruff: noqa` para ignorar um arquivo inteiro.
- Remover regras do `select` ou ampliar o `ignore` para fazer uma verificação passar.

### Principais regras habilitadas

| Regra | Problema que evita em pipelines |
|---|---|
| `F` | Imports e variáveis sem uso, que costumam indicar uma etapa esquecida |
| `B` | Bugs como argumento padrão mutável (`def f(items=[])`) |
| `BLE`, `TRY` | Falhas engolidas, que fazem uma carga incompleta parecer bem-sucedida |
| `DTZ` | Datas sem timezone, que deslocam registros entre partições |
| `S` | SQL montado com texto, credenciais no código, requisição sem timeout |
| `G`, `LOG`, `T20` | `print` e f-strings em logs |
| `PLR2004` | Valores mágicos em comparações |
| `C90`, `PLR` | Funções com ramificações ou parâmetros demais |
| `PGH`, `RUF100` | Supressões genéricas ou que já não são necessárias |

### Imports

**OBRIGATÓRIO:** imports absolutos, em três blocos: biblioteca padrão, terceiros e projeto.

```python
import logging
from datetime import date

import pandas as pd

from projeto.exceptions import IngestionError
```

**PROIBIDO:** `from modulo import *`, imports relativos (`from ..config import x`) e alteração de `sys.path`.

---

<a id="4-testes-pytest"></a>

## 4. Testes: Pytest

### Requisito de cobertura

**OBRIGATÓRIO:** os testes unitários cobrem no mínimo **50%** de `src/projeto/`. O limite é um piso. Regras de transformação e validação devem ter cobertura bem maior.

A configuração da [seção 1](#pyproject-de-referencia) aplica essa regra automaticamente:

- `--cov=projeto` mede o pacote em toda execução, incluindo arquivos que nenhum teste importou.
- `fail_under = 50` faz o Pytest terminar com erro abaixo do limite.
- `-m "not integration"` impede que testes de integração contem para a cobertura unitária.

### Comandos

```bash
poetry run pytest                                              # unitários + cobertura mínima
poetry run pytest --cov=projeto --cov-report=term-missing      # mostra linhas não cobertas
poetry run pytest --cov=projeto --cov-report=html              # relatório em htmlcov/
poetry run pytest --cov=projeto --cov-fail-under=50            # limite explícito
poetry run pytest tests/integration -m integration --no-cov    # somente integração
poetry run pytest tests/unit/transformations --no-cov          # parte dos testes
```

`--no-cov` serve apenas para execuções parciais, nas quais a cobertura total ficaria artificialmente baixa. A verificação final é sempre `poetry run pytest`.

### Unitário ou integração

| | Unitário | Integração |
|---|---|---|
| Local | `tests/unit/` | `tests/integration/` |
| Recursos externos | Nenhum: sem rede, banco ou credenciais | Banco, API de teste, storage |
| Marcador | Nenhum | `pytestmark = pytest.mark.integration` |
| Conta para os 50% | Sim | Não |

### Estrutura

```text
tests/
├── conftest.py                       # fixtures compartilhadas
├── unit/
│   ├── connectors/test_orders_api.py
│   ├── pipelines/test_orders.py
│   ├── transformations/test_orders.py
│   └── validation/test_orders.py
└── integration/
    └── connectors/test_warehouse.py
```

`src/projeto/transformations/orders.py` é testado em `tests/unit/transformations/test_orders.py`. O modo `importlib` permite nomes de arquivo repetidos sem `__init__.py` nos testes.

### Regras

**OBRIGATÓRIO**

- Todo módulo com lógica de negócio tem testes correspondentes.
- Cobrir sucesso, falha e casos extremos: vazio, nulo, duplicado, tipo inválido e valores no limite.
- Toda correção de bug inclui um teste que falha sem a correção.
- Testes determinísticos: datas fixas, sementes fixas e nenhuma dependência da ordem de execução.
- Nomear pelo comportamento: `test_deduplicate_keeps_latest_version`.

**PROIBIDO**

- Teste sem verificação relevante, criado apenas para elevar a cobertura.
- `# pragma: no cover` ou `omit` em código relevante sem justificativa.
- Remover, pular (`skip`, `xfail`) ou afrouxar um teste para contornar uma falha.
- `time.sleep` ou chamadas a serviços reais em testes unitários.
- Mock da própria função testada. Use mocks apenas nas fronteiras.

### Fixtures

```python
# tests/conftest.py
"""Fixtures compartilhadas."""

from datetime import date

import pandas as pd
import pytest


@pytest.fixture
def reference_date() -> date:
    return date(2026, 1, 31)


@pytest.fixture
def raw_orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["A1", " A2 "],
            "customer_id": ["C1", "C2"],
            "amount": ["10.50", "20"],
            "updated_at": ["2026-01-31T10:00:00Z", "2026-01-31T11:00:00Z"],
        }
    )
```

### Transformação e parametrização

```python
# tests/unit/transformations/test_orders.py
import pandas as pd
import pytest

from projeto.transformations.orders import deduplicate_orders, normalize_orders


def test_normalize_converts_types_and_trims_text(raw_orders):
    result = normalize_orders(raw_orders)

    assert result["order_id"].tolist() == ["A1", "A2"]
    assert result["amount_cents"].tolist() == [1050, 2000]
    assert str(result["updated_at"].dt.tz) == "UTC"


def test_normalize_does_not_change_input(raw_orders):
    original = raw_orders.copy(deep=True)

    normalize_orders(raw_orders)

    pd.testing.assert_frame_equal(raw_orders, original)


@pytest.mark.parametrize(
    ("column", "value", "target"),
    [
        pytest.param("amount", "abc", "amount_cents", id="valor-nao-numerico"),
        pytest.param("amount", None, "amount_cents", id="valor-nulo"),
        pytest.param("order_id", "   ", "order_id", id="texto-em-branco"),
        pytest.param("updated_at", "31/01/2026", "updated_at", id="data-invalida"),
    ],
)
def test_normalize_turns_invalid_values_into_null(raw_orders, column, value, target):
    raw_orders.loc[0, column] = value

    result = normalize_orders(raw_orders)

    assert result[target].isna().tolist() == [True, False]


def test_deduplicate_keeps_latest_version():
    orders = pd.DataFrame(
        {
            "order_id": ["A1", "A1", "A2"],
            "amount_cents": [200, 100, 300],
            "updated_at": pd.to_datetime(["2026-01-02", "2026-01-01", "2026-01-03"], utc=True),
        }
    )

    result = deduplicate_orders(orders)

    assert result["order_id"].tolist() == ["A1", "A2"]
    assert result["amount_cents"].tolist() == [200, 300]
```

### Validação e exceções

```python
# tests/unit/validation/test_orders.py
import pandas as pd
import pytest

from projeto.exceptions import DataValidationError
from projeto.transformations.orders import normalize_orders
from projeto.validation.orders import split_invalid_orders, validate_raw_orders


def test_validate_accepts_valid_contract(raw_orders):
    validate_raw_orders(raw_orders)


def test_validate_reports_missing_column(raw_orders):
    with pytest.raises(DataValidationError, match="customer_id"):
        validate_raw_orders(raw_orders.drop(columns="customer_id"))


def test_validate_rejects_empty_input():
    with pytest.raises(DataValidationError, match="não retornou pedidos"):
        validate_raw_orders(pd.DataFrame())


@pytest.mark.parametrize("amount", ["-1", None])
def test_split_separates_invalid_amount(raw_orders, amount):
    raw_orders.loc[0, "amount"] = amount

    result = split_invalid_orders(normalize_orders(raw_orders))

    assert result.valid["order_id"].tolist() == ["A2"]
    assert result.rejected["order_id"].tolist() == ["A1"]
    assert result.rejection_rate == pytest.approx(0.5)


def test_split_accepts_zero_amount(raw_orders):
    raw_orders.loc[0, "amount"] = "0"

    result = split_invalid_orders(normalize_orders(raw_orders))

    assert result.rejected.empty
```

### Mocks

`create_autospec` rejeita métodos e assinaturas que não existem no objeto real, ao contrário de um `Mock` simples.

```python
# tests/unit/pipelines/test_orders.py
from unittest.mock import create_autospec

import pytest

from projeto.exceptions import DataValidationError
from projeto.ingestion.orders import OrdersSource
from projeto.pipelines.orders import OrdersSink, run_orders_pipeline


@pytest.fixture
def source(raw_orders):
    mock = create_autospec(OrdersSource, instance=True)
    mock.iter_pages.return_value = iter([raw_orders.to_dict("records")])
    return mock


@pytest.fixture
def sink():
    return create_autospec(OrdersSink, instance=True)


def test_pipeline_loads_valid_orders(source, sink, reference_date):
    result = run_orders_pipeline(source, sink, reference_date, max_rejection_rate=0.0)

    assert (result.rows_read, result.rows_rejected, result.rows_loaded) == (2, 0, 2)
    sink.replace_partition.assert_called_once()
    loaded, loaded_date = sink.replace_partition.call_args.args
    assert loaded["order_id"].tolist() == ["A1", "A2"]
    assert loaded_date == reference_date


def test_pipeline_does_not_load_above_rejection_limit(source, sink, raw_orders, reference_date):
    raw_orders.loc[0, "amount"] = "abc"
    source.iter_pages.return_value = iter([raw_orders.to_dict("records")])

    with pytest.raises(DataValidationError, match="Taxa de rejeição"):
        run_orders_pipeline(source, sink, reference_date, max_rejection_rate=0.1)

    sink.replace_partition.assert_not_called()
```

HTTP é simulado no transporte, o que exercita URL, parâmetros, status e retry sem acessar a rede:

```python
# tests/unit/connectors/test_orders_api.py
import httpx
import pytest
from tenacity import wait_none

from projeto.connectors.orders_api import MAX_ATTEMPTS, OrdersApiClient
from projeto.exceptions import IngestionError


@pytest.fixture(autouse=True)
def no_retry_wait(monkeypatch):
    monkeypatch.setattr(OrdersApiClient._fetch_page.retry, "wait", wait_none())


def make_client(handler):
    return OrdersApiClient(
        base_url="https://api.test",
        token="token-ficticio",
        timeout_seconds=1,
        transport=httpx.MockTransport(handler),
    )


def test_iter_pages_follows_pagination(reference_date):
    def handler(request):
        assert request.url.params["date"] == "2026-01-31"
        page = int(request.url.params["page"])
        return httpx.Response(200, json={"items": [{"id": page}], "has_next": page < 2})

    with make_client(handler) as client:
        pages = list(client.iter_pages(reference_date))

    assert pages == [[{"id": 1}], [{"id": 2}]]


def test_iter_pages_recovers_from_transient_error(reference_date):
    responses = iter(
        [httpx.Response(503), httpx.Response(200, json={"items": [], "has_next": False})]
    )

    with make_client(lambda _: next(responses)) as client:
        assert list(client.iter_pages(reference_date)) == [[]]


@pytest.mark.parametrize(("status", "expected_calls"), [(401, 1), (503, MAX_ATTEMPTS)])
def test_iter_pages_retries_only_transient_errors(reference_date, status, expected_calls):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(status)

    with make_client(handler) as client, pytest.raises(IngestionError):
        list(client.iter_pages(reference_date))

    assert len(calls) == expected_calls
```

### Integração

```python
# tests/integration/connectors/test_warehouse.py
import pytest
from sqlalchemy import create_engine, func, select

from projeto.connectors.warehouse import OrdersWarehouse, metadata, orders_table
from projeto.transformations.orders import normalize_orders

pytestmark = pytest.mark.integration


@pytest.fixture
def database_url(tmp_path):
    url = f"sqlite:///{(tmp_path / 'warehouse.db').as_posix()}"
    engine = create_engine(url)
    metadata.create_all(engine)
    engine.dispose()
    return url


def test_replace_partition_is_idempotent(database_url, raw_orders, reference_date):
    orders = normalize_orders(raw_orders)

    with OrdersWarehouse(database_url, batch_size=1) as warehouse:
        warehouse.replace_partition(orders, reference_date)
        warehouse.replace_partition(orders, reference_date)

    engine = create_engine(database_url)
    with engine.connect() as connection:
        total = connection.scalar(select(func.count()).select_from(orders_table))
    engine.dispose()
    assert total == len(orders)
```

Use nos testes de integração o mesmo banco de produção sempre que o código depender do dialeto. O SQLite mantém este exemplo executável sem infraestrutura.

---

<a id="5-documentacao-mkdocs-material"></a>

## 5. Documentação: MkDocs Material

### Comandos

```bash
poetry add --group dev mkdocs-material
poetry run mkdocs serve            # http://127.0.0.1:8000, com recarga automática
poetry run mkdocs build            # gera site/
poetry run mkdocs build --strict   # falha com links quebrados (verificação e CI)
```

### O que documentar

**OBRIGATÓRIO**

| Página | Conteúdo |
|---|---|
| `docs/index.md` | Objetivo, visão geral, pré-requisitos e início rápido |
| `docs/architecture.md` | Camadas, fluxo de dados, sistemas externos e principais dependências |
| `docs/development.md` | Ambiente, fluxo de trabalho, testes e verificações |
| `docs/configuration.md` | Cada variável de ambiente: finalidade, padrão e se é obrigatória |
| `docs/modules/*.md` | Por domínio: ingestão, transformações, validações, carga, execução e reprocessamento |
| `docs/decisions/*.md` | Decisões arquiteturais relevantes |

- Atualizar a documentação no mesmo PR que altera comportamento, configuração, comandos, esquema de dados ou arquitetura.
- Registrar toda página no `nav` do `mkdocs.yml`.
- Manter o `README.md` curto, com início rápido e link para a documentação.
- Nunca publicar credenciais, dados pessoais ou amostras reais de produção.

**RECOMENDADO:** explicar motivos, contratos e operação. Não repita em texto o que o código já mostra.

### `mkdocs.yml`

```yaml
# mkdocs.yml
site_name: Projeto
site_description: Documentação técnica dos pipelines de dados
docs_dir: docs

theme:
  name: material
  language: pt-BR
  features:
    - navigation.sections
    - navigation.top
    - content.code.copy
    - search.highlight
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      toggle:
        icon: material/weather-night
        name: Usar tema escuro
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      toggle:
        icon: material/weather-sunny
        name: Usar tema claro

plugins:
  - search

markdown_extensions:
  - admonition
  - attr_list
  - tables
  - toc:
      permalink: true
  - pymdownx.details
  - pymdownx.highlight
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format

nav:
  - Início: index.md
  - Arquitetura: architecture.md
  - Desenvolvimento: development.md
  - Configuração: configuration.md
  - Módulos:
      - Pedidos: modules/orders.md
  - Decisões:
      - 0001 - Carga por partição: decisions/0001-carga-por-particao.md
```

### Modelo de página de módulo

````markdown
<!-- docs/modules/orders.md -->
# Pedidos

Carrega diariamente os pedidos da API comercial na tabela `orders`.

## Fluxo

```mermaid
flowchart LR
    API[API de pedidos] --> I[Ingestão] --> T[Normalização] --> V[Validação]
    V -->|válidos| D[Deduplicação] --> W[(orders)]
    V -->|rejeitados| L[Métrica e log]
```

## Regras

- **Chave:** `order_id`. Em caso de duplicidade, vale o maior `updated_at`.
- **Rejeição:** campos nulos, tipos inválidos ou valor negativo.
- **Limite:** a execução falha se a rejeição ultrapassar `PROJETO_MAX_REJECTION_RATE`.

## Execução e reprocessamento

```bash
poetry run projeto --reference-date 2026-01-31
```

A carga substitui a partição inteira. Repetir a mesma data não duplica dados.
````

### Modelo de decisão arquitetural

```markdown
<!-- docs/decisions/0001-carga-por-particao.md -->
# 0001 - Carga por substituição de partição

- **Status:** aceita
- **Data:** 2026-01-31

## Contexto

Reprocessar uma data com `INSERT` simples duplicava pedidos.

## Decisão

Excluir e inserir a partição de `reference_date` na mesma transação.

## Consequências

- O reprocessamento é seguro.
- A origem precisa fornecer a partição completa em cada execução.
```

---

<a id="6-boas-praticas-de-python"></a>

## 6. Boas práticas de Python

### Estilo, docstrings e tipos

**OBRIGATÓRIO**

- Seguir a PEP 8: `snake_case` para funções e variáveis, `PascalCase` para classes e `UPPER_SNAKE_CASE` para constantes.
- Docstrings conforme a PEP 257, no formato Google, em todo módulo, classe e função pública. Uma linha basta quando a assinatura já explica o uso. Use `Args`, `Returns` e `Raises` quando acrescentarem informação.
- Type hints em todas as funções de `src/`, com sintaxe moderna: `list[str]` e `str | None`.
- Comentários explicam o motivo, não o que a linha faz.

**RECOMENDADO**

- Verificar os tipos com `poetry run mypy`. As anotações são exigidas pelo Ruff, mas só um verificador estático confirma que estão corretas.
- Evitar `Any`, exceto na fronteira com dados externos ainda não validados.
- Usar `dataclass(frozen=True, slots=True)` para estruturas internas e Pydantic para dados externos que precisam de validação.

### Exceções

**OBRIGATÓRIO**

- Capturar exceções específicas e somente quando houver algo a fazer: recuperar, traduzir ou acrescentar contexto.
- Preservar a causa com `raise ... from error`.
- Limitar o `except Exception` ao ponto de entrada, com `logger.exception` e código de saída diferente de zero.
- Registrar cada erro uma única vez, na camada que o trata.

```python
# Errado: esconde a falha e o pipeline segue com dados incompletos
try:
    orders = load(path)
except Exception:
    orders = pd.DataFrame()

# Certo: traduz a falha e preserva a causa
try:
    orders = load(path)
except FileNotFoundError as error:
    raise IngestionError(f"Arquivo não encontrado: {path}") from error
```

### Logging

**OBRIGATÓRIO**

- Usar `logger = logging.getLogger(__name__)` em cada módulo. `print` é proibido em `src/`.
- Configurar o logging uma única vez, em `main.py`.
- Passar valores como argumentos: `logger.info("Linhas lidas: %d", total)`.
- Nunca registrar tokens, senhas, URLs com credenciais, dados pessoais ou registros completos.

| Nível | Uso |
|---|---|
| `DEBUG` | Diagnóstico durante o desenvolvimento |
| `INFO` | Início, fim e métricas de cada etapa |
| `WARNING` | Situação anormal que não impede a execução, como um retry |
| `ERROR` | Falha da operação |

```python
# src/projeto/config/logging_config.py
"""Configuração de logging."""

import logging

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def configure_logging(level: str) -> None:
    """Configura o logging da aplicação. Deve ser chamada uma vez, no início."""
    logging.basicConfig(level=level, format=LOG_FORMAT)
```

<a id="configuracao-e-segredos"></a>

### Configuração e segredos

**OBRIGATÓRIO**

- Ler configurações em um único lugar, validadas na inicialização. `os.environ` não deve aparecer nos demais módulos.
- Tratar credenciais como `SecretStr` e chamar `get_secret_value()` somente ao criar o cliente.
- Versionar o `.env.example` sem valores reais. **PROIBIDO** versionar o `.env`.
- Em produção, injetar segredos por um cofre ou pela plataforma, não por arquivo.
- Se um segredo for versionado, revogá-lo imediatamente. Remover o arquivo não basta, pois ele permanece no histórico do Git.

```python
# src/projeto/config/settings.py
"""Configurações lidas de variáveis de ambiente."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação, com prefixo ``PROJETO_``."""

    model_config = SettingsConfigDict(
        env_prefix="PROJETO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    api_base_url: str
    api_token: SecretStr
    database_url: SecretStr
    request_timeout_seconds: float = Field(default=30.0, gt=0)
    batch_size: int = Field(default=5_000, gt=0)
    max_rejection_rate: float = Field(default=0.05, ge=0, le=1)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Carrega as configurações uma única vez por processo."""
    return Settings()
```

```bash
# .env.example
PROJETO_API_BASE_URL=https://api.exemplo.com
PROJETO_API_TOKEN=
PROJETO_DATABASE_URL=
PROJETO_LOG_LEVEL=INFO
```

```gitignore
# .gitignore
.env
.venv/
__pycache__/
.pytest_cache/
.ruff_cache/
.mypy_cache/
.coverage
htmlcov/
dist/
site/
data/
```

### Constantes

Use uma **constante** para um valor fixo do domínio (`CENTS_PER_UNIT = 100`) e uma **configuração** para um valor que muda entre ambientes ou é ajustado na operação (`batch_size`). É **PROIBIDO** fixar no código URLs de ambiente, caminhos absolutos, credenciais ou limites operacionais.

### Recursos e memória

**OBRIGATÓRIO**

- Abrir arquivos, conexões e transações com `with`.
- Usar `pathlib.Path` e informar `encoding="utf-8"` em arquivos de texto.
- Usar generators para sequências grandes percorridas uma única vez.
- Usar comprehensions para transformações simples. Com mais de duas cláusulas ou com efeito colateral, prefira um `for`.

```python
from collections.abc import Iterator
from pathlib import Path


def iter_error_lines(path: Path) -> Iterator[str]:
    """Percorre o arquivo sem carregá-lo inteiro na memória."""
    with path.open(encoding="utf-8") as file:
        for line in file:
            if "ERROR" in line:
                yield line.rstrip("\n")
```

### Reprodutibilidade entre ambientes

- Declarar a versão do Python em `requires-python` e testar essa versão no CI.
- Armazenar e processar datas em UTC. Converter o fuso apenas na apresentação ou quando a regra de negócio exigir.
- Receber a data de referência como parâmetro. Uma transformação que chama `datetime.now()` não pode ser reprocessada com o mesmo resultado.

---

<a id="7-boas-praticas-de-engenharia-de-dados"></a>

## 7. Boas práticas de Engenharia de Dados

### Separação das etapas

**OBRIGATÓRIO:** ingestão, transformação e carga são funções separadas e testáveis isoladamente.

- **ETL:** transforme em Python quando o volume couber no processamento local ou a regra for difícil de expressar em SQL.
- **ELT:** carregue os dados brutos e transforme no warehouse quando o volume for grande e o motor analítico já estiver disponível.

**RECOMENDADO:** guardar os dados brutos, imutáveis e particionados por data de ingestão, antes de transformar. Isso permite reprocessar sem consultar a origem de novo.

### Validação e qualidade

| Momento | O que verificar | Em caso de falha |
|---|---|---|
| Após a ingestão | Presença de dados, colunas obrigatórias | Interromper |
| Após a normalização | Tipos, nulos, faixas de valores, domínio | Separar os registros e medir a taxa |
| Antes da carga | Taxa de rejeição, unicidade da chave | Interromper acima do limite |
| Após a carga | Contagem no destino, atualização dos dados | Alertar |

**OBRIGATÓRIO**

- **Nulos:** definir a regra por coluna: rejeitar, aceitar ou preencher. `fillna(0)` só é válido quando zero é o significado real da ausência.
- **Duplicados:** definir a chave de negócio e o critério de desempate. `drop_duplicates()` sem `subset` não resolve versões diferentes do mesmo registro.
- **Inconsistentes:** separar e contabilizar. **PROIBIDO** descartar registros em silêncio.
- **Origem vazia:** tratar de forma explícita. Um retorno vazio não pode apagar uma partição válida.
- **Valores monetários:** usar inteiros em centavos ou `Decimal` na persistência, não `float`.

**RECOMENDADO:** persistir os rejeitados com motivo e `run_id` em área de acesso restrito quando alguém for de fato analisá-los ou corrigi-los.

### Idempotência

**OBRIGATÓRIO:** executar o pipeline duas vezes com os mesmos parâmetros produz o mesmo estado final.

| Estratégia | Quando usar |
|---|---|
| Substituir a partição em uma transação | Cargas por período em que a origem fornece a partição completa |
| `MERGE` ou upsert pela chave | Cargas incrementais com atualização de registros |
| Gravar em local temporário e renomear | Arquivos em disco local |

O exemplo exclui e insere na mesma transação. Se a inserção falhar, a versão anterior permanece.

```python
# src/projeto/connectors/warehouse.py
"""Persistência de pedidos no banco analítico."""

from collections.abc import Iterator
from datetime import date
from types import TracebackType
from typing import Any, Self

import pandas as pd
from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    DateTime,
    MetaData,
    String,
    Table,
    create_engine,
    delete,
    insert,
)

metadata = MetaData()

orders_table = Table(
    "orders",
    metadata,
    Column("reference_date", Date, primary_key=True),
    Column("order_id", String(64), primary_key=True),
    Column("customer_id", String(64), nullable=False),
    Column("amount_cents", BigInteger, nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
)


class OrdersWarehouse:
    """Destino de pedidos. Use como context manager para liberar as conexões."""

    def __init__(self, database_url: str, batch_size: int) -> None:
        """Prepara o pool de conexões, sem conectar ainda."""
        # hide_parameters impede que dados dos registros apareçam em erros e logs.
        self._engine = create_engine(database_url, pool_pre_ping=True, hide_parameters=True)
        self._batch_size = batch_size

    def __enter__(self) -> Self:
        """Devolve o próprio destino."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Fecha o pool de conexões."""
        self._engine.dispose()

    def replace_partition(self, orders: pd.DataFrame, reference_date: date) -> None:
        """Substitui os pedidos de uma data em uma única transação."""
        with self._engine.begin() as connection:
            connection.execute(
                delete(orders_table).where(orders_table.c.reference_date == reference_date)
            )
            for batch in self._iter_batches(orders, reference_date):
                connection.execute(insert(orders_table), batch)

    def _iter_batches(
        self, orders: pd.DataFrame, reference_date: date
    ) -> Iterator[list[dict[str, Any]]]:
        partition = orders.assign(reference_date=reference_date)
        for start in range(0, len(partition), self._batch_size):
            batch = partition.iloc[start : start + self._batch_size]
            yield [
                {str(key): value for key, value in row.items()} for row in batch.to_dict("records")
            ]
```

Em produção, crie e altere tabelas com migrações versionadas (por exemplo, Alembic), não dentro do pipeline. `metadata.create_all` fica restrito a testes e ambientes locais.

<a id="conexoes-e-retry"></a>

### Conexões, falhas e retry

**OBRIGATÓRIO**

- Definir timeout em toda chamada externa.
- Reutilizar o cliente ou o pool durante a execução, em vez de abrir uma conexão por registro.
- Aplicar retry **somente** a falhas transitórias (timeout, conexão, HTTP 429 e 5xx) e a operações idempotentes, com espera exponencial, variação aleatória e limite de tentativas.
- Não repetir erros permanentes, como 400, 401, 404 ou violação de contrato.
- Montar SQL com parâmetros. **PROIBIDO** interpolar valores em SQL com f-string, `%` ou `format`.

```python
# src/projeto/connectors/orders_api.py
"""Cliente da API de pedidos."""

import logging
from collections.abc import Iterator
from datetime import date
from http import HTTPStatus
from itertools import count
from types import TracebackType
from typing import Any, Self

import httpx
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_random_exponential,
)

from projeto.exceptions import IngestionError

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
MAX_WAIT_SECONDS = 60


def _is_transient(error: BaseException) -> bool:
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        return status == HTTPStatus.TOO_MANY_REQUESTS or error.response.is_server_error
    return isinstance(error, httpx.TransportError)


class OrdersApiClient:
    """Origem de pedidos via HTTP. Use como context manager."""

    def __init__(
        self,
        base_url: str,
        token: str,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Cria o cliente HTTP. ``transport`` permite simular a API em testes."""
        self._client = httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout_seconds,
            transport=transport,
        )

    def __enter__(self) -> Self:
        """Devolve o próprio cliente."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Fecha as conexões HTTP."""
        self._client.close()

    def iter_pages(self, reference_date: date) -> Iterator[list[dict[str, Any]]]:
        """Itera sobre as páginas de pedidos de uma data.

        Raises:
            IngestionError: Se a API falhar após as tentativas permitidas.
        """
        for page in count(start=1):
            try:
                payload = self._fetch_page(reference_date, page)
            except httpx.HTTPError as error:
                raise IngestionError(f"Falha ao buscar a página {page} de pedidos") from error
            yield payload["items"]
            if not payload["has_next"]:
                return

    @retry(
        retry=retry_if_exception(_is_transient),
        stop=stop_after_attempt(MAX_ATTEMPTS),
        wait=wait_random_exponential(max=MAX_WAIT_SECONDS),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def _fetch_page(self, reference_date: date, page: int) -> dict[str, Any]:
        response = self._client.get(
            "/orders", params={"date": reference_date.isoformat(), "page": page}
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        return payload
```

### Observabilidade e rastreabilidade

**OBRIGATÓRIO** em cada execução:

- Um `run_id` nos logs de início, fim e falha de validação do pipeline.
- Data de referência, duração e quantidade de linhas lidas, rejeitadas e carregadas.
- Código de saída diferente de zero em caso de falha, para que o orquestrador a detecte.

**RECOMENDADO:** gravar `run_id` e horário de carga nas tabelas de destino quando for preciso rastrear a origem de cada linha. Alertar sobre ausência de execução e volume anormal, não apenas sobre erros.

### Volume e memória

O pipeline de exemplo mantém uma partição diária na memória. Quando ela não couber com folga:

1. Leia somente o necessário, com `columns=` ou `usecols=`, e filtre na origem.
2. Reduza os tipos: `category` para textos repetidos e inteiros menores quando a faixa permitir.
3. Processe em lotes.
4. Leve o processamento ao warehouse ou adote um motor adequado ao volume, com a decisão registrada.

```python
from pathlib import Path

import pandas as pd


def total_by_customer(path: Path, chunk_size: int) -> pd.Series:
    """Soma valores por cliente sem carregar o arquivo inteiro."""
    partials = [
        chunk.groupby("customer_id")["amount_cents"].sum()
        for chunk in pd.read_csv(
            path, usecols=["customer_id", "amount_cents"], chunksize=chunk_size
        )
    ]
    return pd.concat(partials).groupby(level=0).sum()
```

> **Atenção:** deduplicação, ordenação, mediana e contagem de distintos não podem ser calculadas lote a lote sem uma etapa global. Deduplicar cada lote não remove duplicados entre lotes.

**PROIBIDO** usar `iterrows()` ou `apply(axis=1)` quando houver operação vetorizada equivalente.

### Dados sensíveis

**OBRIGATÓRIO**

- Coletar apenas os campos necessários.
- Mascarar ou pseudonimizar dados pessoais antes de camadas de amplo acesso.
- Usar credenciais de menor privilégio e separadas por ambiente.
- Usar dados sintéticos em testes e documentação.

---

<a id="8-fluxo-de-desenvolvimento-e-ci"></a>

## 8. Fluxo de desenvolvimento e CI

1. **Preparar:** crie uma branch e execute `poetry install`.
2. **Implementar:** respeite as responsabilidades da [seção 2](#2-arquitetura-e-organizacao).
3. **Padronizar:** execute o Ruff.
4. **Testar:** crie ou atualize os testes.
5. **Medir:** confirme a cobertura mínima de 50%.
6. **Documentar:** atualize `docs/` se houver mudança relevante.
7. **Verificar:** execute todas as verificações abaixo antes do commit.
8. **Revisar:** abra um PR pequeno, com um único objetivo.

<a id="verificacao-completa"></a>

### Verificação completa

Corrigir e formatar:

```bash
poetry run ruff check . --fix
poetry run ruff format .
```

Verificar. Todos os comandos devem terminar com sucesso:

```bash
poetry check --lock
poetry run ruff check .
poetry run ruff format --check .
poetry run pytest
poetry run mkdocs build --strict
```

Complementares: `poetry run mypy` (**RECOMENDADO**) e, ao alterar conectores ou persistência, `poetry run pytest tests/integration -m integration --no-cov` (**OBRIGATÓRIO**).

### GitHub Actions

**RECOMENDADO:** executar as mesmas verificações em todo PR e exigir sucesso para o merge.

```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  quality:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v7

      - name: Instalar Poetry
        run: pipx install "poetry>=2.2,<3.0"

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: poetry

      - name: Validar dependências
        run: poetry check --lock

      - name: Instalar dependências
        run: poetry install --no-interaction

      - name: Lint
        run: poetry run ruff check .

      - name: Formatação
        run: poetry run ruff format --check .

      - name: Testes unitários e cobertura
        run: poetry run pytest

      - name: Testes de integração
        run: poetry run pytest tests/integration -m integration --no-cov

      - name: Documentação
        run: poetry run mkdocs build --strict
```

O CI usa `--check` e não corrige código. As correções são feitas localmente e revisadas no PR.

---

<a id="9-regras-para-agentes-de-ia"></a>

## 9. Regras para agentes de IA

Estas regras valem para qualquer agente que leia ou altere o projeto.

### Antes de alterar

**OBRIGATÓRIO**

1. Ler o `pyproject.toml`, a árvore de `src/` e `tests/` e os módulos relacionados à tarefa.
2. Identificar o nome real do pacote e substituir `projeto` por ele.
3. Procurar funções, fixtures e padrões existentes antes de criar outros.
4. Verificar se há alterações locais do usuário e preservá-las.
5. Definir em qual camada a mudança pertence, conforme a [seção 2](#2-arquitetura-e-organizacao).

Se o projeto existente divergir deste guia, siga o guia no código novo, informe a divergência e não reestruture o que está fora do escopo sem autorização.

### Durante a implementação

**OBRIGATÓRIO**

- Respeitar integralmente a arquitetura e os padrões deste documento.
- Usar somente o Poetry para pacotes e ambiente virtual. Se faltar um pacote, usar `poetry add`, nunca `pip`.
- Adicionar uma dependência apenas quando a biblioteca padrão e as já instaladas não resolverem bem, e informar o motivo.
- Criar somente os arquivos necessários e separar funcionalidades independentes em módulos próprios.
- Criar ou atualizar testes sempre que um comportamento mudar.
- Atualizar a documentação quando mudarem comportamento, configuração, comandos, esquema ou arquitetura.
- Preferir a solução mais simples que atenda ao pedido, legível e sustentável.

**PROIBIDO**

- Remover ou enfraquecer testes, regras de lint, limite de cobertura ou etapas do CI para contornar falhas.
- Ignorar erros sem justificativa técnica.
- Ler, exibir ou versionar segredos, inclusive o conteúdo do `.env`.
- Executar pipelines contra ambientes de produção sem autorização explícita.
- Declarar que uma verificação passou sem tê-la executado.

### Antes de concluir

**OBRIGATÓRIO**

1. Executar a [verificação completa](#verificacao-completa) no que for aplicável. O Ruff é executado após toda alteração de código.
2. Corrigir a causa das falhas e executar novamente.
3. Informar os resultados reais, com este formato:

```text
Alterações: <o que mudou e onde>

Verificações:
- poetry check --lock: passou
- ruff check: passou
- ruff format --check: passou
- pytest: 18 passaram, cobertura de 87%
- mkdocs build --strict: não executado (sem mudanças na documentação)

Pendências: <limitações, riscos ou "nenhuma">
```

Os valores acima são ilustrativos. Use sempre a saída da execução atual.

### Quando uma regra não puder ser cumprida

O agente deve informar **qual** regra, **por que** não foi cumprida, **o impacto** e **como** o usuário pode concluir a etapa. Exemplo:

> Os testes de integração não foram executados porque o banco de testes não está acessível neste ambiente. A gravação no destino não foi validada. Para verificar, execute `poetry run pytest tests/integration -m integration --no-cov` com acesso ao banco.

Se a falha já existia antes da alteração, informe isso com evidências e não a corrija fora do escopo sem avisar.

---

## 10. Checklists

### Novo projeto

- [ ] Estrutura `src/`, `tests/` e `docs/` criada
- [ ] `pyproject.toml` completo, com `projeto` substituído pelo nome real
- [ ] `poetry.lock` versionado
- [ ] `.gitignore` e `.env.example` criados
- [ ] `README.md` com início rápido e `mkdocs.yml` configurado
- [ ] CI ativo e exigido para merge
- [ ] Verificação completa executada com sucesso

### Antes do commit ou PR

- [ ] Código na camada correta, sem dependência circular
- [ ] Dependências alteradas somente pelo Poetry, com o lock atualizado
- [ ] `ruff check` e `ruff format --check` sem erros
- [ ] Nenhuma supressão sem código e justificativa
- [ ] Testes de sucesso, falha e casos extremos
- [ ] `poetry run pytest` com sucesso e cobertura de pelo menos 50%
- [ ] Documentação atualizada e `mkdocs build --strict` sem erros
- [ ] Nenhum segredo ou dado real no diff

### Novo pipeline

- [ ] Ingestão, transformação, validação e carga separadas
- [ ] Data de referência recebida como parâmetro
- [ ] Contrato de entrada e tratamento de origem vazia definidos
- [ ] Regras para nulos, duplicados e inconsistentes documentadas
- [ ] Carga idempotente, verificada por teste
- [ ] Timeout e retry apenas para falhas transitórias
- [ ] `run_id`, duração e contagens registrados
- [ ] Volume esperado compatível com a memória disponível
- [ ] Execução e reprocessamento documentados
