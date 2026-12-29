import pandas as pd
import pytest

from f1.exceptions import DataValidationError
from f1.transformations.sessions import normalize_sessions
from f1.validation import contracts


@pytest.mark.parametrize(
    "contract",
    [contracts.SESSIONS, contracts.DRIVERS, contracts.SESSION_RESULTS, contracts.LAPS],
    ids=lambda contract: contract.name,
)
def test_validate_raw_rejects_empty_required_dataset(contract):
    with pytest.raises(DataValidationError, match=contract.name):
        contracts.validate_raw(pd.DataFrame(), contract)


@pytest.mark.parametrize(
    "contract", [contracts.STINTS, contracts.PIT_STOPS], ids=lambda contract: contract.name
)
def test_validate_raw_accepts_empty_optional_dataset(contract):
    contracts.validate_raw(pd.DataFrame(), contract)


def test_validate_raw_reports_missing_column(raw):
    with pytest.raises(DataValidationError, match="lap_duration"):
        contracts.validate_raw(raw["/laps"].drop(columns="lap_duration"), contracts.LAPS)


def test_validate_partition_rejects_rows_of_other_session():
    rows = pd.DataFrame({"session_key": [100, 101]})

    with pytest.raises(DataValidationError, match="outra sessão"):
        contracts.validate_partition(rows, contracts.LAPS, 100)


def test_validate_session_accepts_finished_race(raw, now):
    contracts.validate_session(normalize_sessions(raw["/sessions"]), now)


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("session_type", "Qualifying", "corrida"),
        ("session_type", None, "corrida"),
        ("is_cancelled", True, "cancelada"),
        ("date_end", "2024-06-01T00:00:01+00:00", "não terminou"),
        ("date_end", None, "não terminou"),
    ],
)
def test_validate_session_rejects_out_of_scope(raw, now, column, value, message):
    sessions = normalize_sessions(raw["/sessions"].assign(**{column: value}))

    with pytest.raises(DataValidationError, match=message):
        contracts.validate_session(sessions, now)


def test_is_finished_accepts_session_ending_exactly_now(raw, now):
    sessions = normalize_sessions(raw["/sessions"].assign(date_end=now.isoformat()))

    assert contracts.is_finished(sessions, now).tolist() == [True]
