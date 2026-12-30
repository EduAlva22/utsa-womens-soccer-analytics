import streamlit as st
import pandas as pd

from components.cards import render_kpi_group
from components.panels import (
    render_panel,
    render_panel_row
)
from components.tables import render_table, render_stat_table
from components.charts import render_bar_chart
from components.filters import (
    render_season_filter,
    render_category_filter,
    apply_filters
)

from utils.formatters import (
    format_value,
    format_height,
    display_text,
    format_score
)

from repositories.player_repository import (
    get_player_profile,
    get_player_roster_history
)

from services.analytics_service import (
    get_player_match_analysis,
    summarize_player_matches,
    get_player_context_analysis
)
from streamlit_option_menu import option_menu


# =====================================
# STATISTICAL CONFIGURATION
# =====================================

PERFORMANCE_FIELDS = {
    "Participation": [
        ("Appearances", "appearances", 0, ""),
        ("Starts", "starts", 0, ""),
        ("Starting Rate", "starting_rate", 2, "%"),
        ("Recorded Minutes", "minutes_played", 0, ""),
        ("Minutes / Appearance", "minutes_per_match", 2, ""),
        ("Minutes Coverage", "minutes_coverage", 2, "%")
    ],
    "Attacking Performance": [
        ("Goals", "goals", 0, ""),
        ("Assists", "assists", 0, ""),
        ("Shots", "shots", 0, ""),
        ("Shots on Target", "shots_on_goal", 0, ""),
        ("Shot Accuracy", "shot_accuracy", 2, "%"),
        ("Goal Conversion", "goal_conversion", 2, "%"),
        ("Goals / 90", "goals_per_90", 2, ""),
        ("Assists / 90", "assists_per_90", 2, ""),
        ("Shots / 90", "shots_per_90", 2, "")
    ],
    "Disciplinary Performance": [
        ("Yellow Cards", "yellow_cards", 0, ""),
        ("Red Cards", "red_cards", 0, ""),
        ("Recorded Fouls", "fouls", 0, ""),
        ("Yellow Cards / 90", "yellow_cards_per_90", 2, ""),
        ("Red Cards / 90", "red_cards_per_90", 2, ""),
        ("Fouls / 90", "fouls_per_90", 2, ""),
        ("Fouls Coverage", "fouls_coverage", 2, "%")
    ],
    "Goalkeeper Performance": [
        ("Goalkeeper Appearances", "goalkeeper_appearances", 0, ""),
        ("Goalkeeper Minutes", "goalkeeper_minutes", 0, ""),
        ("Saves", "saves", 0, ""),
        ("Goals Against", "goals_against", 0, ""),
        ("Save Percentage", "save_percentage", 2, "%"),
        ("Goals Against / 90", "goals_against_per_90", 2, "")
    ]
}


EVOLUTION_METRICS = {
    "Recorded Minutes": "minutes_played",
    "Goals": "goals",
    "Assists": "assists",
    "Goals + Assists": "goal_contributions",
    "Shots": "shots",
    "Shots on Target": "shots_on_goal",
    "Yellow Cards": "yellow_cards",
    "Red Cards": "red_cards",
    "Recorded Fouls": "fouls"
}


METRIC_COLORS = {
    "yellow_cards": "#EAB308",
    "red_cards": "#DC2626",
    "saves": "#527BAF"
}


ROSTER_COLUMNS = [
    "season", "jersey_number", "position",
    "height_inches", "academic_year", "hometown",
    "high_school", "previous_school"
]


CONTEXT_COLUMNS = [
    "appearances", "starts", "minutes_played",
    "minutes_coverage", "goals", "assists",
    "shots", "shots_on_goal", "yellow_cards",
    "red_cards", "fouls", "fouls_coverage"
]


MATCH_COLUMNS = [
    "season", "match_date", "opponent",
    "competition", "venue", "score", "result",
    "started", "minutes_played", "goals", "assists",
    "shots", "shots_on_goal", "yellow_cards",
    "red_cards", "fouls"
]


GK_COLUMNS = [
    "goalkeeper_minutes", "saves", "goals_against"
]


# =====================================
# PAGE CONTROLLER
# =====================================

