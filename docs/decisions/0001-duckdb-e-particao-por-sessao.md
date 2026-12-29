# 0001 - DuckDB com partição por sessão

- **Status:** aceita
- **Data:** 2026-12-29

## Contexto

Os dados serão consultados localmente, por SQL ou notebook. A API entrega cada sessão completa, e alguns campos mudam horas depois da corrida, o que exige recarga.

## Decisão

Gravar em um arquivo DuckDB e substituir as linhas de cada `session_key`, nas seis tabelas, em uma única transação.

As tabelas são criadas pelo próprio pipeline, com `CREATE TABLE IF NOT EXISTS`. Migrações versionadas serão adotadas quando o esquema mudar.

## Consequências

- Não há servidor para instalar, e a recarga é segura.
- Somente um processo pode gravar por vez. Escrita concorrente exigiria outro banco, como o PostgreSQL.
- `CREATE TABLE IF NOT EXISTS` não altera tabelas existentes. Enquanto não houver migrações, mudar o esquema exige recriar o arquivo e recarregar as sessões.
