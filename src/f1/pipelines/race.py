"""Pipeline de corridas."""

import logging
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import uuid4

import pandas as pd

from f1.exceptions import DataValidationError, PipelineError
from f1.ingestion.race import RaceSource, ingest_race, ingest_season_sessions
from f1.transformations.drivers import normalize_drivers
from f1.transformations.laps import normalize_laps
from f1.transformations.pit_stops import normalize_pit_stops
from f1.transformations.results import normalize_results
from f1.transformations.sessions import normalize_sessions
from f1.transformations.stints import normalize_stints
from f1.validation import contracts
from f1.validation.contracts import DatasetContract
from f1.validation.quality import QualityResult, check_quality, enforce_limits

logger = logging.getLogger(__name__)

Normalizer = Callable[[pd.DataFrame], pd.DataFrame]

DATASETS: tuple[tuple[DatasetContract, Normalizer], ...] = (
    (contracts.SESSIONS, normalize_sessions),
    (contracts.DRIVERS, normalize_drivers),
    (contracts.SESSION_RESULTS, normalize_results),
    (contracts.LAPS, normalize_laps),
    (contracts.STINTS, normalize_stints),
    (contracts.PIT_STOPS, normalize_pit_stops),
)


class RaceSink(Protocol):
    """Destino capaz de persistir uma sessão completa."""

    def count_rows(self, table: str, session_key: int) -> int:
        """Conta as linhas gravadas de uma sessão em uma tabela."""
        ...

    def replace_session(self, session_key: int, tables: Mapping[str, pd.DataFrame]) -> None:
        """Substitui atomicamente os dados de uma sessão em todas as tabelas."""
        ...


@dataclass(frozen=True, slots=True)
class PipelineResult:
    """Métricas da carga de uma sessão."""

    run_id: str
    rows_read: int
    rows_rejected: int
    rows_duplicated: int
    rows_loaded: int


@dataclass(frozen=True, slots=True)
class SeasonResult:
    """Sessões carregadas e com falha na execução de um ano."""

    loaded: list[int]
    failed: list[int]


def run_race_pipeline(
    source: RaceSource,
    sink: RaceSink,
    session_key: int,
    now: datetime,
    max_rejection_rate: float,
) -> PipelineResult:
    """Executa ingestão, transformação, validação e carga de uma corrida.

    Args:
        source: Origem dos dados.
        sink: Destino dos dados.
        session_key: Sessão a carregar.
        now: Instante da execução, em UTC. É gravado em ``loaded_at``.
        max_rejection_rate: Proporção máxima de rejeitados em cada conjunto.

    Raises:
        PipelineError: Se a origem, a validação ou a carga falhar. O destino
            não é alterado.
    """
    run_id = uuid4().hex
    started_at = time.perf_counter()
    logger.info("Pipeline iniciado run_id=%s session_key=%d", run_id, session_key)
    try:
        checked = _prepare_race(source, session_key, now, max_rejection_rate)
        _protect_loaded_rows(sink, session_key, checked)
        tables = {
            name: result.valid.assign(run_id=run_id, loaded_at=pd.Timestamp(now))
            for name, result in checked.items()
        }
        sink.replace_session(session_key, tables)
    except PipelineError as error:
        error.add_note(f"run_id={run_id} session_key={session_key}")
        raise

    results = checked.values()
    metrics = PipelineResult(
        run_id=run_id,
        rows_read=sum(len(r.valid) + len(r.rejected) + r.duplicates for r in results),
        rows_rejected=sum(len(r.rejected) for r in results),
        rows_duplicated=sum(r.duplicates for r in results),
        rows_loaded=sum(len(r.valid) for r in results),
    )
    logger.info(
        "Pipeline concluído run_id=%s session_key=%d rows_read=%d rows_rejected=%d "
        "rows_duplicated=%d rows_loaded=%d duration_s=%.2f",
        run_id,
        session_key,
        metrics.rows_read,
        metrics.rows_rejected,
        metrics.rows_duplicated,
        metrics.rows_loaded,
        time.perf_counter() - started_at,
    )
    return metrics


def run_season_pipeline(
    source: RaceSource,
    sink: RaceSink,
    year: int,
    now: datetime,
    max_rejection_rate: float,
) -> SeasonResult:
    """Carrega todas as corridas encerradas de um ano.

    A falha de uma sessão é registrada e não impede a carga das demais.

    Raises:
        PipelineError: Se a lista de sessões do ano não puder ser obtida.
    """
    raw = ingest_season_sessions(source, year)
    sessions = _check_dataset(raw, contracts.SESSIONS, normalize_sessions, max_rejection_rate).valid

    finished = contracts.is_finished(sessions, now)
    for session_key in sessions.loc[~finished, "session_key"].tolist():
        logger.info("Sessão ignorada, cancelada ou não encerrada session_key=%d", session_key)

    loaded: list[int] = []
    failed: list[int] = []
    for session_key in sessions.loc[finished, "session_key"].tolist():
        try:
            run_race_pipeline(source, sink, session_key, now, max_rejection_rate)
        except PipelineError:
            logger.exception("Sessão falhou session_key=%d", session_key)
            failed.append(session_key)
        else:
            loaded.append(session_key)
    logger.info("Ano concluído year=%d loaded=%d failed=%d", year, len(loaded), len(failed))
    return SeasonResult(loaded=loaded, failed=failed)


def _prepare_race(
    source: RaceSource, session_key: int, now: datetime, max_rejection_rate: float
) -> dict[str, QualityResult]:
    raw = ingest_race(source, session_key)
    checked: dict[str, QualityResult] = {}
    for contract, normalize in DATASETS:
        result = _check_dataset(raw[contract.name], contract, normalize, max_rejection_rate)
        contracts.validate_partition(result.valid, contract, session_key)
        if contract is contracts.SESSIONS:
            contracts.validate_session(result.valid, now)
        checked[contract.name] = result
    return checked


def _check_dataset(
    raw: pd.DataFrame,
    contract: DatasetContract,
    normalize: Normalizer,
    max_rejection_rate: float,
) -> QualityResult:
    contracts.validate_raw(raw, contract)
    # Uma resposta vazia não traz colunas; o reindex as recria.
    rows = raw.reindex(columns=contract.required_columns)
    result = check_quality(rows, normalize(rows), contract)
    if len(result.rejected) or result.duplicates:
        logger.warning(
            "Registros descartados dataset=%s rejected=%d duplicated=%d",
            contract.name,
            len(result.rejected),
            result.duplicates,
        )
    enforce_limits(result, contract, max_rejection_rate)
    return result


def _protect_loaded_rows(
    sink: RaceSink, session_key: int, checked: Mapping[str, QualityResult]
) -> None:
    """Impede que um conjunto vazio apague linhas já gravadas."""
    for name, result in checked.items():
        if not result.valid.empty:
            continue
        if sink.count_rows(name, session_key):
            raise DataValidationError(f"{name} veio vazio, mas já há linhas gravadas")
        logger.warning("Conjunto vazio dataset=%s session_key=%d", name, session_key)
