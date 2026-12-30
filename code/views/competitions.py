import streamlit as st
import pandas as pd

from components.cards import (
    render_kpi_group,
    render_record_bar,
    render_stat_bar
)

from components.panels import (
    render_panel,
    render_panel_row
)
from components.tables import render_table, render_stat_table
from components.charts import (
    render_bar_chart,
    render_conference_comparison_chart
)
from components.filters import render_season_filter

from utils.formatters import format_value

from services.competition_service import (
    get_competitions_history,
    get_competitions_analysis,
    summarize_competition,
    get_conference_comparison
)

from services.match_service import get_match_catalog
from streamlit_option_menu import option_menu


HISTORY_COLUMNS = [
    "season", "competition", "division_name",
    "final_position", "standing_size",
    "qualified", "seed", "final_result"
]

RECORD_COLUMNS = [
    "season", "matches_played", "wins", "draws", "losses",
    "goals_for", "goals_against", "goal_difference",
    "win_percentage", "points_per_match"
]

LABELS = {
    "matches_played": "MP",
    "wins": "W",
    "draws": "D",
    "losses": "L",
    "goals_for": "GF",
    "goals_against": "GA",
    "goal_difference": "GD",
    "win_percentage": "Win %",
    "points_per_match": "PPM",
    "division_name": "Division",
    "final_position": "Position",
    "standing_size": "Standing Size",
    "qualified": "Qualified",
    "seed": "Seed",
    "final_result": "Final Result"
}


def render_competitions():

    st.subheader("Competitions")

    section = option_menu(
        menu_title=None,
        options=[
            "Competition History",
            "Competition Analysis"
        ],
        icons=[
            "clock-history",
            "trophy"
        ],
        orientation="horizontal",
        key="competitions_navigation",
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
                "color": "#F15A22",
                "font-weight": "700",
                "box-shadow": "inset 0 -3px 0 #F15A22"
            }
        }
    )

    if section == "Competition History":
        render_competition_history()
    else:
        render_competition_analysis()


def render_competition_history():

    year = render_season_filter(
        key="competition_history_season"
    )

    history = get_competitions_history(year)

    if history.empty:
        st.info("No competition records available.")
        return

    champions = history[
        history["final_result"]
        .fillna("")
        .str.strip()
        .str.lower()
        .isin(["champion", "champions"])
    ]

    ncaa = history[
        history["competition_type"] == "NCAA Tournament"
    ]

    render_kpi_group([
        ("Competitions", history["competition_id"].nunique()),
        ("Editions", len(history)),
        ("Titles", len(champions), "orange"),
        ("NCAA Appearances", len(ncaa))
    ])

    regular = history[
        history["competition_type"] == "Conference Regular Season"
    ]

    postseason = history[
        history["competition_type"].isin([
            "Conference Tournament",
            "NCAA Tournament"
        ])
    ]

    render_history_table(
        regular, "Conference History", "conference_history"
    )

    render_championships(champions)

    render_history_table(
        postseason, "Postseason History", "postseason_history"
    )

    if year is None:
        render_conference_comparison()

    with render_panel(
        "Complete Competition History",
        subtitle="Official participation records",
        key="complete_competition_history"
    ):
        render_table(
            history,
            HISTORY_COLUMNS,
            labels=LABELS
        )


def render_history_table(data, title, key):

    with render_panel(
        title,
        subtitle="Official competition results",
        key=key
    ):
        render_table(data, HISTORY_COLUMNS, labels=LABELS)

        st.caption(
            "Positions refer to the applicable conference "
            "or division standings. Missing values are "
            "not treated as zero."
        )


def render_championships(champions):

    with render_panel(
        "Championships",
        subtitle="Recorded competition titles",
        key="competition_championships"
    ):

        if champions.empty:
            st.caption("No recorded titles in this period.")
            return

        for _, row in champions.iterrows():

            col1, col2 = st.columns([1, 5])

            with col1:
                st.markdown("## 🏆")

            with col2:
                st.markdown(
                    f"**{row['season']} · {row['competition']}**"
                )
                st.caption(row["final_result"])


def render_conference_comparison():

    data = get_conference_comparison()

    if data.empty:
        return

    with render_panel(
        "Conference Transition",
        subtitle="Regular-season conference matches only",
        key="conference_transition_comparison"
    ):

        metrics = {
            "Win Rate": "win_percentage",
            "Points / Match": "points_per_match",
            "Goals / Match": "goals_per_match",
            "Goals Conceded / Match": "goals_conceded_per_match",
            "Shot Accuracy": "shot_accuracy"
        }

        selected = st.selectbox(
            "Comparison metric",
            list(metrics),
            key="conference_comparison_metric"
        )

        render_conference_comparison_chart(
            data=data,
            category="competition",
            metric=metrics[selected],
            title=selected
        )

        render_table(
            data,
            ["competition", "seasons"] + RECORD_COLUMNS[1:],
            labels=LABELS
        )

        st.caption(
            "This comparison excludes non-conference "
            "and postseason matches. Differences are "
            "descriptive and do not establish causality."
        )


