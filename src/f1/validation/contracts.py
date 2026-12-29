"""Contratos dos conjuntos de dados."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from f1.exceptions import DataValidationError

RACE_SESSION_TYPE = "Race"


@dataclass(frozen=True, slots=True)
class DatasetContract:
    """Regras de um conjunto de dados.

    Attributes:
        name: Nome do conjunto e da tabela de destino.
        key: Colunas que identificam uma linha. Não aceitam nulos.
        conversions: Colunas brutas convertidas de tipo e as colunas em que
            resultam. Um valor preenchido que resulta só em nulos é inválido.
        text_columns: Colunas brutas de texto, nas quais o nulo é aceito.
        non_negative: Colunas transformadas que não aceitam valores negativos.
        allows_empty: Se a origem pode não ter registros para a sessão.
    """

    name: str
    key: tuple[str, ...]
    conversions: Mapping[str, tuple[str, ...]]
    text_columns: tuple[str, ...] = ()
    non_negative: tuple[str, ...] = ()
    allows_empty: bool = False

    @property
    def required_columns(self) -> list[str]:
        """Colunas que a origem precisa fornecer."""
        return [*self.conversions, *self.text_columns]


def _same_name(*columns: str) -> dict[str, tuple[str, ...]]:
    return {column: (column,) for column in columns}


SESSIONS = DatasetContract(
    name="sessions",
    key=("session_key",),
    conversions=_same_name(
        "session_key",
        "meeting_key",
        "year",
        "date_start",
        "date_end",
        "circuit_key",
        "is_cancelled",
    ),
    text_columns=(
        "session_name",
        "session_type",
        "gmt_offset",
        "circuit_short_name",
        "country_name",
        "location",
    ),
)
DRIVERS = DatasetContract(
    name="drivers",
    key=("session_key", "driver_number"),
    conversions=_same_name("session_key", "driver_number"),
    text_columns=("full_name", "name_acronym", "team_name", "team_colour"),
)
SESSION_RESULTS = DatasetContract(
    name="session_results",
    key=("session_key", "driver_number"),
    conversions={
        **_same_name(
            "session_key",
            "driver_number",
            "position",
            "number_of_laps",
            "points",
            "dnf",
            "dns",
            "dsq",
        ),
        "duration": ("duration_ms",),
        "gap_to_leader": ("gap_to_leader_ms", "laps_behind"),
    },
    non_negative=("duration_ms", "gap_to_leader_ms"),
)
LAPS = DatasetContract(
    name="laps",
    key=("session_key", "driver_number", "lap_number"),
    conversions={
        **_same_name(
            "session_key",
            "driver_number",
            "lap_number",
            "date_start",
            "i1_speed",
            "i2_speed",
            "st_speed",
            "is_pit_out_lap",
        ),
        "lap_duration": ("lap_duration_ms",),
        "duration_sector_1": ("sector_1_ms",),
        "duration_sector_2": ("sector_2_ms",),
        "duration_sector_3": ("sector_3_ms",),
    },
    non_negative=("lap_duration_ms", "sector_1_ms", "sector_2_ms", "sector_3_ms"),
)
STINTS = DatasetContract(
    name="stints",
    key=("session_key", "driver_number", "stint_number"),
    conversions=_same_name(
        "session_key",
        "driver_number",
        "stint_number",
        "lap_start",
        "lap_end",
        "tyre_age_at_start",
    ),
    text_columns=("compound",),
    allows_empty=True,
)
PIT_STOPS = DatasetContract(
    name="pit_stops",
    key=("session_key", "driver_number", "lap_number"),
    conversions={
        **_same_name("session_key", "driver_number", "lap_number"),
        "date": ("recorded_at",),
        "lane_duration": ("lane_duration_ms",),
        "stop_duration": ("stop_duration_ms",),
    },
    non_negative=("lane_duration_ms", "stop_duration_ms"),
    allows_empty=True,
)


def validate_raw(raw: pd.DataFrame, contract: DatasetContract) -> None:
    """Verifica se os dados brutos têm registros e as colunas obrigatórias.

    Raises:
        DataValidationError: Se faltarem colunas ou registros obrigatórios.
    """
    if raw.empty:
        if contract.allows_empty:
            return
        raise DataValidationError(f"A origem não retornou registros de {contract.name}")
    missing = set(contract.required_columns) - set(raw.columns)
    if missing:
        raise DataValidationError(f"Colunas ausentes em {contract.name}: {sorted(missing)}")


def validate_partition(rows: pd.DataFrame, contract: DatasetContract, session_key: int) -> None:
    """Verifica se todas as linhas pertencem à sessão pedida.

    A carga substitui uma única sessão; linhas de outra violariam essa garantia.

    Raises:
        DataValidationError: Se houver linhas de outra sessão.
    """
    if rows["session_key"].ne(session_key).any():
        raise DataValidationError(f"{contract.name} tem linhas de outra sessão")


def validate_session(sessions: pd.DataFrame, now: datetime) -> None:
    """Verifica se a sessão é uma corrida realizada e já encerrada.

    Raises:
        DataValidationError: Se a sessão estiver fora do escopo do pipeline.
    """
    is_race = sessions["session_type"].eq(RACE_SESSION_TYPE).fillna(value=False)
    if not is_race.all():
        raise DataValidationError("A sessão não é do tipo corrida")
    if not is_finished(sessions, now).all():
        raise DataValidationError("A sessão foi cancelada ou não terminou")


def is_finished(sessions: pd.DataFrame, now: datetime) -> pd.Series:
    """Indica quais sessões foram realizadas e já terminaram em ``now``."""
    was_held = ~sessions["is_cancelled"].fillna(value=False).astype(bool)
    return was_held & (sessions["date_end"] <= now)
