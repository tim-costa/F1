"""Leitura das corridas gravadas no DuckDB."""

from pathlib import Path

import duckdb
import pandas as pd

from f1.exceptions import LoadError

SESSIONS = """
    SELECT session_key, year, session_name, date_start, gmt_offset, circuit_short_name, country_name
    FROM sessions
    ORDER BY date_start DESC
"""

RESULTS = """
    SELECT r.driver_number, d.full_name, d.name_acronym, d.team_name, r.position,
           r.number_of_laps, r.points, r.dnf, r.dns, r.dsq, r.gap_to_leader_ms, r.laps_behind
    FROM session_results AS r
    LEFT JOIN drivers AS d USING (session_key, driver_number)
    WHERE r.session_key = ?
    ORDER BY r.position NULLS LAST, r.number_of_laps DESC, r.driver_number
"""

LAPS = """
    SELECT l.driver_number, l.lap_number, l.lap_duration_ms,
           coalesce(l.is_pit_out_lap, false) AS is_pit_out_lap,
           p.lap_number IS NOT NULL AS is_pit_in_lap
    FROM laps AS l
    LEFT JOIN pit_stops AS p USING (session_key, driver_number, lap_number)
    WHERE l.session_key = ?
    ORDER BY l.driver_number, l.lap_number
"""

STINTS = """
    SELECT driver_number, stint_number, compound, lap_start, lap_end, tyre_age_at_start
    FROM stints
    WHERE session_key = ?
    ORDER BY driver_number, stint_number
"""

PIT_STOPS = """
    SELECT driver_number, lap_number, lane_duration_ms, stop_duration_ms
    FROM pit_stops
    WHERE session_key = ?
    ORDER BY lap_number, recorded_at
"""

SEASON_POINTS = """
    SELECT coalesce(d.full_name, CAST(r.driver_number AS VARCHAR)) AS full_name,
           arg_max(d.team_name, s.date_start) AS team_name,
           sum(coalesce(r.points, 0)) AS points
    FROM session_results AS r
    JOIN sessions AS s USING (session_key)
    LEFT JOIN drivers AS d USING (session_key, driver_number)
    WHERE s.year = ?
    GROUP BY ALL
    ORDER BY points DESC, full_name
"""


class RaceReader:
    """Consultas somente leitura.

    Cada consulta abre e fecha a própria conexão, para não impedir que o
    pipeline grave no mesmo arquivo.
    """

    def __init__(self, database_path: Path) -> None:
        """Guarda o caminho do banco, sem abri-lo."""
        self._database_path = database_path

    def sessions(self) -> pd.DataFrame:
        """Lista as sessões carregadas, da mais recente para a mais antiga."""
        return self._query(SESSIONS)

    def results(self, session_key: int) -> pd.DataFrame:
        """Resultado da sessão, com os dados dos pilotos, em ordem de chegada."""
        return self._query(RESULTS, session_key)

    def laps(self, session_key: int) -> pd.DataFrame:
        """Voltas da sessão, com a indicação de entrada e saída dos boxes."""
        return self._query(LAPS, session_key)

    def stints(self, session_key: int) -> pd.DataFrame:
        """Stints da sessão."""
        return self._query(STINTS, session_key)

    def pit_stops(self, session_key: int) -> pd.DataFrame:
        """Pit stops da sessão."""
        return self._query(PIT_STOPS, session_key)

    def season_points(self, year: int) -> pd.DataFrame:
        """Pontos por piloto, somados nas sessões carregadas do ano.

        Agrupa por nome, porque um piloto pode usar números diferentes no ano.
        """
        return self._query(SEASON_POINTS, year)

    def _query(self, statement: str, *parameters: int) -> pd.DataFrame:
        try:
            with duckdb.connect(str(self._database_path), read_only=True) as connection:
                return connection.execute(statement, list(parameters)).df()
        except (duckdb.Error, OSError) as error:
            raise LoadError(f"Falha ao ler o banco {self._database_path}") from error