def render_competition_analysis():

    history = get_competitions_history()

    if history.empty:
        st.info("No competitions available.")
        return

    options = dict(zip(
        history["competition_id"],
        history["competition"]
    ))

    col1, col2 = st.columns([2, 1])

    with col1:
        competition_id = st.selectbox(
            "Select competition",
            list(options),
            format_func=lambda value: options[value],
            key="selected_competition"
        )

    name = options[competition_id]

    editions = history[
        history["competition_id"] == competition_id
    ]

    seasons = sorted(
        editions["season"].unique().tolist(),
        reverse=True
    )

    with col2:
        year = render_season_filter(
            key=f"competition_period_{competition_id}",
            seasons=seasons,
            label="Performance period"
        )

    data = get_competitions_analysis(
        int(competition_id), year
    )

    summary = summarize_competition(data)

    selected_editions = (
        editions if year is None
        else editions[editions["season"] == year]
    )

    render_history_table(
        selected_editions,
        f"{name} · Official Results",
        "selected_competition_history"
    )

    if not summary:
        st.info("No match statistics available.")
        return

    render_competition_summary(summary)

    if year is None:
        render_edition_performance(data)

    render_competition_matches(name, year)


def render_competition_summary(summary):

    with render_panel(
        "Competition Performance",
        subtitle="Aggregated match results",
        key="competition_performance_summary"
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
            int(summary["wins"]),
            int(summary["draws"]),
            int(summary["losses"])
        )

        render_kpi_group([
            ("Win Rate", format_value(
                summary["win_percentage"], 2, "%"
            )),
            ("Goal Difference", summary["goal_difference"]),
            ("Clean Sheets", summary["clean_sheets"]),
            ("Points / Match", format_value(
                summary["points_per_match"], 2
            ))
        ])

    render_competition_statistics(summary)

def render_competition_statistics(summary):

    st.markdown("### Statistical Performance")

    with render_panel_row(
        key="competition_statistics_row",
        widths=2
    ) as (left, right):

        with left:

            with render_panel(
                "Attacking Performance",
                key="competition_attacking"
            ):

                render_kpi_group([
                    (
                        "Shots",
                        format_value(summary["shots"]),
                        "orange"
                    ),
                    (
                        "Shots on Target",
                        format_value(summary["shots_on_goal"]),
                        "orange"
                    )
                ])

                accuracy = summary["shot_accuracy"]

                if pd.notna(accuracy):

                    render_stat_bar(
                        "Shot Accuracy",
                        accuracy,
                        description=format_value(
                            accuracy, 2, "%"
                        ),
                        color="orange"
                    )

                else:
                    st.caption("Shot Accuracy: N/A")

                render_stat_table(summary, [
                    ("Goals / Match", "goals_per_match", 2, ""),
                    ("Corners", "corners", 0, "")
                ])

        with right:

            with render_panel(
                "Defensive Performance",
                key="competition_defensive"
            ):

                render_kpi_group([
                    (
                        "Clean Sheets",
                        format_value(summary["clean_sheets"]),
                        "success"
                    ),
                    (
                        "Saves",
                        format_value(summary["saves"])
                    )
                ])

                played = summary["matches_played"]
                clean_sheets = summary["clean_sheets"]

                if played > 0 and pd.notna(clean_sheets):

                    rate = 100 * clean_sheets / played

                    render_stat_bar(
                        "Clean Sheet Rate",
                        rate,
                        description=format_value(
                            rate, 2, "%"
                        ),
                        color="success"
                    )

                else:
                    st.caption("Clean Sheet Rate: N/A")

                render_stat_table(summary, [
                    (
                        "Goals Against / Match",
                        "goals_conceded_per_match", 2, ""
                    ),
                    (
                        "Opponent Shots",
                        "opponent_shots", 0, ""
                    )
                ])

    with render_panel(
        "Disciplinary Performance",
        key="competition_discipline"
    ):

        render_kpi_group([
            (
                "Fouls",
                format_value(summary["fouls"])
            ),
            (
                "Yellow Cards",
                format_value(summary["yellow_cards"]),
                "yellow"
            ),
            (
                "Red Cards",
                format_value(summary["red_cards"]),
                "danger"
            )
        ])


def render_edition_performance(data):

    with render_panel(
        "Performance by Edition",
        subtitle="Compare results across seasons",
        key="competition_editions"
    ):

        metrics = {
            "Win Rate": "win_percentage",
            "Goals Scored": "goals_for",
            "Goals Conceded": "goals_against",
            "Points / Match": "points_per_match",
            "Shot Accuracy": "shot_accuracy"
        }

        selected = st.selectbox(
            "Performance indicator",
            list(metrics),
            key="competition_edition_metric"
        )

        chart_data = data.sort_values("season")

        render_bar_chart(
            chart_data,
            category="season",
            metric=metrics[selected],
            title=selected,
            sort=chart_data["season"].tolist(),
            height=300,
            bar_size=64,
            show_values=True,
            value_format=(
                ".2f"
                if metrics[selected] in [
                    "win_percentage",
                    "shot_accuracy",
                    "points_per_match"
                ]
                else "d"
            )
        )

        render_table(
            chart_data,
            RECORD_COLUMNS,
            labels=LABELS
        )


def render_competition_matches(name, year):

    matches = get_match_catalog(year)

    if matches.empty:
        return

    matches = matches[
        matches["competition"] == name
    ]

    with render_panel(
        "Competition Matches",
        subtitle="Recorded encounters",
        key="competition_match_history"
    ):

        render_table(
            matches,
            [
                "season", "match_date", "opponent",
                "venue", "score", "result",
                "penalties_for", "penalties_against"
            ],
            labels={
                "penalties_for": "UTSA PSO",
                "penalties_against": "Opponent PSO"
            },
            height=min(450, 40 + len(matches) * 36)
        )

        st.caption(
            "PSO: penalty shootout goals. "
            "Shootouts are recorded separately "
            "from match scores."
        )