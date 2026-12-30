import base64
from pathlib import Path
from html import escape

import pandas as pd
import streamlit as st


LOGOS_DIR = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "logos"
)


def get_team_logo(team_id, team_name):

    path = LOGOS_DIR / f"{int(team_id)}.png"

    if path.is_file():

        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        return (
            f'<img class="scoreboard-logo" '
            f'src="data:image/png;base64,{encoded}" '
            f'alt="{escape(str(team_name))}">'
        )

    initials = "".join(
        word[0] for word in str(team_name).split()
    )[:3].upper()

    return (
        f'<div class="scoreboard-logo-fallback">'
        f'{escape(initials)}</div>'
    )


def get_match_outcome(match):

    penalties_for = match["penalties_for"]
    penalties_against = match["penalties_against"]

    if pd.notna(penalties_for) and pd.notna(penalties_against):

        if penalties_for > penalties_against:
            return "UTSA wins on penalties", "success"

        if penalties_for < penalties_against:
            return "UTSA loses on penalties", "danger"

    outcomes = {
        "W": ("UTSA Victory", "success"),
        "D": ("Draw", "neutral"),
        "L": ("UTSA Defeat", "danger")
    }

    return outcomes.get(
        match["result"],
        ("Final Result", "neutral")
    )


def render_scoreboard(match, teams):

    utsa = teams.iloc[0]
    opponent = teams.iloc[1]

    utsa_logo = get_team_logo(
        utsa["team_id"], utsa["team_name"]
    )

    opponent_logo = get_team_logo(
        opponent["team_id"],
        opponent["team_name"]
    )

    outcome, color = get_match_outcome(match)

    status = (
        "FINAL · AFTER EXTRA TIME"
        if pd.notna(match["overtime_indicator"])
        and bool(match["overtime_indicator"])
        else "FULL TIME"
    )

    date = pd.to_datetime(
        match["match_date"]
    ).strftime("%B %d, %Y")

    penalties = ""

    if (
        pd.notna(match["penalties_for"])
        and pd.notna(match["penalties_against"])
    ):

        penalties = f"""
            <div class="scoreboard-penalties">
                Penalties:
                {int(match['penalties_for'])}
                –
                {int(match['penalties_against'])}
            </div>
        """

    location = ", ".join(
        str(match[field])
        for field in ["city", "state", "country"]
        if pd.notna(match[field])
    )

    stadium = (
        str(match["stadium_name"])
        if pd.notna(match["stadium_name"])
        else "Stadium not available"
    )

    venue = str(match["venue"])

    st.html(f"""
        <div class="scoreboard">

            <div class="scoreboard-competition">
                {escape(str(match["competition"]))}
            </div>

            <div class="scoreboard-date">
                {escape(date)}
            </div>

            <div class="scoreboard-main">

                <div class="scoreboard-team">

                    {utsa_logo}

                    <div class="scoreboard-team-name">
                        UTSA
                    </div>

                </div>

                <div class="scoreboard-center">

                    <div class="scoreboard-status">
                        {status}
                    </div>

                    <div class="scoreboard-score">
                        {int(match["goals_for"])}
                        <span>–</span>
                        {int(match["goals_against"])}
                    </div>

                    {penalties}

                    <div class="scoreboard-outcome outcome-{color}">
                        {escape(outcome)}
                    </div>

                </div>

                <div class="scoreboard-team">

                    {opponent_logo}

                    <div class="scoreboard-team-name">
                        {escape(str(opponent["team_name"]))}
                    </div>

                </div>

            </div>

            <div class="scoreboard-footer">

                <div class="scoreboard-stadium">
                    {escape(stadium)}
                </div>

                <div class="scoreboard-location">
                    {escape(location or "Location not available")}
                    · {escape(venue)}
                </div>

            </div>

        </div>
    """)