"""Gráficos do dashboard."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import altair as alt
import pandas as pd

ROW_HEIGHT = 28
MIN_LAPS_FOR_LABEL = 4
MINUTES_AXIS = "floor(datum.value / 60) + ':' + format(datum.value % 60, '04.1f')"


@dataclass(frozen=True)
class Theme:
    """Cores para um fundo claro ou escuro."""

    series: tuple[str, ...]
    surface: str
    text: str
    muted: str
    compounds: Mapping[str, str]


# A ordem das séries mantém cores vizinhas distinguíveis por daltônicos.
LIGHT = Theme(
    series=("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"),
    surface="#ffffff",
    text="#191919",
    muted="#666666",
    compounds={
        "SOFT": "#ec4647",
        "MEDIUM": "#f2a600",
        "HARD": "#b8b8b8",
        "INTERMEDIATE": "#008a17",
        "WET": "#257de0",
        "UNKNOWN": "#666666",
    },
)
DARK = Theme(
    series=("#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b"),
    surface="#171614",
    text="#efefef",
    muted="#9c9c9c",
    compounds={
        "SOFT": "#eb6263",
        "MEDIUM": "#d28e05",
        "HARD": "#e0e0e0",
        "INTERMEDIATE": "#0aac23",
        "WET": "#338ced",
        "UNKNOWN": "#777777",
    },
)
COMPOUND_NAMES = {
    "SOFT": "Macio",
    "MEDIUM": "Médio",
    "HARD": "Duro",
    "INTERMEDIATE": "Intermediário",
    "WET": "Chuva",
    "UNKNOWN": "Desconhecido",
}
DARK_LABEL_COMPOUNDS = ("MEDIUM", "HARD")
MAX_DRIVERS = len(LIGHT.series)


def pace_chart(
    pace: pd.DataFrame, slots: Mapping[str, int], theme: Theme
) -> alt.LayerChart | alt.FacetChart:
    """Tempo de volta por piloto, com os valores da volta sob o cursor."""
    drivers = list(slots)
    color = alt.Color(
        "driver:N",
        title=None,
        scale=alt.Scale(domain=drivers, range=[theme.series[slots[name]] for name in drivers]),
        legend=alt.Legend(orient="top"),
    )
    x = alt.X("lap:Q", title="Volta", axis=alt.Axis(grid=False, tickMinStep=1))
    y = alt.Y(
        "seconds:Q",
        title="Tempo de volta",
        scale=alt.Scale(zero=False),
        axis=alt.Axis(labelExpr=MINUTES_AXIS),
    )
    base = alt.Chart(pace)
    lines = base.mark_line(strokeWidth=2).encode(x=x, y=y, color=color)
    points = base.mark_circle(size=22, opacity=1).encode(x=x, y=y, color=color)

    by_lap = pace.pivot_table(index="lap", columns="driver", values="time", aggfunc="first")
    hover = alt.selection_point(
        fields=["lap"], nearest=True, on="pointerover", clear="pointerout", empty=False
    )
    crosshair = (
        alt.Chart(by_lap.reset_index())
        .mark_rule(color=theme.muted, strokeWidth=1)
        .encode(
            x=x,
            opacity=alt.condition(hover, alt.value(1), alt.value(0)),
            tooltip=[
                alt.Tooltip("lap:Q", title="Volta"),
                *(alt.Tooltip(f"{name}:N") for name in drivers if name in by_lap),
            ],
        )
        .add_params(hover)
    )
    return alt.layer(lines, points, crosshair).properties(height=420)


def strategy_chart(
    strategy: pd.DataFrame, order: Sequence[str], theme: Theme
) -> alt.LayerChart | alt.FacetChart:
    """Stints por piloto, em ordem de chegada, coloridos pelo composto."""
    data = strategy.assign(
        name=strategy["compound"].map(COMPOUND_NAMES).fillna(strategy["compound"]),
        letter=strategy["compound"].str[0].where(strategy["laps"] >= MIN_LAPS_FOR_LABEL, ""),
        middle=(strategy["start"] + strategy["last_lap"]) / 2,
        dark_label=strategy["compound"].isin(DARK_LABEL_COMPOUNDS),
    )
    present = [compound for compound in COMPOUND_NAMES if compound in set(data["compound"])]
    y = alt.Y(
        "driver:N",
        title=None,
        sort=list(order),
        axis=alt.Axis(labelOverlap=False, labelFlush=False, labelBound=False),
    )
    base = alt.Chart(data).encode(y=y)
    bars = base.mark_bar(cornerRadius=4, stroke=theme.surface, strokeWidth=2).encode(
        x=alt.X("start:Q", title="Volta", axis=alt.Axis(grid=False)),
        x2="last_lap:Q",
        color=alt.Color(
            "name:N",
            title=None,
            scale=alt.Scale(
                domain=[COMPOUND_NAMES[compound] for compound in present],
                range=[theme.compounds[compound] for compound in present],
            ),
            legend=alt.Legend(orient="top"),
        ),
        tooltip=[
            alt.Tooltip("driver:N", title="Piloto"),
            alt.Tooltip("name:N", title="Composto"),
            alt.Tooltip("first_lap:Q", title="Da volta"),
            alt.Tooltip("last_lap:Q", title="Até a volta"),
            alt.Tooltip("laps:Q", title="Voltas no stint"),
            alt.Tooltip("tyre_age:Q", title="Idade inicial do pneu"),
        ],
    )
    letters = base.mark_text(fontSize=11, fontWeight="bold").encode(
        x="middle:Q",
        text="letter:N",
        color=alt.condition("datum.dark_label", alt.value("#0b0b0b"), alt.value("#ffffff")),
        tooltip=alt.value(None),
    )
    height = ROW_HEIGHT * data["driver"].nunique()
    return alt.layer(bars, letters).properties(height=height)


def points_chart(points: pd.DataFrame, theme: Theme) -> alt.LayerChart | alt.FacetChart:
    """Pontos por piloto, do maior para o menor."""
    base = alt.Chart(points).encode(
        y=alt.Y(
            "full_name:N",
            title=None,
            sort=list(points["full_name"]),
            axis=alt.Axis(labelOverlap=False, labelLimit=200),
        ),
        x=alt.X("points:Q", title="Pontos"),
        tooltip=[
            alt.Tooltip("full_name:N", title="Piloto"),
            alt.Tooltip("team_name:N", title="Equipe"),
            alt.Tooltip("points:Q", title="Pontos"),
        ],
    )
    bars = base.mark_bar(color=theme.series[0], cornerRadiusEnd=4, size=14)
    values = base.mark_text(align="left", dx=5, color=theme.text).encode(text="points:Q")
    return alt.layer(bars, values).properties(height=ROW_HEIGHT * len(points))
