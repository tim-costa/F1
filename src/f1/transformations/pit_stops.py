"""Transformação dos pit stops."""

import pandas as pd

from f1.transformations.converters import to_integer, to_milliseconds, to_utc_timestamp


def normalize_pit_stops(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza as passagens pelo pit lane, com tempos em milissegundos."""
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "driver_number": to_integer(raw["driver_number"]),
            "lap_number": to_integer(raw["lap_number"]),
            "recorded_at": to_utc_timestamp(raw["date"]),
            "lane_duration_ms": to_milliseconds(raw["lane_duration"]),
            "stop_duration_ms": to_milliseconds(raw["stop_duration"]),
        }
    )
