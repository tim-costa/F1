import pandas as pd
import pytest

from f1.dashboard import views

LABELS = {1: "VER", 2: "NOR"}


def make_laps(durations, **columns):
    size = len(durations)
    return pd.DataFrame(
        {
            "driver_number": [1] * size,
            "lap_number": range(1, size + 1),
            "lap_duration_ms": durations,
            "is_pit_out_lap": [False] * size,
            "is_pit_in_lap": [False] * size,
            **columns,
        }
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [(90_123, "1:30.123"), (59_999.6, "1:00.000"), (None, "-"), (float("nan"), "-")],
)
def test_format_lap_time(value, expected):
    assert views.format_lap_time(value) == expected


def test_session_label_uses_circuit_date():
    session = pd.Series(
        {
            "date_start": pd.Timestamp("2024-11-24T06:00:00Z"),
            "gmt_offset": "-08:00:00",
            "session_name": "Race",
            "country_name": "United States",
            "circuit_short_name": "Las Vegas",
        }
    )

    assert views.session_label(session) == "United States · Las Vegas (23/11/2024)"


def test_driver_labels_fall_back_to_number():
    results = pd.DataFrame({"driver_number": [1, 2], "name_acronym": ["VER", None]})

    assert views.driver_labels(results) == {1: "VER", 2: "2"}


def test_results_table_describes_gap():
    base = {
        "full_name": "Piloto",
        "team_name": "Equipe",
        "number_of_laps": 50,
        "points": 0.0,
        "dnf": False,
        "dns": False,
        "dsq": False,
        "gap_to_leader_ms": None,
        "laps_behind": None,
    }
    results = pd.DataFrame(
        [
            {**base, "position": 1, "gap_to_leader_ms": 0},
            {**base, "position": 2, "gap_to_leader_ms": 1500},
            {**base, "position": 3, "laps_behind": 1},
            {**base, "position": 4, "laps_behind": 2},
            {**base, "position": None, "dnf": True},
            {**base, "position": None},
        ]
    )

    gaps = views.results_table(results)["Diferença"].tolist()

    assert gaps == ["Vencedor", "+1.500 s", "+1 volta", "+2 voltas", "DNF", "-"]


def test_pace_hides_unrepresentative_laps():
    laps = make_laps(
        [90_000, 90_000, 90_000, 90_000, 90_000, 120_000, None],
        is_pit_in_lap=[False, False, True, False, False, False, False],
        is_pit_out_lap=[False, False, False, True, False, False, False],
    )

    clean = views.pace(laps, LABELS, only_clean=True)
    complete = views.pace(laps, LABELS, only_clean=False)

    assert clean.loc[clean["seconds"].notna(), "lap"].tolist() == [2, 5]
    assert complete["seconds"].notna().sum() == 6
    assert set(clean["driver"]) == {"VER"}


def test_fastest_lap_ignores_missing_times():
    assert views.fastest_lap(make_laps([None, 91_000, 90_000]))["lap_number"] == 3
    assert views.fastest_lap(make_laps([None])) is None


def test_strategy_converts_stints_to_intervals_and_drops_invalid():
    stints = pd.DataFrame(
        {
            "driver_number": [1, 1, 2],
            "stint_number": [1, 2, 1],
            "compound": ["SOFT", None, "HARD"],
            "lap_start": [1, 11, 5],
            "lap_end": [10, 20, 4],
            "tyre_age_at_start": [0, 3, 0],
        }
    )

    strategy = views.strategy(stints, LABELS)

    assert strategy["start"].tolist() == [0, 10]
    assert strategy["laps"].tolist() == [10, 10]
    assert strategy["compound"].tolist() == ["SOFT", "UNKNOWN"]


def test_assign_slots_keeps_color_of_remaining_drivers():
    first = views.assign_slots(["VER", "NOR", "LEC"], {})
    second = views.assign_slots(["NOR", "LEC"], first)
    third = views.assign_slots(["NOR", "LEC", "HAM"], second)

    assert first == {"VER": 0, "NOR": 1, "LEC": 2}
    assert second == {"NOR": 1, "LEC": 2}
    assert third == {"NOR": 1, "LEC": 2, "HAM": 0}
