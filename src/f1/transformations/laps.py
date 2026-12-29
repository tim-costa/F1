"""Transformação das voltas."""

import pandas as pd

from f1.transformations.converters import (
    to_boolean,
    to_integer,
    to_milliseconds,
    to_utc_timestamp,
)


def normalize_laps(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza as voltas, com tempos em milissegundos."""
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "driver_number": to_integer(raw["driver_number"]),
            "lap_number": to_integer(raw["lap_number"]),
            "date_start": to_utc_timestamp(raw["date_start"]),
            "lap_duration_ms": to_milliseconds(raw["lap_duration"]),
            "sector_1_ms": to_milliseconds(raw["duration_sector_1"]),
            "sector_2_ms": to_milliseconds(raw["duration_sector_2"]),
            "sector_3_ms": to_milliseconds(raw["duration_sector_3"]),
            "i1_speed": to_integer(raw["i1_speed"]),
            "i2_speed": to_integer(raw["i2_speed"]),
            "st_speed": to_integer(raw["st_speed"]),
            "is_pit_out_lap": to_boolean(raw["is_pit_out_lap"]),
        }
    )
