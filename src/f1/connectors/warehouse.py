"""Persistência das corridas no DuckDB."""

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from types import TracebackType
from typing import Self

import duckdb
import pandas as pd

from f1.connectors.schema import COUNT_SESSION, CREATE_TABLES, DELETE_SESSION
from f1.exceptions import LoadError


class RaceWarehouse:
    """Destino das corridas. Use como context manager para liberar o arquivo."""

    def __init__(self, database_path: Path) -> None:
        """Abre o banco e cria as tabelas que ainda não existem.

        Raises:
            LoadError: Se o banco não puder ser aberto, por exemplo por estar
                em uso por outro processo.
        """
        try:
            database_path.parent.mkdir(parents=True, exist_ok=True)
            self._connection = duckdb.connect(str(database_path))
        except (duckdb.Error, OSError) as error:
            raise LoadError(f"Falha ao abrir o banco {database_path}") from error
        try:
            for statement in CREATE_TABLES.values():
                self._connection.execute(statement)
        except duckdb.Error as error:
            self._connection.close()
            raise LoadError("Falha ao criar as tabelas") from error

    def __enter__(self) -> Self:
        """Devolve o próprio destino."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Fecha a conexão."""
        self._connection.close()

    def count_rows(self, table: str, session_key: int) -> int:
        """Conta as linhas gravadas de uma sessão em uma tabela.

        Raises:
            LoadError: Se a consulta falhar.
        """
        try:
            row = self._connection.execute(COUNT_SESSION[table], [session_key]).fetchone()
        except duckdb.Error as error:
            raise LoadError(f"Falha ao consultar a tabela {table}") from error
        return int(row[0]) if row else 0

    def replace_session(self, session_key: int, tables: Mapping[str, pd.DataFrame]) -> None:
        """Substitui os dados de uma sessão em todas as tabelas, em uma única transação.

        Raises:
            LoadError: Se a gravação falhar. A versão anterior é preservada.
        """
        try:
            with self._transaction():
                for table, rows in tables.items():
                    self._connection.execute(DELETE_SESSION[table], [session_key])
                    self._connection.append(table, rows, by_name=True)
        except duckdb.Error as error:
            raise LoadError(f"Falha ao gravar a sessão {session_key}") from error

    @contextmanager
    def _transaction(self) -> Iterator[None]:
        self._connection.begin()
        try:
            yield
        except BaseException:
            self._connection.rollback()
            raise
        self._connection.commit()
