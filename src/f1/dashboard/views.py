"""Preparação dos dados para exibição, sem acesso a banco ou interface."""

from collections.abc import Mapping, Sequence

import pandas as pd

SLOW_LAP_RATIO = 1.07
NO_VALUE = "-"


def format_lap_time(milliseconds: float | None) -> str:
    """Formata uma duração como ``m:ss.mmm``."""
    if milliseconds is None or pd.isna(milliseconds):
        return NO_VALUE
    minutes, rest = divmod(round(milliseconds), 60_000)
    return f"{minutes}:{rest // 1000:02d}.{rest % 1000:03d}"


def session_label(session: pd.Series) -> str:
    """Descreve a sessão com a data local do circuito."""
    local = pd.Timestamp(session["date_start"]).tz_convert("UTC")
    if pd.notna(session["gmt_offset"]):
        local += pd.Timedelta(session["gmt_offset"])
    kind = "" if session["session_name"] == "Race" else f" · {session['session_name']}"
    place = f"{session['country_name']} · {session['circuit_short_name']}"
    return f"{place}{kind} ({local:%d/%m/%Y})"


def driver_labels(results: pd.DataFrame) -> dict[int, str]:
    """Associa o número do piloto à sigla, ou ao próprio número se ela faltar."""
    return {
        int(number): str(number) if pd.isna(acronym) else str(acronym)
        for number, acronym in zip(results["driver_number"], results["name_acronym"], strict=True)
    }


def results_table(results: pd.DataFrame) -> pd.DataFrame:
    """Tabela de classificação pronta para exibição."""
    return pd.DataFrame(
        {
            "Pos.": results["position"].astype("Int64"),
            "Piloto": results["full_name"],
            "Equipe": results["team_name"],
            "Voltas": results["number_of_laps"].astype("Int64"),
            "Diferença": [_gap_text(row) for _, row in results.iterrows()],
            "Pontos": results["points"],
        }
    )


def _gap_text(row: pd.Series) -> str:
    for column, text in (("dsq", "DSQ"), ("dns", "DNS"), ("dnf", "DNF")):
        if pd.notna(row[column]) and row[column]:
            return text
    if row["position"] == 1:
        return "Vencedor"
    if pd.notna(row["laps_behind"]):
        laps = int(row["laps_behind"])
        return f"+{laps} volta{'s' if laps > 1 else ''}"
    if pd.notna(row["gap_to_leader_ms"]):
        return f"+{row['gap_to_leader_ms'] / 1000:.3f} s"
    return NO_VALUE


def pace(laps: pd.DataFrame, labels: Mapping[int, str], *, only_clean: bool) -> pd.DataFrame:
    """Tempos de volta em segundos.

    Com ``only_clean``, a primeira volta, as de entrada e saída dos boxes e as
    mais lentas que 107% da mediana ficam nulas, o que interrompe a linha do
    gráfico em vez de ligar pontos distantes.
    """
    durations = laps["lap_duration_ms"].astype("Float64")
    if only_clean:
        in_race = (
            (laps["lap_number"] > 1)
            & ~laps["is_pit_out_lap"].astype(bool)
            & ~laps["is_pit_in_lap"].astype(bool)
        )
        limit = durations[in_race].median() * SLOW_LAP_RATIO
        within_limit = (durations <= limit).fillna(value=False).astype(bool)
        durations = durations.where(in_race & within_limit)
    return pd.DataFrame(
        {
            "driver": laps["driver_number"].map(labels),
            "lap": laps["lap_number"],
            "seconds": (durations / 1000).astype("float64"),
            "time": [format_lap_time(value) for value in durations],
        }
    )


def fastest_lap(laps: pd.DataFrame) -> pd.Series | None:
    """Volta mais rápida da sessão, ou ``None`` se não houver tempos."""
    timed = laps.dropna(subset=["lap_duration_ms"])
    return None if timed.empty else timed.sort_values("lap_duration_ms", kind="stable").iloc[0]


def strategy(stints: pd.DataFrame, labels: Mapping[int, str]) -> pd.DataFrame:
    """Stints como intervalos de voltas, em que o início é a volta anterior."""
    valid = stints.dropna(subset=["lap_start", "lap_end"])
    valid = valid[valid["lap_end"] >= valid["lap_start"]]
    return pd.DataFrame(
        {
            "driver": valid["driver_number"].map(labels),
            "stint": valid["stint_number"],
            "compound": valid["compound"].fillna("UNKNOWN"),
            "start": valid["lap_start"] - 1,
            "first_lap": valid["lap_start"],
            "last_lap": valid["lap_end"],
            "laps": valid["lap_end"] - valid["lap_start"] + 1,
            "tyre_age": valid["tyre_age_at_start"],
        }
    )


def pit_table(pit_stops: pd.DataFrame, labels: Mapping[int, str]) -> pd.DataFrame:
    """Tabela de pit stops com os tempos em segundos."""
    return pd.DataFrame(
        {
            "Volta": pit_stops["lap_number"],
            "Piloto": pit_stops["driver_number"].map(labels),
            "Pit lane (s)": pit_stops["lane_duration_ms"] / 1000,
            "Parado (s)": pit_stops["stop_duration_ms"] / 1000,
        }
    )


def assign_slots(selected: Sequence[str], previous: Mapping[str, int]) -> dict[str, int]:
    """Atribui uma posição da paleta a cada piloto, sem mudar a dos que permanecem."""
    slots = {driver: previous[driver] for driver in selected if driver in previous}
    for driver in selected:
        if driver not in slots:
            used = set(slots.values())
            slots[driver] = next(slot for slot in range(len(selected)) if slot not in used)
    return slots
