import streamlit as st

from components.panels import render_panel
from components.charts import render_ranking_chart
from components.tables import render_table
from streamlit_option_menu import option_menu


RANKING_CATEGORIES = {
    "Participation": {
        "Appearances": "appearances",
        "Starts": "starts",
        "Recorded Minutes": "minutes_played"
    },
    "Attacking": {
        "Goals + Assists": "goal_contributions",
        "Goals": "goals",
        "Assists": "assists",
        "Shots": "shots",
        "Shots on Target": "shots_on_goal",
        "Shot Accuracy": "shot_accuracy"
    },
    "Discipline": {
        "Yellow Cards": "yellow_cards",
        "Red Cards": "red_cards",
        "Recorded Fouls": "fouls"
    },
    "Goalkeeping": {
        "Saves": "saves",
        "Goals Against": "goals_against",
        "GK Minutes": "goalkeeper_minutes",
        "Save Percentage": "save_percentage"
    }
}


TABLE_COLUMNS = {
    "Participation": [
        "player", "appearances", "starts",
        "minutes_played", "minutes_coverage"
    ],
    "Attacking": [
        "player", "appearances", "goals", "assists",
        "goal_contributions", "shots",
        "shots_on_goal", "shot_accuracy"
    ],
    "Discipline": [
        "player", "appearances", "yellow_cards",
        "red_cards", "fouls", "fouls_coverage"
    ],
    "Goalkeeping": [
        "player", "goalkeeper_appearances",
        "goalkeeper_minutes", "saves",
        "goals_against", "save_percentage"
    ]
}


METRIC_COLORS = {
    "yellow_cards": "#EAB308",
    "red_cards": "#DC2626"
}


CATEGORY_NOTES = {
    "Participation": (
        "Recorded minutes may be incomplete. "
        "Check minute coverage before comparing playing time."
    ),
    "Discipline": (
        "Cards represent recorded individual events. "
        "Unknown fouls are not treated as zero."
    ),
    "Goalkeeping": (
        "Goalkeeper statistics are based on available records."
    )
}


def prepare_ranking(players, category, metric):

    ranked = players.copy()

    if category == "Goalkeeping":
        ranked = ranked[ranked["goalkeeper_appearances"] > 0]

    if metric == "shot_accuracy":
        ranked = ranked[ranked["shots"] >= 5]
        st.caption("Minimum five recorded shots.")

    elif metric == "save_percentage":
        ranked = ranked[
            (ranked["saves"] + ranked["goals_against"]) >= 5
        ]
        st.caption("Minimum five recorded saves plus goals against.")

    elif metric == "fouls":
        ranked = ranked[ranked["fouls_coverage"] == 100]
        st.caption("Complete foul-data coverage required.")

    return ranked.dropna(subset=[metric]).sort_values(
        [metric, "player"],
        ascending=[False, True]
    )


def render_player_rankings(players):

    with render_panel(
        title="Player Rankings",
        subtitle="Compare individual statistics",
        size="large",
        key="player_rankings"
    ):

        if players.empty:
            st.info("No match statistics available.")
            return

        category = option_menu(
            menu_title=None,
            options=list(RANKING_CATEGORIES),
            icons=[
                "clock-history",
                "bullseye",
                "exclamation-triangle",
                "shield-check"
            ],
            default_index=1,
            orientation="horizontal",
            key="ranking_category_navigation",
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
                    "padding": "12px 8px",
                    "margin": "0px",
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

        options = RANKING_CATEGORIES[category]
        col1, col2 = st.columns(2)

        with col1:
            selected_metric = st.selectbox(
                "Rank by",
                list(options),
                key=f"ranking_metric_{category}"
            )

        with col2:
            limit = st.selectbox(
                "Players displayed",
                [5, 10, 15, 20],
                index=1,
                key="player_ranking_limit"
            )

        metric = options[selected_metric]
        ranked = prepare_ranking(players, category, metric)

        if ranked.empty:
            st.info("No players meet the ranking criteria.")
            return

        color = METRIC_COLORS.get(
            metric,
            "#527BAF" if category == "Goalkeeping" else "#F15A22"
        )

        render_ranking_chart(
            ranked.head(limit),
            metric=metric,
            title=selected_metric,
            color=color
        )

        render_table(
            ranked,
            TABLE_COLUMNS[category],
            height=350
        )

        if category in CATEGORY_NOTES:
            st.caption(CATEGORY_NOTES[category])

        if metric == "goals_against":
            st.caption(
                "Higher goals against does not necessarily "
                "indicate better or worse goalkeeper performance."
            )