"""Ingestão dos dados de corridas."""

from collections.abc import Mapping
from typing import Any, Protocol

import pandas as pd

ENDPOINTS = {
    "sessions": "/sessions",
    "drivers": "/drivers",
    "session_results": "/session_result",
    "laps": "/laps",
    "stints": "/stints",
    "pit_stops": "/pit",
}
RACE_SESSION_TYPE = "Race"


class RaceSource(Protocol):
    """Origem capaz de fornecer os registros de um endpoint."""

    def fetch(self, endpoint: str, params: Mapping[str, str | int]) -> list[dict[str, Any]]:
        """Busca os registros que atendem aos filtros."""
        ...


def ingest_race(source: RaceSource, session_key: int) -> dict[str, pd.DataFrame]:
    """Obtém os seis conjuntos brutos de uma sessão, sem aplicar regras de negócio."""
    return {
        dataset: pd.DataFrame.from_records(source.fetch(endpoint, {"session_key": session_key}))
        for dataset, endpoint in ENDPOINTS.items()
    }


def ingest_season_sessions(source: RaceSource, year: int) -> pd.DataFrame:
    """Obtém as sessões do tipo corrida de um ano."""
    records = source.fetch(ENDPOINTS["sessions"], {"year": year, "session_type": RACE_SESSION_TYPE})
    return pd.DataFrame.from_records(records)
