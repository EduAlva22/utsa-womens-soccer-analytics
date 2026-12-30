import streamlit as st
import pandas as pd

from components.panels import render_panel

from repositories.player_repository import (
    get_players,
    get_player_profile,
    get_player_roster_history
)

from services.player_service import (
    save_player_profile,
    save_player_roster
)


def input_value(value):
    return "" if pd.isna(value) else str(value)


def render_management():

    st.subheader("Management")

    st.caption(
        "Manage player profiles and season-specific "
        "roster information."
    )

    players = get_players()

    if not players:
        st.info("No players available.")
        return

    options = {
        row["player_id"]: row["full_name"]
        for row in players
    }

    player_id = st.selectbox(
        "Select player",
        list(options),
        format_func=lambda value: options[value],
        key="management_player"
    )

    profile = get_player_profile(player_id)
    history = get_player_roster_history(player_id)

    if profile is None:
        st.warning("Player not found.")
        return

    render_profile_editor(profile)
    render_roster_editor(history)

    st.caption(
        "Match statistics cannot be modified "
        "through this interface."
    )


def render_profile_editor(profile):

    player_id = profile["player_id"]

    with render_panel(
        "Player Information",
        subtitle="Edit general player attributes",
        key="management_profile"
    ):

        with st.form(key=f"profile_form_{player_id}"):

            full_name = st.text_input(
                "Full Name",
                value=input_value(profile["full_name"]),
                max_chars=200
            )

            col1, col2 = st.columns(2)

            with col1:
                position = st.text_input(
                    "Preferred Position",
                    value=input_value(
                        profile["preferred_position"]
                    ),
                    max_chars=60
                )

            with col2:
                nationality = st.text_input(
                    "Nationality",
                    value=input_value(profile["nationality"]),
                    max_chars=100
                )

            submitted = st.form_submit_button(
                "Save Player Profile",
                type="primary"
            )

            if submitted:
                try:
                    save_player_profile(
                        int(player_id),
                        full_name,
                        position,
                        nationality
                    )

                except ValueError as error:
                    st.error(str(error))

                except Exception:
                    st.error(
                        "Unable to save the player profile. "
                        "The database operation failed."
                    )

                else:
                    st.toast(
                        "Player profile updated successfully.",
                        icon="✅"
                    )


def render_roster_editor(history):

    with render_panel(
        "Season Roster",
        subtitle="Edit season-specific player attributes",
        key="management_roster"
    ):

        if not history:
            st.info("No roster history available.")
            return

        options = {
            row["season"]: row
            for row in history
        }

        player_id = history[0]["player_id"]

        year = st.selectbox(
            "Roster season",
            sorted(options, reverse=True),
            key=f"management_roster_season_{player_id}"
        )

        roster = options[year]

        with st.form(
            key=f"roster_form_{player_id}_{year}"
        ):

            col1, col2 = st.columns(2)

            with col1:
                jersey = st.text_input(
                    "Jersey Number",
                    value=input_value(roster["jersey_number"]),
                    max_chars=2
                )

                height = st.number_input(
                    "Height (inches)",
                    min_value=1,
                    step=1,
                    value=(
                        None
                        if pd.isna(roster["height_inches"])
                        else int(roster["height_inches"])
                    )
                )

            with col2:
                position = st.text_input(
                    "Position",
                    value=input_value(roster["position"]),
                    max_chars=60
                )

                academic_year = st.text_input(
                    "Academic Year",
                    value=input_value(roster["academic_year"]),
                    max_chars=30
                )

            hometown = st.text_input(
                "Hometown",
                value=input_value(roster["hometown"]),
                max_chars=150
            )

            high_school = st.text_input(
                "High School",
                value=input_value(roster["high_school"]),
                max_chars=200
            )

            previous_school = st.text_input(
                "Previous School",
                value=input_value(roster["previous_school"]),
                max_chars=200
            )

            submitted = st.form_submit_button(
                "Save Roster Information",
                type="primary"
            )

            if submitted:
                try:
                    save_player_roster(
                        int(roster["team_id"]),
                        int(roster["season_id"]),
                        int(roster["player_id"]),
                        jersey,
                        position,
                        height,
                        academic_year,
                        hometown,
                        high_school,
                        previous_school
                    )

                except ValueError as error:
                    st.error(str(error))

                except Exception:
                    st.error(
                        "Unable to save roster information. "
                        "The database operation failed."
                    )

                else:
                    st.toast(
                        "Roster information updated successfully.",
                        icon="✅"
                    )