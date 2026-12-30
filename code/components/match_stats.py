from html import escape

import pandas as pd
import streamlit as st

from utils.formatters import format_value
from components.scoreboard import get_team_logo


def render_comparison_bars(
    left_name,
    right_name,
    statistics,
    left_team_id=None,
    right_team_id=None
):

    rows = []

    for label, left, right in statistics:

        is_percentage = "%" in label

        decimals = 2 if is_percentage else 0
        suffix = "%" if is_percentage else ""

        left_text = format_value(
            left, decimals, suffix
        )

        right_text = format_value(
            right, decimals, suffix
        )

        comparable = (
            pd.notna(left)
            and pd.notna(right)
        )

        left_width = 0
        right_width = 0

        if comparable:

            maximum = max(
                float(left),
                float(right),
                1
            )

            left_width = float(left) / maximum * 100
            right_width = float(right) / maximum * 100

        rows.append(f"""
            <div class="comparison-item">

                <div class="comparison-values">

                    <span class="comparison-value">
                        {escape(left_text)}
                    </span>

                    <span class="comparison-label">
                        {escape(label)}
                    </span>

                    <span class="comparison-value">
                        {escape(right_text)}
                    </span>

                </div>

                <div class="comparison-bars">

                    <div class="comparison-track left">
                        <div class="comparison-fill utsa"
                             style="width:{left_width}%">
                        </div>
                    </div>

                    <div class="comparison-track right">
                        <div class="comparison-fill opponent"
                             style="width:{right_width}%">
                        </div>
                    </div>

                </div>

            </div>
        """)

    left_logo = (
        get_team_logo(left_team_id, left_name)
        if left_team_id is not None
        else ""
    )

    right_logo = (
        get_team_logo(right_team_id, right_name)
        if right_team_id is not None
        else ""
    )

    st.html(f"""
        <div class="match-comparison">

            <div class="comparison-heading">

                <div class="comparison-team comparison-team-utsa">

                    {left_logo}
                    <span>{escape(str(left_name))}</span>

                </div>

                <div class="comparison-team comparison-team-opponent">

                    <span>{escape(str(right_name))}</span>
                    {right_logo}

                </div>

            </div>

            {''.join(rows)}

        </div>
    """)