def render_individual_profile(registered):

    if not registered:
        st.info("No players available.")
        return

    options = {
        row["player_id"]: row["full_name"]
        for row in registered
    }

    col1, col2 = st.columns([2, 1])

    with col1:
        player_id = st.selectbox(
            "Select player",
            list(options),
            format_func=lambda value: options[value],
            key="individual_player"
        )

    profile = get_player_profile(player_id)
    history = get_player_roster_history(player_id)

    if profile is None:
        st.warning("Player not found.")
        return

    seasons = sorted(
        {row["season"] for row in history},
        reverse=True
    )

    with col2:
        year = render_season_filter(
            key=f"individual_period_{player_id}",
            seasons=seasons,
            label="Performance period"
        )

    selected_history = [
        row for row in history
        if year is None or row["season"] == year
    ]

    matches = get_player_match_analysis(player_id, year)
    summary = summarize_player_matches(matches)

    render_player_information(
        profile, selected_history, seasons, year
    )

    render_roster_history(selected_history, year)

    if not summary:
        st.info("No recorded appearances during this period.")
        return

    render_player_summary(summary)
    render_performance_details(summary)
    render_performance_evolution(
        matches,
        year,
        seasons
    )
    render_context_analysis(matches)
    render_match_log(matches, player_id, year)


# =====================================
# PROFILE INFORMATION
# =====================================

def render_information_fields(fields, columns=4):

    for start in range(0, len(fields), columns):

        group = fields[start:start + columns]

        for col, (label, value) in zip(
            st.columns(columns), group
        ):
            with col:
                st.caption(label)
                st.write(display_text(value))


def render_player_information(profile, history, seasons, year):

    period = (
        "Complete recorded UTSA career"
        if year is None else f"{year} season"
    )

    career = (
        f"{min(seasons)}–{max(seasons)}"
        if seasons else "N/A"
    )

    with render_panel(
        profile["full_name"],
        subtitle=period,
        key="individual_profile"
    ):

        render_information_fields([
            ("Preferred Position", profile["preferred_position"]),
            ("Nationality", profile["nationality"]),
            ("UTSA Career", career),
            ("Registered Seasons", len(seasons))
        ])

        if history:
            roster = max(history, key=lambda row: row["season"])

            st.caption(f"Roster information · {roster['season']}")

            render_information_fields([
                ("Jersey", roster["jersey_number"]),
                ("Roster Position", roster["position"]),
                ("Height", format_height(roster["height_inches"])),
                ("Academic Year", roster["academic_year"])
            ])

            render_information_fields([
                ("Hometown", roster["hometown"]),
                ("High School", roster["high_school"]),
                ("Previous School", roster["previous_school"])
            ], columns=3)


def render_roster_history(history, year):

    if not history:
        return

    roster = pd.DataFrame(history)
    roster["height_inches"] = roster["height_inches"].apply(format_height)

    with render_panel(
        "Roster History" if year is None else f"{year} Roster",
        subtitle="Season-specific player attributes",
        key="individual_roster_history"
    ):
        render_table(
            roster,
            ROSTER_COLUMNS,
            column_config={
                "Season": st.column_config.NumberColumn(
                    width="small",
                    format="%d"
                ),
                "#": st.column_config.TextColumn(
                    width="small"
                ),
                "Position": st.column_config.TextColumn(
                    width="small"
                ),
                "Height": st.column_config.TextColumn(
                    width="small"
                ),
                "Academic Year": st.column_config.TextColumn(
                    width="medium"
                ),
                "Hometown": st.column_config.TextColumn(
                    width="large"
                ),
                "High School": st.column_config.TextColumn(
                    width="large"
                ),
                "Previous School": st.column_config.TextColumn(
                    width="medium"
                )
            }
        )


# =====================================
# PERFORMANCE SUMMARY
# =====================================

def render_player_summary(summary):

    metrics = [
        ("Appearances", "appearances", "default"),
        ("Starts", "starts", "default"),
        ("Recorded Minutes", "minutes_played", "default"),
        ("Goals", "goals", "orange"),
        ("Assists", "assists", "orange"),
        ("G+A", "goal_contributions", "orange")
    ]

    render_kpi_group([
        (label, format_value(summary[key]), color)
        for label, key, color in metrics
    ])


def render_performance_details(summary):

    sections = list(PERFORMANCE_FIELDS)

    if summary["goalkeeper_appearances"] == 0:
        sections.remove("Goalkeeper Performance")

    for start in range(0, len(sections), 2):

        group = sections[start:start + 2]

        with render_panel_row(
            key=f"player_details_row_{start}",
            widths=len(group)
        ) as columns:

            for col, section in zip(columns, group):

                with col:

                    with render_panel(
                        section,
                        key=(
                            "player_details_"
                            + section.replace(" ", "_")
                        )
                    ):

                        render_stat_table(
                            summary,
                            PERFORMANCE_FIELDS[section]
                        )

    st.caption(
        "Per-90 metrics require complete relevant data coverage. "
        "Goalkeeper metrics use available goalkeeper records. "
        "Missing values are displayed as N/A."
    )


