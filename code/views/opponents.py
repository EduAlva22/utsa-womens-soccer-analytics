import streamlit as st
import pandas as pd

from streamlit_option_menu import option_menu

from components.cards import (
    render_kpi_group,
    render_record_bar
)

from components.panels import render_panel
from components.tables import render_table
from components.charts import render_bar_chart
from components.filters import render_season_filter

from utils.formatters import format_value

from services.opponent_service import (
    get_opponent_rankings,
    get_head_to_head,
    summarize_encounters,
    get_encounter_groups
)

from services.match_service import get_match_catalog
from components.match_stats import render_comparison_bars

# =====================================
# CONFIGURATION
# =====================================

RANKING_METRICS = {
    "Most Played": "matches_played",
    "Most Wins": "wins",
    "Most Draws": "draws",
    "Most Losses": "losses",
    "Highest Win Rate": "win_percentage",
    "Lowest Win Rate": "win_percentage",
    "Goals Scored": "goals_for",
    "Goals Conceded": "goals_against",
    "Goal Difference": "goal_difference",
    "Points per Match": "points_per_match"
}


RECORD_COLUMNS = [
    "matches_played", "wins", "draws", "losses",
    "goals_for", "goals_against", "goal_difference",
    "win_percentage", "points_per_match"
]


RECORD_LABELS = {
    "matches_played": "MP",
    "wins": "W",
    "draws": "D",
    "losses": "L",
    "goals_for": "GF",
    "goals_against": "GA",
    "goal_difference": "GD",
    "win_percentage": "Win %",
    "points_per_match": "PPM"
}


COMPARISON_FIELDS = [
    ("Goals", "goals_for", "goals_against"),
    ("Assists", "assists", "opponent_assists"),
    ("Shots", "shots", "opponent_shots"),
    ("Shots on Target", "shots_on_goal", "opponent_shots_on_goal"),
    ("Shot Accuracy %", "shot_accuracy", "opponent_shot_accuracy"),
    ("Corners", "corners", "opponent_corners"),
    ("Saves", "saves", "opponent_saves"),
    ("Fouls", "fouls", "opponent_fouls"),
    ("Yellow Cards", "yellow_cards", "opponent_yellow_cards"),
    ("Red Cards", "red_cards", "opponent_red_cards")
]


# =====================================
# PAGE CONTROLLER
# =====================================

def render_opponents():

    st.subheader("Opponent Analysis")

    section = option_menu(
        menu_title=None,
        options=["Opponent Rankings", "Head-to-Head"],
        icons=["bar-chart", "diagram-3"],
        orientation="horizontal",
        key="opponents_navigation",
        styles={
            "container": {
                "background-color": "#142132",
                "padding": "4px"
            },
            "nav-link": {
                "font-size": "14px",
                "color": "#F5F7FA",
                "--hover-color": "#1C2D42"
            },
            "nav-link-selected": {
                "background-color": "#0C2340",
                "color": "#F15A22"
            }
        }
    )

    if section == "Opponent Rankings":
        render_opponent_rankings()
    else:
        render_head_to_head()


# =====================================
# OPPONENT RANKINGS
# =====================================

def render_opponent_rankings():

    year = render_season_filter(
        key="opponents_ranking_season"
    )

    data = get_opponent_rankings(year)

    if data.empty:
        st.info("No opponents available.")
        return

    matches = int(data["matches_played"].sum())
    wins = int(data["wins"].sum())

    render_kpi_group([
        ("Opponents", len(data)),
        ("Matches", matches),
        ("Wins", wins, "success"),
        ("Win Rate", f"{100 * wins / matches:.2f}%")
    ])

    with render_panel(
        "Opponent Rankings",
        subtitle="UTSA performance against different opponents",
        key="opponent_rankings"
    ):

        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            selected = st.selectbox(
                "Rank by",
                list(RANKING_METRICS),
                key="opponent_ranking_metric"
            )

        with col2:
            minimum = st.selectbox(
                "Minimum matches",
                [1, 2, 3, 5],
                key="opponent_min_matches"
            )

        with col3:
            limit = st.selectbox(
                "Displayed opponents",
                [5, 10, 15, 20],
                index=1,
                key="opponent_ranking_limit"
            )

        metric = RANKING_METRICS[selected]

        ranked = data[
            data["matches_played"] >= minimum
        ].dropna(subset=[metric])

        ranked = ranked.sort_values(
            [metric, "opponent"],
            ascending=[selected == "Lowest Win Rate", True]
        )

        if ranked.empty:
            st.info("No opponents meet the selected criteria.")
            return

        top = ranked.head(limit)

        render_bar_chart(
            top,
            category="opponent",
            metric=metric,
            title=selected,
            horizontal=True,
            height=max(220, len(top) * 30),
            sort=top["opponent"].tolist()
        )

        render_table(
            ranked,
            ["opponent"] + RECORD_COLUMNS,
            labels=RECORD_LABELS,
            height=400
        )

        st.caption(
            "Win rates depend on sample size. "
            "Use the minimum-match filter for more "
            "meaningful historical comparisons."
        )


