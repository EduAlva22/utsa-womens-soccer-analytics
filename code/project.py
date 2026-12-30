from pathlib import Path

import streamlit as st

from components.navigation import (
    render_header,
    render_navigation
)

from views.overview import render_overview
from views.team_analysis import render_team_analysis
from views.player_analysis import render_player_analysis
from views.matches import render_matches
from views.opponents import render_opponents
from views.competitions import render_competitions
from views.management import render_management

# Application configuration

st.set_page_config(
    page_title="UTSA Soccer Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent


def load_css():

    styles_dir = BASE_DIR / "assets" / "styles"

    files = [
        "theme.css",
        "layout.css",
        "components.css",
        "widgets.css",
        "match.css"
    ]

    css = "\n".join(
        (styles_dir / filename).read_text(
            encoding="utf-8"
        )
        for filename in files
    )

    st.html(f"<style>{css}</style>")


def main():

    load_css()

    render_header()

    selected_page = render_navigation()

    if selected_page == "Overview":

        render_overview()

    elif selected_page == "Team":

        render_team_analysis()

    elif selected_page == "Players":

        render_player_analysis()

    elif selected_page == "Matches":

        render_matches()

    elif selected_page == "Opponents":

        render_opponents()

    elif selected_page == "Competitions":

        render_competitions()

    elif selected_page == "Management":

        render_management()


if __name__ == "__main__":
    main()