import pandas as pd
import pytest

from f1.transformations.results import normalize_results


@pytest.mark.parametrize(
    ("gap", "expected_ms", "expected_laps"),
    [
        pytest.param(0, 0, None, id="lider"),
        pytest.param(1.234, 1234, None, id="segundos"),
        pytest.param("+1 LAP", None, 1, id="uma-volta"),
        pytest.param("+12 LAPS", None, 12, id="varias-voltas"),
        pytest.param(None, None, None, id="ausente"),
        pytest.param("DNF", None, None, id="texto-desconhecido"),
    ],
)
def test_normalize_results_splits_gap(raw, gap, expected_ms, expected_laps):
    rows = raw["/session_result"]
    rows["gap_to_leader"] = pd.Series([gap, 5.0], dtype="object")

    result = normalize_results(rows)

    first = result[["gap_to_leader_ms", "laps_behind"]].astype("object").iloc[0]
    assert [None if pd.isna(value) else value for value in first] == [expected_ms, expected_laps]


def test_normalize_results_does_not_change_input(raw):
    original = raw["/session_result"].copy(deep=True)

    result = normalize_results(raw["/session_result"])

    pd.testing.assert_frame_equal(raw["/session_result"], original)
    assert result["duration_ms"].tolist() == [180500, 180500]
