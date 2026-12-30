import streamlit as st
import pandas as pd

from streamlit_option_menu import option_menu

from components.cards import render_kpi_group
from components.panels import render_panel
from components.tables import render_table
from components.scoreboard import render_scoreboard
from components.match_stats import render_comparison_bars

from components.filters import (
    render_season_filter,
    render_category_filter,
    apply_filters
)

from services.match_service import (
    get_match_catalog,
    get_match_details
)


CATALOG_COLUMNS = [
    "season", "match_date", "opponent",
    "competition", "venue", "score", "result"
]


TEAM_STATISTICS = {
    "goals": "Goals",
    "assists": "Assists",
    "shots": "Shots",
    "shots_on_goal": "Shots on Target",
    "corners": "Corners",
    "saves": "Saves",
    "fouls": "Fouls",
    "yellow_cards": "Yellow Cards",
    "red_cards": "Red Cards",
    "penalties_made": "Penalties Scored",
    "penalties_attempted": "Penalty Attempts"
}


PLAYER_COLUMNS = [
    "jersey_number", "player", "position",
    "minutes_played", "goals", "assists",
    "shots", "shots_on_goal",
    "yellow_cards", "red_cards", "fouls"
]


GK_COLUMNS = [
    "jersey_number", "player",
    "goalkeeper_minutes", "saves", "goals_against"
]


# =====================================
# PAGE CONTROLLER
# =====================================

def render_matches():

    col1, col2 = st.columns(
        [4, 1],
        vertical_alignment="center"
    )

    with col1:
        st.subheader("Match Center")

    with col2:

        year = render_season_filter(
            key="matches_season",
            collapsed=True
        )

    matches = get_match_catalog(year)

    if matches.empty:
        st.info("No matches available.")
        return

    selected = render_match_browser(matches, year)

    if selected is not None:
        render_match_details(selected)


# =====================================
# MATCH BROWSER
# =====================================

def render_match_browser(matches, year):

    with render_panel(
        "Match Browser",
        subtitle="Explore UTSA's historical matches",
        key="match_browser"
    ):

        filters = {}

        definitions = [
            ("competition_type", "Competition"),
            ("opponent", "Opponent"),
            ("venue", "Venue"),
            ("result", "Result")
        ]

        for col, (field, label) in zip(
            st.columns(4), definitions
        ):

            with col:

                filters[field] = render_category_filter(
                    matches,
                    field,
                    label,
                    key=f"matches_{field}_{year}"
                )

        filtered = apply_filters(
            matches, filters
        ).sort_values(
            ["match_date", "match_id"],
            ascending=False
        )

        if filtered.empty:

            st.info(
                "No matches meet the selected criteria."
            )

            return None

        results = filtered["result"]

        render_kpi_group([
            ("Matches", len(filtered)),
            ("Wins", int(results.eq("W").sum()), "success"),
            ("Draws", int(results.eq("D").sum()), "neutral"),
            ("Losses", int(results.eq("L").sum()), "danger")
        ])

        render_table(
            filtered,
            CATALOG_COLUMNS,
            height=350
        )

        options = {
            row["match_id"]: (
                f"{pd.to_datetime(row['match_date']):%b %d, %Y}"
                f" · UTSA {row['score']} "
                f"{row['opponent']} "
                f"({row['result']})"
            )
            for _, row in filtered.iterrows()
        }

        match_id = st.selectbox(
            "Select match",
            list(options),
            format_func=lambda value: options[value],
            key="selected_match"
        )

        return filtered[
            filtered["match_id"] == match_id
        ].iloc[0]


# =====================================
# MATCH DETAILS
# =====================================

def render_match_details(match):

    teams, players = get_match_details(
        int(match["match_id"])
    )

    if len(teams) != 2:

        st.warning(
            "Incomplete team records for this match."
        )

        return

    utsa = teams[
        teams["abbreviation"].eq("UTSA")
    ]

    opponents = teams[
        ~teams["abbreviation"].eq("UTSA")
    ]

    if len(utsa) != 1 or len(opponents) != 1:

        st.warning("Unable to identify both teams.")

        return

    teams = pd.concat(
        [utsa, opponents],
        ignore_index=True
    )

    render_scoreboard(match, teams)

    render_team_statistics(teams)

    render_player_statistics(players)


# =====================================
# TEAM STATISTICS
# =====================================

def render_team_statistics(teams):

    utsa = teams.iloc[0]
    opponent = teams.iloc[1]

    with render_panel(
        "Match Statistics",
        subtitle="Collective team performance",
        key="match_team_statistics"
    ):

        statistics = [
            (
                label,
                utsa[field],
                opponent[field]
            )
            for field, label in TEAM_STATISTICS.items()
        ]

        render_comparison_bars(
            left_name="UTSA",
            right_name=opponent["team_name"],
            statistics=statistics
        )

        st.caption(
            "Team totals include collective events "
            "that may not be attributed to individual players. "
            "Penalty shootouts are recorded separately."
        )


# =====================================
# PLAYER STATISTICS
# =====================================

def render_player_statistics(players):

    with render_panel(
        "UTSA Player Statistics",
        subtitle="Individual match performance",
        key="match_player_statistics"
    ):

        if players.empty:

            st.info(
                "No individual records available."
            )

            return

        starters = players[
            players["started"].eq(True)
        ]

        substitutes = players[
            players["started"].eq(False)
        ]

        unknown = players[
            players["started"].isna()
        ]

        goalkeepers = players[
            players["goalkeeper_minutes"].notna()
        ]

        metrics = [
            ("Players", len(players)),
            ("Starters", len(starters)),
            ("Substitutes", len(substitutes))
        ]

        if not unknown.empty:
            metrics.append(
                ("Unknown Status", len(unknown))
            )

        render_kpi_group(metrics)

        groups = {
            "Starting XI": (
                starters,
                PLAYER_COLUMNS
            ),
            "Substitutes": (
                substitutes,
                PLAYER_COLUMNS
            ),
            "Goalkeepers": (
                goalkeepers,
                GK_COLUMNS
            )
        }

        icons = [
            "people",
            "arrow-left-right",
            "shield-check"
        ]

        if not unknown.empty:

            groups["Unknown Status"] = (
                unknown,
                PLAYER_COLUMNS
            )

            icons.append("question-circle")

        selected = option_menu(
            menu_title=None,
            options=list(groups),
            icons=icons,
            orientation="horizontal",
            key="match_player_navigation",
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

        group, columns = groups[selected]

        render_table(
            group,
            columns,
            height=450
        )

        st.caption(
            "Individual statistics are available "
            "for UTSA players only. "
            "Missing values are not zero."
        )