# =====================================
# HEAD-TO-HEAD
# =====================================

def render_head_to_head():

    opponents = get_opponent_rankings()

    if opponents.empty:
        st.info("No opponents available.")
        return

    options = dict(zip(
        opponents["team_id"],
        opponents["opponent"]
    ))

    col1, col2 = st.columns([2, 1])

    with col1:
        team_id = st.selectbox(
            "Select opponent",
            list(options),
            format_func=lambda value: options[value],
            key="h2h_opponent"
        )

    opponent = options[team_id]

    catalog = get_match_catalog()

    seasons = sorted(
        catalog.loc[
            catalog["opponent"] == opponent,
            "season"
        ].unique().tolist(),
        reverse=True
    )

    with col2:
        year = render_season_filter(
            key=f"h2h_season_{team_id}",
            seasons=seasons,
            label="Performance period"
        )

    matches, statistics = get_head_to_head(
        int(team_id), opponent, year
    )

    summary = summarize_encounters(matches)

    if not summary:
        st.info("No encounters during this period.")
        return

    render_h2h_summary(opponent, summary, statistics)
    render_h2h_venue(matches)
    render_h2h_comparison(
        opponent,
        statistics,
        team_id
    )
    render_h2h_context(matches, year)
    render_h2h_history(matches)


def render_h2h_summary(opponent, summary, statistics):

    with render_panel(
        f"UTSA vs {opponent}",
        subtitle="Head-to-head performance",
        key="h2h_summary"
    ):

        render_kpi_group([
            ("Played", summary["matches_played"]),
            ("Wins", summary["wins"], "success"),
            ("Draws", summary["draws"], "neutral"),
            ("Losses", summary["losses"], "danger"),
            ("GF", summary["goals_for"]),
            ("GA", summary["goals_against"])
        ])

        render_record_bar(
            summary["wins"],
            summary["draws"],
            summary["losses"]
        )

        render_kpi_group([
            ("Win Rate", format_value(
                summary["win_percentage"], 2, "%"
            )),
            ("Goal Difference", summary["goal_difference"]),
            ("Clean Sheets", statistics["clean_sheets"]),
            ("Points / Match", format_value(
                summary["points_per_match"], 2
            ))
        ])


# =====================================
# STATISTICAL COMPARISON
# =====================================

def render_h2h_comparison(
    opponent,
    statistics,
    team_id
):

    with render_panel(
        "Statistical Comparison",
        subtitle="Accumulated team statistics",
        key="h2h_statistics"
    ):

        records = [
            (
                label,
                statistics[utsa_field],
                statistics[opponent_field]
            )
            for label, utsa_field, opponent_field
            in COMPARISON_FIELDS
        ]

        render_comparison_bars(
            left_name="UTSA",
            right_name=opponent,
            statistics=records,
            left_team_id=46,
            right_team_id=team_id
        )

        st.caption(
            "Totals correspond to the selected period. "
            "Shot accuracy is calculated from recorded totals."
        )


# =====================================
# CONTEXTUAL ANALYSIS
# =====================================

def render_h2h_context(matches, year=None):

    contexts = []

    if year is None:
        contexts.append(
            ("Performance by Season", "season")
        )

    contexts.append(
        ("Performance by Competition", "competition_type")
    )

    for title, group in contexts:

        with render_panel(
            title,
            subtitle="Head-to-head results",
            key=f"h2h_breakdown_{group}"
        ):

            data = get_encounter_groups(matches, group)

            render_table(
                data,
                [group] + RECORD_COLUMNS,
                labels=RECORD_LABELS
            )


# =====================================
# ENCOUNTER HISTORY
# =====================================

def render_h2h_history(matches):

    with render_panel(
        "Encounter History",
        subtitle="All matches in the selected period",
        key="h2h_history"
    ):

        render_table(
            matches,
            [
                "season", "match_date", "competition",
                "venue", "score", "result",
                "penalties_for", "penalties_against"
            ],
            labels={
                "penalties_for": "UTSA PSO",
                "penalties_against": "Opponent PSO"
            },
            height=350
        )

        st.caption(
            "PSO: penalty shootout goals. "
            "Shootout outcomes are separate from "
            "regular match results."
        )


def render_h2h_venue(matches):

    data = get_encounter_groups(matches, "venue")

    with render_panel(
        "Performance by Venue",
        subtitle="Results by home, away and neutral designation",
        key="h2h_venue"
    ):

        for col, venue in zip(
            st.columns(3),
            ["Home", "Away", "Neutral"]
        ):

            with col:

                st.markdown(f"**{venue}**")

                records = data[data["venue"] == venue]

                if records.empty:
                    st.caption("No encounters")
                    continue

                row = records.iloc[0]

                st.caption(
                    f"{int(row['matches_played'])} matches"
                )

                render_record_bar(
                    int(row["wins"]),
                    int(row["draws"]),
                    int(row["losses"])
                )

                st.caption(
                    f"GF: {row['goals_for']} · "
                    f"GA: {row['goals_against']}"
                )