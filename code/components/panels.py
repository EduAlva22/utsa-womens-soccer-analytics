import streamlit as st

from contextlib import contextmanager
from html import escape


PANEL_HEIGHTS = {
    "small": 280,
    "medium": 380,
    "large": None
}


@contextmanager
def render_panel(
    title,
    subtitle=None,
    size="large",
    key=None
):

    if size not in PANEL_HEIGHTS:
        raise ValueError(f"Invalid panel size: {size}")

    height = PANEL_HEIGHTS[size]

    options = {
        "border": False,
        "key": f"panel_{key}" if key else None
    }

    if height is not None:
        options["height"] = height

    with st.container(**options):

        st.html(f"""
            <div class="panel-header">
                <div class="panel-title">
                    {escape(str(title))}
                </div>
                {
                    f'<div class="panel-subtitle">'
                    f'{escape(str(subtitle))}</div>'
                    if subtitle else ""
                }
            </div>
        """)

        yield


@contextmanager
def render_panel_row(key, widths=2):

    with st.container(
        key=f"equal_panel_row_{key}"
    ):

        columns = st.columns(
            widths,
            vertical_alignment="top"
        )

        yield columns