# =====================================
# PERFORMANCE EVOLUTION
# =====================================

def render_performance_evolution(
    matches,
    year,
    registered_seasons
):

    with render_panel(
        "Performance Evolution",
        subtitle=(
            "Season-by-season performance"
            if year is None
            else f"Match-by-match performance · {year}"
        ),
        key="player_evolution"
    ):

        metrics = EVOLUTION_METRICS.copy()

        if matches["goalkeeper_minutes"].notna().any():

            metrics.update({
                "Saves": "saves",
                "Goals Against": "goals_against",
                "GK Minutes": "goalkeeper_minutes"
            })

        selected = st.selectbox(
            "Performance indicator",
            list(metrics),
            key="player_evolution_metric"
        )

        metric = metrics[selected]

        if year is None:

            data = get_player_context_analysis(
                matches, "season"
            ).sort_values("season")

            data["period"] = (
                data["season"].astype(str)
            )

        else:

            data = matches.sort_values([
                "match_date", "match_id"
            ]).copy()

            data["period"] = (
                data["match_date"].dt.strftime("%b %d")
                + " · " + data["opponent"]
            )

        if not data[metric].notna().any():

            st.info(
                "No recorded values for this indicator."
            )

            return

        render_bar_chart(
            data,
            category="period",
            metric=metric,
            title=selected,
            color=METRIC_COLORS.get(
                metric, "#F15A22"
            ),
            height=320,
            sort=data["period"].tolist(),
            label_angle=-45 if year is not None else 0,
            bar_size=(
                min(64, 280 // max(len(data), 1))
                if year is None
                else 22
            ),
            show_values=True,
            value_format="d"
        )

        if year is None:

            played_seasons = set(
                matches["season"].unique()
            )

            missing_seasons = sorted(
                set(registered_seasons) - played_seasons
            )

            if missing_seasons:

                periods = ", ".join(
                    str(season)
                    for season in missing_seasons
                )

                st.caption(
                    "Registered seasons without "
                    f"recorded appearances: {periods}."
                )

        if metric in [
            "minutes_played",
            "fouls",
            "goalkeeper_minutes"
        ]:

            st.caption(
                "Recorded values may be incomplete. "
                "Consult coverage indicators "
                "before comparing periods."
            )


# =====================================
# CONTEXTUAL ANALYSIS
# =====================================

def render_context_analysis(matches):

    contexts = {
        "Venue": "venue",
        "Competition": "competition_type",
        "Opponent": "opponent"
    }

    with render_panel(
        "Contextual Performance",
        subtitle="Analyze performance by match context",
        key="player_context"
    ):

        selected = option_menu(
            menu_title=None,
            options=list(contexts),
            icons=[
                "geo-alt",
                "trophy",
                "people"
            ],
            orientation="horizontal",
            key="player_context_navigation",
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

        group = contexts[selected]

        data = get_player_context_analysis(matches, group)

        if data.empty:
            st.info("No contextual data available.")
            return

        columns = [group] + CONTEXT_COLUMNS

        if matches["goalkeeper_minutes"].notna().any():
            columns += GK_COLUMNS

        render_table(
            data.sort_values("appearances", ascending=False),
            columns,
            labels={group: selected}
        )

        st.caption(
            "Totals depend on the number of appearances "
            "in each context."
        )


# =====================================
# MATCH LOG
# =====================================

def render_match_log(matches, player_id, year):

    with render_panel(
        "Match Log",
        subtitle="Individual box-score statistics",
        key="player_match_log"
    ):

        col1, col2 = st.columns(2)

        with col1:
            venue = render_category_filter(
                matches, "venue", "Venue",
                key=f"log_venue_{player_id}_{year}",
                all_label="All venues"
            )

        with col2:
            competition = render_category_filter(
                matches, "competition_type", "Competition",
                key=f"log_competition_{player_id}_{year}",
                all_label="All competitions"
            )

        data = apply_filters(matches, {
            "venue": venue,
            "competition_type": competition
        })

        data["score"] = [
            format_score(gf, ga)
            for gf, ga in zip(
                data["team_goals"],
                data["opponent_goals"]
            )
        ]

        columns = MATCH_COLUMNS.copy()

        if matches["goalkeeper_minutes"].notna().any():
            columns += GK_COLUMNS

        render_table(data, columns, height=450)

        st.caption(
            f"Showing {len(data)} of "
            f"{len(matches)} recorded appearances."
        )