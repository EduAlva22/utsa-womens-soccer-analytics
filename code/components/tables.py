import streamlit as st
import pandas as pd

from utils.formatters import format_value


COLUMN_LABELS = {
    "season": "Season",
    "player": "Player",
    "opponent": "Opponent",
    "competition": "Competition",
    "competition_type": "Competition Type",
    "venue": "Venue",
    "match_date": "Date",
    "jersey_number": "#",
    "position": "Position",
    "height_inches": "Height",
    "academic_year": "Academic Year",
    "hometown": "Hometown",
    "high_school": "High School",
    "previous_school": "Previous School",
    "appearances": "Apps",
    "starts": "Starts",
    "started": "Started",
    "minutes_played": "Recorded Min",
    "minutes_coverage": "Min Coverage %",
    "goals": "G",
    "assists": "A",
    "goal_contributions": "G+A",
    "shots": "Shots",
    "shots_on_goal": "SOT",
    "shot_accuracy": "Accuracy %",
    "yellow_cards": "YC",
    "red_cards": "RC",
    "fouls": "Recorded Fouls",
    "fouls_coverage": "Foul Coverage %",
    "goalkeeper_appearances": "GK Apps",
    "goalkeeper_minutes": "GK Min",
    "saves": "Saves",
    "goals_against": "GA",
    "save_percentage": "Save %",
    "goals_per_90": "G/90",
    "assists_per_90": "A/90",
    "goals_against_per_90": "GA/90",
    "status": "Participation",
    "score": "Score",
    "result": "Result"
}


PERCENTAGE_COLUMNS = {
    "minutes_coverage",
    "fouls_coverage",
    "shot_accuracy",
    "save_percentage",
    "goal_conversion",
    "starting_rate",
    "win_percentage"
}


def render_table(data, columns=None, labels=None,
                 height=None, column_config=None):

    if data.empty:
        st.info("No records available.")
        return

    columns = list(data.columns) if columns is None else columns

    names = {
        **COLUMN_LABELS,
        **(labels or {})
    }

    records = data[columns].copy()

    config = {}

    for column in columns:

        label = names.get(column, column)

        if column in PERCENTAGE_COLUMNS:
            config[label] = st.column_config.NumberColumn(
                format="%.2f%%"
            )

        elif column.endswith(("_per_90", "_per_match")):
            config[label] = st.column_config.NumberColumn(
                format="%.2f"
            )

        elif column == "match_date":
            config[label] = st.column_config.DateColumn(
                format="YYYY-MM-DD"
            )

    records = records.rename(columns=names)

    options = {
        "hide_index": True,
        "width": "stretch",
        "column_config": {
            **config,
            **(column_config or {})
        }
    }

    if height is not None:
        options["height"] = min(
            height,
            40 + len(records) * 35
        )

    st.dataframe(records, **options)


def render_stat_table(summary, fields):

    records = [
        {
            "Statistic": label,
            "Value": format_value(
                summary.get(key),
                decimals,
                suffix
            )
        }
        for label, key, decimals, suffix in fields
    ]

    render_table(pd.DataFrame(records))