# Desenvolvimento

## Ambiente

```bash
poetry install
```

Se o Poetry reutilizar outro ambiente em vez de criar o do projeto, confira se a variável `VIRTUAL_ENV` está definida no terminal e remova-a. O caminho em uso aparece em `poetry env info --path`.

Ative os hooks de pre-commit, uma vez por clone:

```bash
poetry run pre-commit install
```

A cada commit, eles validam o `poetry.lock` e executam o Ruff (lint com correção e formatação) nos arquivos alterados. Se um hook alterar arquivos, o commit é interrompido: revise, execute `git add` e faça o commit de novo. Os testes continuam no CI.

## Fluxo de trabalho

1. Crie uma branch.
2. Implemente na camada correta, conforme a [arquitetura](architecture.md).
3. Crie ou atualize os testes e a documentação.
4. Execute as verificações e abra um PR pequeno.

## Atalhos

| Comando | Executa |
|---|---|
| `poetry run task test` | `pytest`: testes unitários e cobertura mínima |
| `poetry run task lint` | `ruff check .`: verifica, sem alterar |
| `poetry run task format` | `ruff format .`: formata os arquivos |
| `poetry run task dashboard` | `streamlit run`: dashboard em `http://127.0.0.1:8501` |
| `poetry run task docs` | `mkdocs serve`: site local em `http://127.0.0.1:8000` |

Argumentos extras são repassados: `poetry run task lint --fix`. Os atalhos não substituem a verificação completa abaixo.

## Verificações

Corrigir e formatar:

```bash
poetry run ruff check . --fix
poetry run ruff format .
```

Verificar antes do PR:

```bash
poetry check --lock
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy
poetry run pytest
poetry run pytest tests/integration -m integration --no-cov
poetry run mkdocs build --strict
```

O CI não executa o `mypy` nem verifica a documentação nos PRs; rode os dois localmente.

A cada push na `main`, depois que as verificações passam, o CI publica a documentação na branch `gh-pages` com `mkdocs gh-deploy`.

## Testes

- `tests/unit/` espelha `src/f1/` e não acessa rede nem banco. A cobertura mínima é de 50%.
- `tests/integration/` grava em um arquivo DuckDB temporário.
- Os dados dos testes são sintéticos e ficam em `tests/conftest.py`.

## Novo conjunto de dados

1. Acrescente o endpoint em `ingestion/race.py`.
2. Crie a transformação e o contrato.
3. Acrescente a tabela em `connectors/schema.py`.
4. Registre o par contrato e transformação em `DATASETS`, em `pipelines/race.py`.
