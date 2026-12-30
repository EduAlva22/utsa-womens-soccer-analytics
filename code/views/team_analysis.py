import streamlit as st
import pandas as pd
import altair as alt

from streamlit_option_menu import option_menu

from components.cards import (
    render_kpi_group,
    render_stat_bar
)

from components.panels import (
    render_panel,
    render_panel_row
)

from components.charts import apply_chart_style
from components.tables import render_table
from components.filters import render_season_filter

from utils.formatters import format_value
from services.analytics_service import get_team_analysis


COMPARISON_FIELDS = [
    ("Goals", "goals_for", "goals_against"),
    ("Shots", "shots", "opponent_shots"),
    ("Shots on Target", "shots_on_goal", "opponent_shots_on_goal"),
    ("Corners", "corners", "opponent_corners"),
    ("Saves", "saves", "opponent_saves"),
    ("Fouls", "fouls", "opponent_fouls"),
    ("Yellow Cards", "yellow_cards", "opponent_yellow_cards"),
    ("Red Cards", "red_cards", "opponent_red_cards")
]


# =====================================
# PAGE CONTROLLER
# =====================================

def render_team_analysis():

    year, scope = render_team_filters()

    data = get_team_analysis(year, scope)

    if data.empty:
        st.info("No statistics available.")
        return

    row = data.iloc[0]
    matches = int(row["matches_played"])

    if matches == 0:
        st.info("No matches for the selected filters.")
        return

    render_team_kpis(row, matches)

    with render_panel_row(
        "team_attacking_row"
    ) as (left, right):

        with left:
            render_attacking_performance(row, matches)

        with right:
            render_shooting_efficiency(row)

    with render_panel_row(
        "team_defensive_row"
    ) as (left, right):

        with left:
            render_defensive_performance(row, matches)

        with right:
            render_discipline(row)

    render_team_statistics(row)


# =====================================
# PAGE FILTERS
# =====================================

def render_team_filters():

    title_col, filter_col = st.columns(
        [4, 1],
        vertical_alignment="center"
    )

    with title_col:
        st.subheader("Team Analysis")

    with filter_col:

        year = render_season_filter(
            key="team_season",
            collapsed=True
        )

    scope = option_menu(
        menu_title=None,
        options=[
            "All matches",
            "Conference",
            "Non-Conference",
            "Postseason"
        ],
        icons=[
            "layers",
            "trophy",
            "shield",
            "award"
        ],
        orientation="horizontal",
        key="team_scope_navigation",
        styles={
            "container": {
                "background-color": "#142132",
                "padding": "4px",
                "border": "1px solid #29384A",
                "border-radius": "12px"
            },
            "nav-link": {
                "font-size": "14px",
                "color": "#F5F7FA",
                "margin": "0px",
                "padding": "12px 8px",
                "--hover-color": "#1C2D42"
            },
            "nav-link-selected": {
                "background-color": "#0C2340",
                "color": "#F15A22",
                "font-weight": "700",
                "box-shadow": "inset 0 -3px 0 #F15A22"
            }
        }
    )

    return year, scope


# =====================================
# GENERAL STATISTICS
# =====================================

def render_team_kpis(row, matches):

    render_kpi_group([
        ("Played", matches),

        (
            "Shots / Match",
            format_value(row["shots_per_match"], 2)
        ),

        (
            "SOT / Match",
            format_value(row["shots_on_goal"] / matches, 2)
        ),

        (
            "Goals / Match",
            format_value(row["goals_for"] / matches, 2),
            "orange"
        ),

        (
            "Clean Sheets",
            int(row["clean_sheets"]),
            "success"
        ),

        (
            "GA / Match",
            format_value(row["goals_conceded_per_match"], 2)
        )
    ])


# =====================================
# ATTACKING PERFORMANCE
# =====================================

