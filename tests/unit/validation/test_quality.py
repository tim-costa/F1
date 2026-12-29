import pandas as pd
import pytest

from f1.exceptions import DataValidationError
from f1.transformations.laps import normalize_laps
from f1.transformations.results import normalize_results
from f1.validation.contracts import LAPS, PIT_STOPS, SESSION_RESULTS
from f1.validation.quality import QualityResult, check_quality, enforce_limits


def check_laps(rows):
    return check_quality(rows, normalize_laps(rows), LAPS)


@pytest.mark.parametrize(
    ("column", "value"),
    [
        pytest.param("driver_number", None, id="chave-nula"),
        pytest.param("lap_number", "abc", id="chave-invalida"),
        pytest.param("lap_duration", "abc", id="tempo-invalido"),
        pytest.param("lap_duration", -0.001, id="tempo-negativo"),
        pytest.param("date_start", "ontem", id="data-invalida"),
        pytest.param("is_pit_out_lap", "sim", id="booleano-invalido"),
    ],
)
def test_check_quality_rejects_invalid_row(raw, column, value):
    rows = raw["/laps"].astype("object")
    rows.loc[0, column] = value

    result = check_laps(rows)

    assert len(result.valid) == 3
    assert result.rejected.index.tolist() == [0]
    assert result.rejection_rate == pytest.approx(0.25)


@pytest.mark.parametrize("value", [None, 0])
def test_check_quality_accepts_missing_and_zero_times(raw, value):
    rows = raw["/laps"].astype("object")
    rows.loc[0, ["lap_duration", "duration_sector_1"]] = value

    result = check_laps(rows)

    assert result.rejected.empty
    assert len(result.valid) == 4


def test_check_quality_rejects_only_unknown_gap(raw):
    rows = raw["/session_result"]
    rows["gap_to_leader"] = pd.Series(["+2 LAPS", "???"], dtype="object")

    result = check_quality(rows, normalize_results(rows), SESSION_RESULTS)

    assert result.valid["laps_behind"].tolist() == [2]
    assert len(result.rejected) == 1


def test_check_quality_keeps_one_of_identical_duplicates(raw):
    rows = pd.concat([raw["/laps"], raw["/laps"].iloc[[0]]], ignore_index=True)

    result = check_laps(rows)

    assert (len(result.valid), len(result.rejected), result.duplicates) == (4, 0, 1)


def test_check_quality_rejects_every_conflicting_version(raw):
    conflicting = raw["/laps"].iloc[[0]].assign(lap_duration=1.0)
    rows = pd.concat([raw["/laps"], conflicting], ignore_index=True)

    result = check_laps(rows)

    assert (len(result.valid), len(result.rejected), result.duplicates) == (3, 2, 0)


def make_result(valid, rejected):
    return QualityResult(
        valid=pd.DataFrame({"x": range(valid)}),
        rejected=pd.DataFrame({"x": range(rejected)}),
        duplicates=0,
    )


def test_enforce_limits_accepts_rate_equal_to_limit():
    enforce_limits(make_result(3, 1), LAPS, max_rejection_rate=0.25)


def test_enforce_limits_rejects_rate_above_limit():
    with pytest.raises(DataValidationError, match="Taxa de rejeição de laps"):
        enforce_limits(make_result(3, 1), LAPS, max_rejection_rate=0.24)


def test_enforce_limits_requires_valid_rows_only_in_required_dataset():
    enforce_limits(make_result(0, 1), PIT_STOPS, max_rejection_rate=1)

    with pytest.raises(DataValidationError, match="Nenhum registro válido"):
        enforce_limits(make_result(0, 1), LAPS, max_rejection_rate=1)


def test_rejection_rate_of_empty_dataset_is_zero():
    assert make_result(0, 0).rejection_rate == 0
