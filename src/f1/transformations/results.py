"""Transformação dos resultados."""

import pandas as pd

from f1.transformations.converters import to_boolean, to_integer, to_milliseconds, to_number

LAPS_BEHIND_PATTERN = r"^\s*\+(\d+) LAPS?\s*$"


def normalize_results(raw: pd.DataFrame) -> pd.DataFrame:
    """Padroniza os resultados de uma corrida.

    A origem usa ``gap_to_leader`` para duas grandezas: segundos ou voltas de
    atraso (``+N LAP(S)``). Cada uma vai para sua própria coluna.
    """
    gap = raw["gap_to_leader"]
    return pd.DataFrame(
        {
            "session_key": to_integer(raw["session_key"]),
            "driver_number": to_integer(raw["driver_number"]),
            "position": to_integer(raw["position"]),
            "number_of_laps": to_integer(raw["number_of_laps"]),
            "points": to_number(raw["points"]),
            "dnf": to_boolean(raw["dnf"]),
            "dns": to_boolean(raw["dns"]),
            "dsq": to_boolean(raw["dsq"]),
            "duration_ms": to_milliseconds(raw["duration"]),
            "gap_to_leader_ms": to_milliseconds(gap),
            "laps_behind": _extract_laps_behind(gap),
        }
    )


def _extract_laps_behind(gap: pd.Series) -> pd.Series:
    laps = gap.astype("string").str.extract(LAPS_BEHIND_PATTERN, expand=False)
    return to_integer(laps)
