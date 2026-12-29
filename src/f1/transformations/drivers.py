"""Transformação dos pilotos."""

import pandas as pd

from f1.transformations.converters import to_integer, to_text


def normalize_drivers(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza tipos e textos dos pilotos de uma sessão."""
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "driver_number": to_integer(raw["driver_number"]),
            "full_name": to_text(raw["full_name"]),
            "name_acronym": to_text(raw["name_acronym"]),
            "team_name": to_text(raw["team_name"]),
            "team_colour": to_text(raw["team_colour"]),
        }
    )
