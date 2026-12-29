"""Transformação das sessões."""

import pandas as pd

from f1.transformations.converters import to_boolean, to_integer, to_text, to_utc_timestamp


def normalize_sessions(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza tipos e textos das sessões."""
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "meeting_key": to_integer(raw["meeting_key"]),
            "session_name": to_text(raw["session_name"]),
            "session_type": to_text(raw["session_type"]),
            "year": to_integer(raw["year"]),
            "date_start": to_utc_timestamp(raw["date_start"]),
            "date_end": to_utc_timestamp(raw["date_end"]),
            "gmt_offset": to_text(raw["gmt_offset"]),
            "circuit_key": to_integer(raw["circuit_key"]),
            "circuit_short_name": to_text(raw["circuit_short_name"]),
            "country_name": to_text(raw["country_name"]),
            "location": to_text(raw["location"]),
            "is_cancelled": to_boolean(raw["is_cancelled"]),
        }
    )
