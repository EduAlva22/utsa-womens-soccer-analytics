import streamlit as st
from streamlit_option_menu import option_menu


def render_header():

    st.markdown(
        """
        <div class="app-header">
            <div class="app-brand">UTSA ROADRUNNERS</div>
            <div class="app-title">Women's Soccer Analytics</div>
            <div class="app-subtitle">
                Performance Intelligence | 2020–2026
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_navigation():

    return option_menu(
        menu_title=None,

        options=[
            "Overview",
            "Team",
            "Players",
            "Matches",
            "Opponents",
            "Competitions",
            "Management"
        ],

        icons=[
            "speedometer2",
            "shield",
            "people",
            "calendar-event",
            "diagram-3",
            "trophy",
            "gear"
        ],

        default_index=0,
        orientation="horizontal",
        key="main_navigation",

        styles={
            "container": {
                "padding": "4px",
                "background-color": "#142132",
                "border-radius": "12px",
                "border": "1px solid #29384A"
            },

            "icon": {
                "font-size": "18px"
            },

            "nav-link": {
                "font-size": "13px",
                "font-weight": "500",
                "text-align": "center",
                "margin": "0px",
                "padding": "14px 6px",
                "color": "#F5F7FA",
                "--hover-color": "#1C2D42"
            },

            "nav-link-selected": {
                "background-color": "#0C2340",
                "color": "#F15A22",
                "border-bottom": "3px solid #F15A22",
                "font-weight": "600"
            }
        }
    )