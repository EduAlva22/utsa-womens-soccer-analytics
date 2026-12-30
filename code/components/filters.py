import streamlit as st

from repositories.team_repository import get_seasons


def render_season_filter(
    key,
    seasons=None,
    include_all=True,
    label="Season",
    collapsed=False
):

    if seasons is None:
        seasons = [
            row["year"]
            for row in get_seasons()
        ]

    options = list(seasons)

    if include_all:
        options.insert(0, "All seasons")

    if not options:
        return None

    selection = st.selectbox(
        label,
        options,
        key=key,
        label_visibility=(
            "collapsed" if collapsed else "visible"
        )
    )

    return (
        None if selection == "All seasons"
        else int(selection)
    )


def render_category_filter(
    data,
    column,
    label,
    key,
    all_label="All"
):

    options = [all_label] + sorted(
        data[column].dropna().unique().tolist()
    )

    selection = st.selectbox(
        label,
        options,
        key=key
    )

    return (
        None if selection == all_label
        else selection
    )


def apply_filters(data, filters):

    result = data.copy()

    for column, value in filters.items():

        if value is not None:
            result = result[result[column] == value]

    return result