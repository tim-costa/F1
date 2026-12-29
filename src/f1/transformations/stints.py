"""Transformação dos stints."""

import pandas as pd

from f1.transformations.converters import to_integer, to_text


def normalize_stints(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza os stints, com o composto do pneu em maiúsculas."""
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "driver_number": to_integer(raw["driver_number"]),
            "stint_number": to_integer(raw["stint_number"]),
            "compound": to_text(raw["compound"]).str.upper(),
            "lap_start": to_integer(raw["lap_start"]),
            "lap_end": to_integer(raw["lap_end"]),
            "tyre_age_at_start": to_integer(raw["tyre_age_at_start"]),
        }
    )
