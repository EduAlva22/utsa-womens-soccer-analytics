import pandas as pd


def format_value(value, decimals=0, suffix=""):

    if pd.isna(value):
        return "N/A"

    return f"{float(value):,.{decimals}f}{suffix}"


def format_height(value):

    if pd.isna(value):
        return "N/A"

    feet, inches = divmod(int(value), 12)

    return f"{feet}' {inches}\""


def display_text(value):

    if pd.isna(value) or value == "":
        return "Not available"

    return str(value)


def format_score(goals_for, goals_against):

    if pd.isna(goals_for) or pd.isna(goals_against):
        return "N/A"

    return f"{int(goals_for)}–{int(goals_against)}"