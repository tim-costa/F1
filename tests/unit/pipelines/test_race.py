from unittest.mock import create_autospec

import pandas as pd
import pytest

from f1.exceptions import DataValidationError, IngestionError, LoadError
from f1.pipelines.race import RaceSink, run_race_pipeline, run_season_pipeline


@pytest.fixture
def sink():
    mock = create_autospec(RaceSink, instance=True)
    mock.count_rows.return_value = 0
    return mock


def test_race_pipeline_loads_every_dataset(source, sink, now):
    result = run_race_pipeline(source, sink, 100, now, max_rejection_rate=0)

    assert (result.rows_read, result.rows_rejected, result.rows_loaded) == (12, 0, 12)
    sink.replace_session.assert_called_once()
    session_key, tables = sink.replace_session.call_args.args
    assert session_key == 100
    assert len(tables) == 6
    for rows in tables.values():
        assert set(rows["run_id"]) == {result.run_id}
        assert set(rows["loaded_at"]) == {pd.Timestamp(now)}


def test_race_pipeline_counts_rejected_and_duplicated(source, payloads, sink, now):
    laps = payloads["/laps"]
    payloads["/laps"] = [*laps, laps[0], {**laps[0], "lap_number": None}]

    result = run_race_pipeline(source, sink, 100, now, max_rejection_rate=0.5)

    assert (result.rows_read, result.rows_rejected, result.rows_duplicated) == (14, 1, 1)
    assert result.rows_loaded == 12


@pytest.mark.parametrize("endpoint", ["/sessions", "/drivers", "/session_result", "/laps"])
def test_race_pipeline_stops_when_required_dataset_is_empty(source, payloads, sink, now, endpoint):
    payloads[endpoint] = []

    with pytest.raises(DataValidationError, match="não retornou"):
        run_race_pipeline(source, sink, 100, now, max_rejection_rate=1)

    sink.replace_session.assert_not_called()


def test_race_pipeline_accepts_empty_optional_datasets(source, payloads, sink, now, caplog):
    payloads["/stints"] = []
    payloads["/pit"] = []

    run_race_pipeline(source, sink, 100, now, max_rejection_rate=0)

    tables = sink.replace_session.call_args.args[1]
    assert tables["stints"].empty
    assert tables["pit_stops"].empty
    assert "Conjunto vazio dataset=stints" in caplog.text
    assert "Conjunto vazio dataset=pit_stops" in caplog.text


def test_race_pipeline_does_not_erase_loaded_rows_with_empty_dataset(source, payloads, sink, now):
    payloads["/pit"] = []
    sink.count_rows.return_value = 3

    with pytest.raises(DataValidationError, match="já há linhas gravadas"):
        run_race_pipeline(source, sink, 100, now, max_rejection_rate=0)

    sink.replace_session.assert_not_called()


def test_race_pipeline_stops_above_rejection_limit(source, payloads, sink, now):
    payloads["/laps"][0]["lap_duration"] = -1

    with pytest.raises(DataValidationError, match="Taxa de rejeição") as error:
        run_race_pipeline(source, sink, 100, now, max_rejection_rate=0.1)

    assert "run_id=" in error.value.__notes__[0]
    sink.replace_session.assert_not_called()


def test_race_pipeline_rejects_session_that_is_not_a_race(source, payloads, sink, now):
    payloads["/sessions"][0]["session_type"] = "Qualifying"
    payloads["/session_result"][0]["duration"] = [80.1, 79.5, 78.9]

    with pytest.raises(DataValidationError, match="não é do tipo corrida"):
        run_race_pipeline(source, sink, 100, now, max_rejection_rate=0)


class SeasonSource:
    """Lista várias sessões e devolve os dados da corrida para cada uma."""

    def __init__(self, payloads, sessions, broken=()):
        self.payloads = payloads
        self.sessions = sessions
        self.broken = broken

    def fetch(self, endpoint, params):
        if "year" in params:
            return self.sessions
        key = params["session_key"]
        if key in self.broken:
            raise IngestionError("falha simulada")
        if endpoint == "/sessions":
            return [row for row in self.sessions if row["session_key"] == key]
        return [{**row, "session_key": key} for row in self.payloads[endpoint]]


def test_season_pipeline_skips_unfinished_and_continues_after_failure(payloads, sink, now, caplog):
    base = payloads["/sessions"][0]
    sessions = [
        {**base, "session_key": 1},
        {**base, "session_key": 2},
        {**base, "session_key": 3, "is_cancelled": True},
        {**base, "session_key": 4, "date_end": "2024-12-01T00:00:00+00:00"},
        {**base, "session_key": 5},
    ]
    caplog.set_level("INFO")

    result = run_season_pipeline(
        SeasonSource(payloads, sessions, broken={1}), sink, 2024, now, max_rejection_rate=0
    )

    assert (result.loaded, result.failed) == ([2, 5], [1])
    ignored = [r.getMessage() for r in caplog.records if "ignorada" in r.getMessage()]
    assert [message[-1] for message in ignored] == ["3", "4"]


def test_season_pipeline_reports_load_failure(payloads, sink, now):
    sink.replace_session.side_effect = LoadError("disco cheio")
    source = SeasonSource(payloads, payloads["/sessions"])

    result = run_season_pipeline(source, sink, 2024, now, max_rejection_rate=0)

    assert (result.loaded, result.failed) == ([], [100])


def test_season_pipeline_fails_without_sessions(payloads, sink, now):
    with pytest.raises(DataValidationError):
        run_season_pipeline(SeasonSource(payloads, []), sink, 1999, now, max_rejection_rate=0)
