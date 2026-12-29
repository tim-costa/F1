import pandas as pd
import pytest

from f1.transformations.converters import (
    to_boolean,
    to_integer,
    to_milliseconds,
    to_number,
    to_text,
    to_utc_timestamp,
)


@pytest.mark.parametrize("invalid", ["abc", None, 1.5, float("inf"), [1, 2]])
def test_to_integer_turns_invalid_into_null(invalid):
    result = to_integer(pd.Series([invalid, 7], dtype="object"))

    assert result.isna().tolist() == [True, False]
    assert result[1] == 7


@pytest.mark.parametrize("invalid", ["abc", None, float("-inf"), [1.0]])
def test_to_number_turns_invalid_into_null(invalid):
    result = to_number(pd.Series([invalid, 1.5], dtype="object"))

    assert result.isna().tolist() == [True, False]


@pytest.mark.parametrize(
    ("seconds", "expected"), [(90.123, 90123), (0, 0), (-1.5, -1500), ("6397.418", 6397418)]
)
def test_to_milliseconds_rounds_to_integer(seconds, expected):
    result = to_milliseconds(pd.Series([seconds]))

    assert result.tolist() == [expected]
    assert result.dtype == "Int64"


def test_to_boolean_accepts_only_booleans():
    result = to_boolean(pd.Series([True, False, None, "sim", 1], dtype="object"))

    assert result.isna().tolist() == [False, False, True, True, True]
    assert result[:2].tolist() == [True, False]


def test_to_utc_timestamp_converts_offset_and_rejects_other_formats():
    result = to_utc_timestamp(pd.Series(["2024-05-05T20:00:00-04:00", "05/05/2024", None]))

    assert result[0] == pd.Timestamp("2024-05-06T00:00:00Z")
    assert result.isna().tolist() == [False, True, True]


def test_to_text_trims_and_turns_blank_into_null():
    result = to_text(pd.Series([" a ", "  ", None]))

    assert result[0] == "a"
    assert result.isna().tolist() == [False, True, True]
