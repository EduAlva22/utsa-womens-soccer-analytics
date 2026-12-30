import streamlit as st

from components.cards import render_kpi_group
from components.panels import render_panel
from components.tables import render_table
from components.filters import (
    render_season_filter,
    render_category_filter,
    apply_filters
)

from utils.formatters import format_height

from repositories.player_repository import (
    get_season_roster,
    get_players
)

from services.analytics_service import (
    get_players_analysis,
    prepare_dataframe
)

from views.players.rankings import render_player_rankings


HISTORICAL_COLUMNS = [
    "player", "position", "appearances", "starts",
    "minutes_played", "goals", "assists", "status"
]

SEASON_COLUMNS = [
    "jersey_number", "player", "position", "height_inches",
    "academic_year", "appearances", "starts",
    "minutes_played", "goals", "assists", "status"
]


def load_roster(year, players):

    if year is not None:
        return prepare_dataframe(get_season_roster(year))

    roster = prepare_dataframe(get_players()).rename(columns={
        "full_name": "player",
        "preferred_position": "position"
    })

    if roster.empty:
        return roster

    statistics = [
        "appearances", "starts", "minutes_played",
        "goals", "assists"
    ]

    if not players.empty:
        roster = roster.merge(
            players[["player_id"] + statistics],
            on="player_id",
            how="left"
        )
    else:
        for column in statistics:
            roster[column] = None

    for column in ["appearances", "starts"]:
        roster[column] = roster[column].fillna(0).astype(int)

    return roster


def render_roster():

    title_col, filter_col = st.columns(
        [4, 1], vertical_alignment="center"
    )

    with title_col:
        st.subheader("Squad & Rankings")

    with filter_col:
        year = render_season_filter(
            key="roster_season",
            collapsed=True
        )

    players = get_players_analysis(year)
    roster = load_roster(year, players)

    if roster.empty:
        st.info("No roster available.")
        return

    registered = len(roster)
    active = int((roster["appearances"] > 0).sum())

    render_kpi_group([
        ("Registered Players", registered),
        ("With Appearances", active, "success"),
        ("Without Appearances", registered - active, "neutral"),
        ("Total Appearances", f"{roster['appearances'].sum():,}")
    ])

    render_roster_table(roster, year)

    st.subheader(
        "Historical Player Rankings"
        if year is None
        else f"{year} Player Rankings"
    )

    render_player_rankings(players)


def render_roster_table(roster, year):

    roster = roster.copy()

    roster["status"] = roster["appearances"].apply(
        lambda value: "Played" if value > 0 else "No appearances"
    )

    title = "Historical Players" if year is None else f"{year} Roster"

    with render_panel(
        title=title,
        subtitle="Registered players and recorded performance",
        size="large",
        key="season_roster"
    ):

        col1, col2, col3 = st.columns(3)

        with col1:
            position = render_category_filter(
                roster, "position", "Position",
                key=f"roster_position_{year}",
                all_label="All positions"
            )

        with col2:
            status = render_category_filter(
                roster, "status", "Participation",
                key=f"roster_participation_{year}",
                all_label="All players"
            )

        with col3:
            search = st.text_input(
                "Search player", key="roster_search"
            )

        filtered = apply_filters(roster, {
            "position": position,
            "status": status
        })

        if search.strip():
            filtered = filtered[
                filtered["player"].str.contains(
                    search.strip(), case=False,
                    regex=False, na=False
                )
            ].copy()

        if year is None:
            render_table(
                filtered,
                HISTORICAL_COLUMNS,
                labels={"position": "Preferred Position"},
                height=430
            )

            st.caption(
                "Historical records show unique players. "
                "Select a season for roster-specific attributes."
            )

        else:
            filtered["height_inches"] = (
                filtered["height_inches"].apply(format_height)
            )

            render_table(filtered, SEASON_COLUMNS, height=430)

        st.caption(
            f"Showing {len(filtered)} of {len(roster)} players."
        )