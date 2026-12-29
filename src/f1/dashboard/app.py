"""Página do dashboard. Execute com ``poetry run task dashboard``."""

from pathlib import Path

import pandas as pd
import streamlit as st

from f1.config.settings import get_settings
from f1.connectors.race_reader import RaceReader
from f1.dashboard import charts, views
from f1.exceptions import LoadError

DEFAULT_DRIVERS = 3
LOAD_HINT = "poetry run f1 --year 2024"


@st.cache_data(show_spinner=False)
def _read(path: str, modified_ns: int, query: str, *parameters: int) -> pd.DataFrame:
    """Executa uma consulta. ``modified_ns`` renova o cache após uma nova carga."""
    del modified_ns
    result: pd.DataFrame = getattr(RaceReader(Path(path)), query)(*parameters)
    return result


def _load(query: str, *parameters: int) -> pd.DataFrame:
    path = get_settings().database_path
    return _read(str(path), path.stat().st_mtime_ns, query, *parameters)


def main() -> None:
    """Monta a página."""
    st.set_page_config(page_title="F1 · Corridas", page_icon="🏁", layout="wide")
    st.title("Corridas de Fórmula 1")
    path = get_settings().database_path
    if not path.exists():
        st.info(f"O banco `{path}` ainda não existe. Carregue as corridas com:")
        st.code(LOAD_HINT, language="bash")
        return
    try:
        _render_page()
    except LoadError as error:
        st.error(f"{error}. Se houver uma carga em andamento, espere ela terminar.")
        st.button("Tentar de novo")


def _render_page() -> None:
    sessions = _load("sessions")
    if sessions.empty:
        st.info("Nenhuma corrida carregada. Carregue com:")
        st.code(LOAD_HINT, language="bash")
        return

    year_column, session_column = st.columns([1, 4])
    years = sorted({int(year) for year in sessions["year"].dropna()}, reverse=True)
    year = year_column.selectbox("Ano", years)
    of_year = sessions[sessions["year"] == year]
    names = {int(row["session_key"]): views.session_label(row) for _, row in of_year.iterrows()}
    session_key = session_column.selectbox("Corrida", list(names), format_func=names.__getitem__)

    theme = charts.DARK if st.context.theme.type == "dark" else charts.LIGHT
    race_tab, season_tab = st.tabs(["Corrida", f"Temporada {year}"])
    with race_tab:
        _render_race(session_key, theme)
    with season_tab:
        _render_season(year, len(of_year), theme)


def _render_race(session_key: int, theme: charts.Theme) -> None:
    results = _load("results", session_key)
    laps = _load("laps", session_key)
    pit_stops = _load("pit_stops", session_key)
    labels = views.driver_labels(results)

    _render_summary(results, laps, pit_stops, labels)
    _render_pace(session_key, laps, labels, theme)
    _render_strategy(_load("stints", session_key), labels, theme)

    results_column, pits_column = st.columns([3, 2])
    with results_column:
        st.subheader("Resultado")
        st.dataframe(views.results_table(results), hide_index=True, width="stretch")
    with pits_column:
        st.subheader("Pit stops")
        if pit_stops.empty:
            st.caption("Sem pit stops registrados.")
        else:
            st.dataframe(
                views.pit_table(pit_stops, labels),
                hide_index=True,
                width="stretch",
                column_config={
                    name: st.column_config.NumberColumn(format="%.1f")
                    for name in ("Pit lane (s)", "Parado (s)")
                },
            )


def _render_summary(
    results: pd.DataFrame, laps: pd.DataFrame, pit_stops: pd.DataFrame, labels: dict[int, str]
) -> None:
    winner, fastest, stops, retired = st.columns(4)
    first = results[results["position"] == 1]
    winner.metric("Vencedor", views.NO_VALUE if first.empty else first["full_name"].iloc[0])
    lap = views.fastest_lap(laps)
    if lap is None:
        fastest.metric("Volta mais rápida", views.NO_VALUE)
    else:
        time = views.format_lap_time(lap["lap_duration_ms"])
        fastest.metric(
            f"Volta mais rápida · {labels.get(int(lap['driver_number']), '?')}, "
            f"volta {int(lap['lap_number'])}",
            time,
        )
    stops.metric("Pit stops", len(pit_stops))
    retired.metric("Abandonos", int(results["dnf"].eq(other=True).sum()))


def _render_pace(
    session_key: int, laps: pd.DataFrame, labels: dict[int, str], theme: charts.Theme
) -> None:
    st.subheader("Ritmo")
    names = list(labels.values())
    drivers_column, clean_column = st.columns([4, 1], vertical_alignment="bottom")
    selected = drivers_column.multiselect(
        f"Pilotos (até {charts.MAX_DRIVERS})",
        names,
        default=names[:DEFAULT_DRIVERS],
        max_selections=charts.MAX_DRIVERS,
        key=f"drivers-{session_key}",
    )
    only_clean = clean_column.toggle(
        "Só voltas de ritmo",
        value=True,
        help="Oculta a primeira volta, as de entrada e saída dos boxes e as mais lentas que "
        "107% da mediana da corrida, como as de safety car.",
    )
    if not selected:
        st.caption("Escolha ao menos um piloto.")
        return
    slots_key = f"slots-{session_key}"
    slots = views.assign_slots(selected, st.session_state.get(slots_key, {}))
    st.session_state[slots_key] = slots

    pace = views.pace(laps, labels, only_clean=only_clean)
    pace = pace[pace["driver"].isin(selected)]
    st.altair_chart(charts.pace_chart(pace, slots, theme), width="stretch")
    with st.expander("Ver tempos em tabela"):
        table = pace.pivot_table(index="lap", columns="driver", values="time", aggfunc="first")
        st.dataframe(table.rename_axis("Volta"), width="stretch")


def _render_strategy(stints: pd.DataFrame, labels: dict[int, str], theme: charts.Theme) -> None:
    st.subheader("Estratégia de pneus")
    strategy = views.strategy(stints, labels)
    if strategy.empty:
        st.caption("Sem stints registrados.")
        return
    st.altair_chart(charts.strategy_chart(strategy, list(labels.values()), theme), width="stretch")
    with st.expander("Ver stints em tabela"):
        table = strategy[["driver", "stint", "compound", "first_lap", "last_lap", "tyre_age"]]
        table = table.assign(compound=table["compound"].replace(charts.COMPOUND_NAMES))
        table.columns = ["Piloto", "Stint", "Composto", "Da volta", "Até a volta", "Idade do pneu"]
        st.dataframe(table, hide_index=True, width="stretch")


def _render_season(year: int, session_count: int, theme: charts.Theme) -> None:
    st.subheader("Pontos por piloto")
    st.caption(f"Soma das {session_count} sessões de {year} carregadas no banco, com sprints.")
    points = _load("season_points", year)
    st.altair_chart(charts.points_chart(points, theme), width="stretch")


if __name__ == "__main__":
    main()
