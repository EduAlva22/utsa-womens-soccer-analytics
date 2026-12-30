import streamlit as st
from html import escape


def render_kpi(label, value, color="default"):

    allowed_colors = {
        "default": "kpi-default",
        "success": "kpi-success",
        "danger": "kpi-danger",
        "neutral": "kpi-neutral",
        "orange": "kpi-orange",
        "yellow": "kpi-yellow"
    }
    
    color_class = allowed_colors.get(
        color, "kpi-default"
    )

    st.html(f"""
        <div class="kpi-card">
            <div class="kpi-label">
                {escape(str(label))}
            </div>
            <div class="kpi-value {color_class}">
                {escape(str(value))}
            </div>
        </div>
    """)


def render_record_bar(wins, draws, losses):

    total = wins + draws + losses

    if total == 0:
        st.info("No matches available.")
        return

    win_pct = wins / total * 100
    draw_pct = draws / total * 100
    loss_pct = losses / total * 100

    st.html(f"""
        <div class="record-card">

            <div class="record-header">
                <span>Overall record</span>
                <span>{win_pct:.2f}% win rate</span>
            </div>

            <div class="record-bar">

                <div class="record-win"
                     style="width:{win_pct}%">
                    {wins if wins else ""}
                </div>

                <div class="record-draw"
                     style="width:{draw_pct}%">
                    {draws if draws else ""}
                </div>

                <div class="record-loss"
                     style="width:{loss_pct}%">
                    {losses if losses else ""}
                </div>

            </div>

            <div class="record-legend">

                <span class="record-legend-item">
                    <span class="legend-dot record-win"></span>
                    Wins ({win_pct:.1f}%)
                </span>

                <span class="record-legend-item">
                    <span class="legend-dot record-draw"></span>
                    Draws ({draw_pct:.1f}%)
                </span>

                <span class="record-legend-item">
                    <span class="legend-dot record-loss"></span>
                    Losses ({loss_pct:.1f}%)
                </span>

            </div>

        </div>
    """)

def render_stat_bar(
    label,
    percentage,
    description=None,
    color="orange"
):

    colors = {
        "orange": "#F15A22",
        "blue": "#527BAF",
        "success": "#4ADE80",
        "danger": "#F87171",
        "neutral": "#94A3B8"
    }

    bar_color = colors.get(color, colors["orange"])

    percentage = float(percentage)

    if not 0 <= percentage <= 100:
        raise ValueError(
            "Percentage must be between 0 and 100."
        )

    description_html = ""

    if description:
        description_html = (
            f'<div class="stat-description">'
            f'{escape(str(description))}</div>'
        )

    st.html(f"""
        <div class="stat-item">

            <div class="stat-header">
                <span class="stat-label">
                    {escape(str(label))}
                </span>

                <span class="stat-value">
                    {percentage:.2f}%
                </span>
            </div>

            <div class="stat-track">
                <div class="stat-fill"
                     style="width:{percentage}%;
                            background-color:{bar_color};">
                </div>
            </div>

            {description_html}

        </div>
    """)


def render_kpi_group(metrics):

    if not metrics:
        return

    for column, metric in zip(
        st.columns(len(metrics)),
        metrics
    ):

        with column:
            render_kpi(*metric)