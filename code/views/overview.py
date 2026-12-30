import streamlit as st

from components.cards import (
    render_kpi_group,
    render_record_bar,
    render_stat_bar
)

from components.panels import (
    render_panel,
    render_panel_row
)

from components.tables import render_table

from components.charts import (
    season_performance_chart,
    season_record_chart,
    contributor_chart
)

from services.analytics_service import (
    get_historical_analysis,
    get_transition_analysis,
    get_venue_analysis,
    get_players_analysis
)


RECORD_COLUMNS = [
    "season",
    "matches_played",
    "wins",
    "draws",
    "losses",
    "goals_for",
    "goals_against",
    "goal_difference",
    "win_percentage",
    "points_per_match"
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


# =====================================
# PAGE CONTROLLER
# =====================================

def render_overview():

    historical = get_historical_analysis()

    if historical.empty:
        st.warning("No performance data available.")
        return

    year = render_page_header(historical)

    period = "2020–2026" if year is None else str(year)

    filtered = (
        historical
        if year is None
        else historical[historical["season"] == year]
    )

    summary = summarize_performance(filtered)

    render_summary_cards(summary)

    if year is None:

        render_record_bar(
            summary["wins"],
            summary["draws"],
            summary["losses"]
        )

        render_historical_chart(historical)

        with render_panel_row(
            "overview_historical"
        ) as (left, right):

            with left:
                render_conference_transition()

            with right:
                render_venue_performance(year, period)

        render_top_contributors(year, period)
        render_season_records(historical)

    else:

        with render_panel_row(
            "overview_season"
        ) as (left, right):

            with left:
                render_season_summary(summary, year)

            with right:
                render_venue_performance(year, period)

        render_top_contributors(year, period)


# =====================================
# PAGE HEADER
# =====================================

def render_page_header(historical):

    seasons = ["All seasons"] + sorted(
        historical["season"].unique().tolist(),
        reverse=True
    )

    title_col, filter_col = st.columns(
        [4, 1],
        vertical_alignment="center"
    )

    with title_col:
        st.subheader("Performance Overview")

    with filter_col:

        selected = st.selectbox(
            "Season",
            seasons,
            key="overview_season",
            label_visibility="collapsed"
        )

    return (
        None if selected == "All seasons"
        else int(selected)
    )


# =====================================
# GENERAL PERFORMANCE
# =====================================

def summarize_performance(data):

    fields = [
        "matches_played",
        "wins",
        "draws",
        "losses",
        "goals_for",
        "goals_against"
    ]

    return {
        field: int(data[field].sum())
        for field in fields
    }


def render_summary_cards(summary):

    render_kpi_group([
        ("Played", summary["matches_played"]),
        ("Won", summary["wins"], "success"),
        ("Drawn", summary["draws"], "neutral"),
        ("Lost", summary["losses"], "danger"),
        ("Goals For", summary["goals_for"]),
        ("Goals Against", summary["goals_against"])
    ])


# =====================================
# HISTORICAL PERFORMANCE
# =====================================

def render_historical_chart(historical):

    with render_panel(
        "Season Performance",
        subtitle="Historical win percentage · 2020–2026",
        size="large",
        key="season_performance"
    ):

        st.altair_chart(
            season_performance_chart(historical),
            width="stretch"
        )


# =====================================
# SINGLE SEASON PERFORMANCE
# =====================================

def render_season_summary(summary, year):

    with render_panel(
        "Season Performance",
        subtitle=f"Match results · {year}",
        size="large",
        key="season_summary"
    ):

        st.altair_chart(
            season_record_chart(
                summary["wins"],
                summary["draws"],
                summary["losses"]
            ),
            width="stretch"
        )

        matches = summary["matches_played"]

        if matches == 0:
            return

        gf = summary["goals_for"] / matches
        ga = summary["goals_against"] / matches

        ppm = (
            3 * summary["wins"] + summary["draws"]
        ) / matches

        render_kpi_group([
            ("Goals / Match", f"{gf:.2f}"),
            ("GA / Match", f"{ga:.2f}"),
            ("Points / Match", f"{ppm:.2f}")
        ])


# =====================================
# CONFERENCE TRANSITION
# =====================================

def render_conference_transition():

    transition = get_transition_analysis()

    with render_panel(
        "Conference Transition",
        subtitle="Historical comparison · All competitions",
        size="large",
        key="conference_transition"
    ):

        for _, row in transition.iterrows():

            color = (
                "blue"
                if row["conference_era"] == "Conference USA"
                else "orange"
            )

            render_stat_bar(
                label=row["conference_era"],
                percentage=row["win_percentage"],
                description=(
                    f"{row['matches_played']} matches · "
                    f"{row['points_per_match']:.2f} PPM"
                ),
                color=color
            )

        st.caption(
            "UTSA joined the American Conference in 2023."
        )


# =====================================
# VENUE PERFORMANCE
# =====================================

def render_venue_performance(year, period):

    venues = get_venue_analysis(year)

    with render_panel(
        "Venue Performance",
        subtitle=f"Win percentage by venue · {period}",
        size="large",
        key="venue_performance"
    ):

        for venue in ["Home", "Away", "Neutral"]:

            if venues.empty:
                records = venues
            else:
                records = venues[
                    venues["venue"] == venue
                ]

            if records.empty:

                st.markdown(f"**{venue}**")
                st.caption("No matches recorded.")
                continue

            row = records.iloc[0]

            render_stat_bar(
                label=venue,
                percentage=row["win_percentage"],
                description=(
                    f"{row['matches_played']} matches · "
                    f"{row['wins']}W "
                    f"{row['draws']}D "
                    f"{row['losses']}L"
                ),
                color="orange"
            )


# =====================================
# PLAYER PERFORMANCE
# =====================================

def render_top_contributors(year, period):

    players = get_players_analysis(year)

    with render_panel(
        "Top Contributors",
        subtitle=f"Goals + Assists · {period}",
        size="large",
        key="top_contributors"
    ):

        if players.empty:
            st.info("No player data available.")
            return

        st.altair_chart(
            contributor_chart(players),
            width="stretch"
        )


# =====================================
# HISTORICAL SEASON RECORDS
# =====================================

def render_season_records(historical):

    with render_panel(
        "Season Records",
        subtitle="Complete historical performance",
        size="large",
        key="season_records"
    ):

        render_table(
            historical.sort_values(
                "season",
                ascending=False
            ),
            RECORD_COLUMNS,
            labels=RECORD_LABELS,
            column_config={
                "PPM": st.column_config.NumberColumn(
                    format="%.2f"
                )
            }
        )

        st.caption(
            "MP: Matches Played | W: Wins | "
            "D: Draws | L: Losses | GF: Goals For | "
            "GA: Goals Against | GD: Goal Difference | "
            "PPM: Points per Match"
        )