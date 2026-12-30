import streamlit as st

from streamlit_option_menu import option_menu

from views.players.roster import render_roster

from views.players.profile import (
    render_individual_profile
)

from repositories.player_repository import get_players


def render_player_analysis():

    selected_section = option_menu(

        menu_title=None,

        options=[
            "Roster & Rankings",
            "Player Profile"
        ],

        icons=[
            "people",
            "person-vcard"
        ],

        orientation="horizontal",

        key="player_navigation",

        styles={
            "container": {
                "padding": "4px",
                "background-color": "#142132",
                "border-radius": "10px",
                "border": "1px solid #29384A"
            },

            "icon": {
                "font-size": "16px"
            },

            "nav-link": {
                "font-size": "14px",
                "text-align": "center",
                "margin": "0px",
                "padding": "10px",
                "color": "#F5F7FA",
                "--hover-color": "#1C2D42"
            },

            "nav-link-selected": {
                "background-color": "#0C2340",
                "color": "#F15A22",
                "border-bottom": "3px solid #F15A22"
            }
        }
    )

    if selected_section == "Roster & Rankings":

        render_roster()

    elif selected_section == "Player Profile":

        st.subheader("Individual Player Analysis")

        st.caption(
            "Explore a player's complete UTSA career."
        )

        registered = get_players()

        if registered:

            render_individual_profile(registered)

        else:

            st.info("No players available.")