import duckdb
import pandas as pd
import pytest

from f1.connectors.schema import CREATE_TABLES
from f1.connectors.warehouse import RaceWarehouse
from f1.exceptions import LoadError
from f1.pipelines.race import run_race_pipeline

pytestmark = pytest.mark.integration


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "novo" / "f1.duckdb"


def load(source, database_path, now):
    with RaceWarehouse(database_path) as warehouse:
        return run_race_pipeline(source, warehouse, 100, now, max_rejection_rate=0)


def read(database_path, table):
    with duckdb.connect(str(database_path), read_only=True) as connection:
        return connection.table(table).df()


def test_reload_replaces_rows_without_duplicating(source, payloads, database_path, now):
    load(source, database_path, now)
    payloads["/pit"][0]["stop_duration"] = 2.4
    second = load(source, database_path, now)

    counts = {table: len(read(database_path, table)) for table in CREATE_TABLES}
    assert counts == {
        "sessions": 1,
        "drivers": 2,
        "session_results": 2,
        "laps": 4,
        "stints": 2,
        "pit_stops": 1,
    }
    pit_stops = read(database_path, "pit_stops")
    assert pit_stops["stop_duration_ms"].tolist() == [2400]
    assert pit_stops["run_id"].tolist() == [second.run_id]


def test_values_and_nulls_are_stored_by_column_name(source, database_path, now):
    load(source, database_path, now)

    results = read(database_path, "session_results").sort_values("driver_number")
    assert results["gap_to_leader_ms"].isna().tolist() == [False, True]
    assert results["laps_behind"].isna().tolist() == [True, False]
    laps = read(database_path, "laps")
    assert set(laps["lap_duration_ms"]) == {90123}
    assert laps["st_speed"].isna().all()
    assert set(laps["loaded_at"]) == {pd.Timestamp(now)}


def test_reload_keeps_other_sessions(source, database_path, now):
    load(source, database_path, now)
    with RaceWarehouse(database_path) as warehouse:
        other = pd.DataFrame(
            {"session_key": [200], "driver_number": [1], "run_id": ["x"], "loaded_at": [now]}
        )
        warehouse.replace_session(200, {"drivers": other})
    load(source, database_path, now)

    assert sorted(read(database_path, "drivers")["session_key"]) == [100, 100, 200]


def test_failure_in_last_table_rolls_back_everything(source, database_path, now):
    first = load(source, database_path, now)
    drivers = read(database_path, "drivers").assign(run_id="nova")
    invalid = pd.concat([read(database_path, "pit_stops")] * 2)

    with RaceWarehouse(database_path) as warehouse:
        with pytest.raises(LoadError, match="100"):
            warehouse.replace_session(100, {"drivers": drivers, "pit_stops": invalid})
        assert warehouse.count_rows("pit_stops", 100) == 1

    assert set(read(database_path, "drivers")["run_id"]) == {first.run_id}


def test_count_rows_is_zero_for_unknown_session(database_path):
    with RaceWarehouse(database_path) as warehouse:
        assert warehouse.count_rows("laps", 999) == 0


def test_unreadable_database_raises_load_error(tmp_path):
    path = tmp_path / "invalido.duckdb"
    path.write_text("isto não é um banco" * 1000, encoding="utf-8")

    with pytest.raises(LoadError, match="Falha ao abrir"):
        RaceWarehouse(path)
