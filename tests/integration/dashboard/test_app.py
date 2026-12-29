import pytest
from streamlit.testing.v1 import AppTest

from f1.config.settings import get_settings
from f1.connectors.race_reader import RaceReader
from f1.connectors.warehouse import RaceWarehouse
from f1.dashboard import app
from f1.exceptions import LoadError
from f1.pipelines.race import run_race_pipeline

pytestmark = pytest.mark.integration


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    path = tmp_path / "f1.duckdb"
    monkeypatch.setenv("F1_DATABASE_PATH", str(path))
    get_settings.cache_clear()
    yield path
    get_settings.cache_clear()


def run_app():
    return AppTest.from_file(app.__file__, default_timeout=30).run()


def test_page_shows_loaded_race(source, database_path, now):
    with RaceWarehouse(database_path) as warehouse:
        run_race_pipeline(source, warehouse, 100, now, max_rejection_rate=0)

    page = run_app()

    assert not page.exception
    assert [error.value for error in page.error] == []
    assert [metric.value for metric in page.metric] == ["Piloto 1", "1:30.123", "1", "0"]
    assert page.multiselect[0].value == ["P1", "P2"]


def test_page_explains_how_to_load_when_there_is_no_data(database_path):
    assert "ainda não existe" in run_app().info[0].value

    with RaceWarehouse(database_path):
        pass
    assert "Nenhuma corrida" in run_app().info[0].value


def test_page_reports_unreadable_database(database_path):
    database_path.write_text("isto não é um banco" * 1000, encoding="utf-8")

    page = run_app()

    assert not page.exception
    assert "Falha ao ler" in page.error[0].value


def test_reader_sums_points_of_the_year(source, database_path, now):
    with RaceWarehouse(database_path) as warehouse:
        run_race_pipeline(source, warehouse, 100, now, max_rejection_rate=0)

    assert RaceReader(database_path).season_points(2024)["points"].tolist() == [25.0, 25.0]
    assert RaceReader(database_path).season_points(2023).empty


def test_season_points_join_driver_who_changed_number(source, payloads, database_path, now):
    for driver in payloads["/drivers"]:
        driver["full_name"] = "Mesmo piloto"
    with RaceWarehouse(database_path) as warehouse:
        run_race_pipeline(source, warehouse, 100, now, max_rejection_rate=0)

    assert RaceReader(database_path).season_points(2024)["points"].tolist() == [50.0]


def test_reader_does_not_create_missing_database(database_path):
    with pytest.raises(LoadError):
        RaceReader(database_path).sessions()

    assert not database_path.exists()
