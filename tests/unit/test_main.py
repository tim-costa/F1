from unittest.mock import create_autospec

import pytest

from f1 import main as cli
from f1.config.settings import Settings
from f1.exceptions import IngestionError
from f1.pipelines.race import SeasonResult, run_race_pipeline, run_season_pipeline


@pytest.fixture
def pipelines(monkeypatch):
    race = create_autospec(run_race_pipeline)
    season = create_autospec(run_season_pipeline)
    monkeypatch.setattr(cli, "run_race_pipeline", race)
    monkeypatch.setattr(cli, "run_season_pipeline", season)
    monkeypatch.setattr(cli, "RaceWarehouse", create_autospec(cli.RaceWarehouse))
    monkeypatch.setattr(cli, "get_settings", lambda: Settings(_env_file=None))
    return race, season


def test_main_runs_single_session(pipelines):
    race, season = pipelines

    assert cli.main(["--session-key", "9165"]) == 0

    assert race.call_args.args[2] == 9165
    season.assert_not_called()


@pytest.mark.parametrize(("failed", "exit_code"), [([], 0), ([2], 1)])
def test_main_exit_code_reflects_season_failures(pipelines, failed, exit_code):
    race, season = pipelines
    season.return_value = SeasonResult(loaded=[1], failed=failed)

    assert cli.main(["--year", "2024"]) == exit_code

    assert season.call_args.args[2] == 2024
    race.assert_not_called()


def test_main_returns_error_and_logs_failure(pipelines, caplog):
    pipelines[0].side_effect = IngestionError("API fora do ar")

    assert cli.main(["--session-key", "1"]) == 1

    assert "Pipeline falhou" in caplog.text


@pytest.mark.parametrize("argv", [[], ["--year", "2024", "--session-key", "1"]])
def test_main_requires_exactly_one_target(argv):
    with pytest.raises(SystemExit) as error:
        cli.main(argv)

    assert error.value.code == 2