def render_attacking_performance(row, matches):

    with render_panel(
        "Attacking Performance",
        subtitle="Average per match · UTSA vs. opponents",
        size="large",
        key="team_attacking"
    ):

        fields = [
            ("Shots", "shots", "opponent_shots"),

            (
                "Shots on Target",
                "shots_on_goal",
                "opponent_shots_on_goal"
            ),

            ("Goals", "goals_for", "goals_against"),

            ("Corners", "corners", "opponent_corners")
        ]

        records = [
            {
                "Statistic": label,
                "Team": team,
                "Average": row[field] / matches
            }
            for label, utsa, opponent in fields
            for team, field in [
                ("UTSA", utsa),
                ("Opponents", opponent)
            ]
        ]

        data = pd.DataFrame(records)

        base = alt.Chart(data).encode(

            y=alt.Y(
                "Statistic:N",
                title=None,
                sort=[field[0] for field in fields],
                axis=alt.Axis(labelLimit=150),
                scale=alt.Scale(
                    paddingInner=0.30
                )
            ),

            yOffset=alt.YOffset(
                "Team:N",
                sort=["UTSA", "Opponents"]
            ),

            x=alt.X(
                "Average:Q",
                title="Average per match",
                scale=alt.Scale(
                    domainMin=0,
                    domainMax=float(data["Average"].max()) * 1.18
                ),
                axis=alt.Axis(tickCount=6)
            )
        )

        bars = base.mark_bar(
            cornerRadiusEnd=4,
            size=22
        ).encode(

            color=alt.Color(
                "Team:N",
                scale=alt.Scale(
                    domain=["UTSA", "Opponents"],
                    range=["#F15A22", "#527BAF"]
                ),
                legend=alt.Legend(
                    title=None,
                    orient="bottom"
                )
            ),

            tooltip=[
                alt.Tooltip("Statistic:N"),
                alt.Tooltip("Team:N"),
                alt.Tooltip(
                    "Average:Q",
                    title="Per match",
                    format=".2f"
                )
            ]
        )

        labels = base.mark_text(
            align="left",
            dx=5,
            color="#F5F7FA",
            fontSize=12,
            fontWeight="bold"
        ).encode(
            text=alt.Text(
                "Average:Q",
                format=".2f"
            )
        )

        st.altair_chart(
            apply_chart_style(
                bars + labels,
                height=340
            ),
            width="stretch"
        )


# =====================================
# SHOOTING EFFICIENCY
# =====================================

def render_shooting_efficiency(row):

    with render_panel(
        "Shooting Efficiency",
        subtitle="Accuracy and conversion rates",
        size="large",
        key="team_efficiency"
    ):

        efficiencies = [
            (
                "Shot Accuracy",
                row["shot_accuracy"],
                "Shots on target / Total shots"
            ),

            (
                "Goal Conversion",
                row["goal_conversion"],
                "Goals / Total shots"
            ),

            (
                "Penalty Conversion",
                row["penalty_conversion"],
                (
                    f"{format_value(row['penalties_made'], 0)} "
                    f"of {format_value(row['penalties_attempted'], 0)} "
                    "recorded penalties"
                )
            )
        ]

        for label, value, description in efficiencies:

            if pd.isna(value):
                st.markdown(f"**{label}**")
                st.caption("Not available")
                continue

            render_stat_bar(
                label=label,
                percentage=value,
                description=description,
                color="orange"
            )


# =====================================
# DEFENSIVE PERFORMANCE
# =====================================

def render_defensive_performance(row, matches):

    with render_panel(
        "Defensive Performance",
        subtitle="Defensive indicators",
        size="large",
        key="team_defensive"
    ):

        render_kpi_group([
            (
                "Goals Conceded",
                format_value(row["goals_against"], 0)
            ),
            (
                "Total Saves",
                format_value(row["saves"], 0)
            )
        ])

        render_stat_bar(
            label="Clean Sheet Rate",
            percentage=row["clean_sheets"] / matches * 100,
            description=(
                f"{int(row['clean_sheets'])} "
                f"of {matches} matches"
            ),
            color="success"
        )

        st.metric(
            "Saves / Match",
            format_value(row["saves_per_match"], 2)
        )


# =====================================
# DISCIPLINE
# =====================================

def render_discipline(row):

    with render_panel(
        "Discipline",
        subtitle="Team-level disciplinary records",
        size="large",
        key="team_discipline"
    ):

        render_kpi_group([
            (
                "Yellow Cards",
                format_value(row["yellow_cards"], 0),
                "yellow"
            ),

            (
                "Red Cards",
                format_value(row["red_cards"], 0),
                "danger"
            )
        ])

        st.metric(
            "Fouls / Match",
            format_value(row["fouls_per_match"], 2)
        )

        st.caption(
            "Team totals may include disciplinary "
            "events not assigned to individual players."
        )


# =====================================
# TEAM STATISTICS
# =====================================

def render_team_statistics(row):

    with render_panel(
        "Team Statistics",
        subtitle="UTSA and opponent totals",
        size="large",
        key="team_statistics"
    ):

        statistics = pd.DataFrame([
            {
                "Statistic": label,
                "UTSA": row[utsa],
                "Opponents": row[opponent]
            }
            for label, utsa, opponent in COMPARISON_FIELDS
        ])

        render_table(statistics)

        st.caption(
            "Statistics are based on available official "
            "match records. Penalty shootouts are excluded "
            "from goal and penalty conversion statistics."
        )