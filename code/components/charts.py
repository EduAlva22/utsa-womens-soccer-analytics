import altair as alt
import streamlit as st

ORANGE = "#F15A22"
BLUE = "#527BAF"
TEXT = "#F5F7FA"
MUTED = "#A7B5C7"
GRID = "#29384A"


def apply_chart_style(chart, height=280):

    return (
        chart.properties(
            height=height,
            background="transparent"
        )
        .configure_view(stroke=None)
        .configure_axis(
            labelColor=MUTED,
            titleColor=MUTED,
            gridColor=GRID,
            gridDash=[4, 4],
            domain=False,
            ticks=False,
            labelFontSize=13,
            titleFontSize=14,
            labelPadding=10,
            titlePadding=12
        )
        .configure_legend(
            labelColor=TEXT,
            titleColor=TEXT,
            labelFontSize=13,
            symbolSize=120,
            padding=12
        )
    )


def season_performance_chart(df):

    data = df.copy()

    data["win_label"] = data["win_percentage"].map(
        lambda value: f"{value:.1f}%"
    )

    base = alt.Chart(data).encode(

        x=alt.X(
            "season:O",
            title=None,
            sort="ascending",
            axis=alt.Axis(labelAngle=0),
            scale=alt.Scale(
                paddingInner=0.4,
                paddingOuter=0.3
            )
        ),

        y=alt.Y(
            "win_percentage:Q",
            title="Win Rate",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(
                values=[0, 20, 40, 60, 80, 100],
                labelExpr="datum.value + '%'"
            )
        )
    )

    bars = base.mark_bar(
        cornerRadiusTopLeft=5,
        cornerRadiusTopRight=5
    ).encode(

        color=alt.Color(
            "conference_era:N",
            scale=alt.Scale(
                domain=[
                    "Conference USA",
                    "American Conference"
                ],
                range=[BLUE, ORANGE]
            ),
            legend=alt.Legend(
                title=None,
                orient="bottom"
            )
        ),

        tooltip=[
            alt.Tooltip("season:O", title="Season"),
            alt.Tooltip("matches_played:Q", title="Matches"),
            alt.Tooltip("wins:Q", title="Wins"),
            alt.Tooltip("draws:Q", title="Draws"),
            alt.Tooltip("losses:Q", title="Losses"),
            alt.Tooltip("win_label:N", title="Win Rate")
        ]
    )

    labels = base.mark_text(
        dy=-14,
        color=TEXT,
        fontSize=15,
        fontWeight="bold"
    ).encode(
        text="win_label:N"
    )

    chart = bars + labels

    return apply_chart_style(chart, height=350)


def render_bar_chart(
    data,
    category,
    metric,
    title=None,
    color="#F15A22",
    horizontal=False,
    height=260,
    sort=None,
    label_angle=0,
    tooltip=None,
    bar_size=None,
    show_values=False,
    value_format=None
):

    if data.empty:
        st.info("No chart data available.")
        return

    category_axis = alt.Axis(
        labelAngle=label_angle,
        labelLimit=200
    )

    axis_options = {}

    if value_format == "d":
        axis_options = {
            "format": "d",
            "tickMinStep": 1,
            "tickCount": 8
        }

    elif value_format == ".1f":
        axis_options = {
            "format": ".1f",
            "tickCount": 6
        }

    metric_axis = alt.Axis(**axis_options)

    category_field = f"{category}:N"
    metric_field = f"{metric}:Q"

    base = alt.Chart(data)

    if horizontal:

        base = base.encode(
            y=alt.Y(
                category_field,
                title=None,
                sort=sort or "-x",
                axis=category_axis
            ),
            x=alt.X(
                metric_field,
                title=title,
                axis=metric_axis
            )
        )

    else:

        base = base.encode(
            x=alt.X(
                category_field,
                title=None,
                sort=sort,
                axis=category_axis
            ),
            y=alt.Y(
                metric_field,
                title=title,
                axis=metric_axis
            )
        )

    mark_options = {
        "color": color,
        "cornerRadiusEnd": 4
    }

    if bar_size is not None:
        mark_options["size"] = bar_size

    bars = base.mark_bar(**mark_options).encode(
        tooltip=tooltip or [
            category_field,
            metric_field
        ]
    )

    chart = bars

    if show_values:

        label_options = {
            "color": TEXT,
            "fontSize": 13,
            "fontWeight": "bold"
        }

        if horizontal:
            label_options.update({
                "align": "left",
                "dx": 6
            })

        else:
            label_options.update({
                "baseline": "bottom",
                "dy": -6
            })

        labels = base.mark_text(
            **label_options
        ).encode(
            text=alt.Text(
                metric_field,
                format=value_format or ".2f"
            )
        )

        chart = (bars + labels).properties(
            padding={
                "left": 5,
                "right": 45,
                "top": 25,
                "bottom": 5
            }
        )

    st.altair_chart(
        apply_chart_style(chart, height=height),
        width="stretch"
    )


def render_ranking_chart(
    data,
    metric,
    title,
    color="#F15A22"
):

    percentage_metrics = {
        "shot_accuracy",
        "save_percentage"
    }

    value_format = (
        ".1f"
        if metric in percentage_metrics
        else "d"
    )

    render_bar_chart(
        data=data,
        category="player",
        metric=metric,
        title=title,
        color=color,
        horizontal=True,
        height=max(180, len(data) * 38),
        bar_size=24,
        show_values=True,
        value_format=value_format,
        sort=data["player"].tolist(),
        tooltip=[
            alt.Tooltip("player:N", title="Player"),
            alt.Tooltip(
                f"{metric}:Q",
                title=title,
                format=value_format
            ),
            alt.Tooltip(
                "appearances:Q",
                title="Apps"
            )
        ]
    )


def season_record_chart(wins, draws, losses):

    total = wins + draws + losses

    data = [
        {"result": "Wins", "matches": wins},
        {"result": "Draws", "matches": draws},
        {"result": "Losses", "matches": losses}
    ]

    for row in data:
        row["percentage"] = (
            100 * row["matches"] / total
            if total > 0 else 0
        )

    base = alt.Chart(
        alt.Data(values=data)
    )

    donut = base.mark_arc(
        innerRadius=85,
        outerRadius=125,
        cornerRadius=4,
        padAngle=0.025
    ).encode(

        theta=alt.Theta(
            "matches:Q"
        ),

        color=alt.Color(
            "result:N",
            scale=alt.Scale(
                domain=["Wins", "Draws", "Losses"],
                range=["#21865B", "#64748B", "#B94B4B"]
            ),
            legend=alt.Legend(
                title=None,
                orient="bottom"
            )
        ),

        order=alt.Order(
            "result:N",
            sort="descending"
        ),

        tooltip=[
            alt.Tooltip("result:N", title="Result"),
            alt.Tooltip("matches:Q", title="Matches"),
            alt.Tooltip(
                "percentage:Q",
                title="Percentage",
                format=".2f"
            )
        ]
    )

    win_rate = 100 * wins / total if total else 0

    center = alt.Chart(
        alt.Data(values=[{
            "value": f"{win_rate:.1f}%"
        }])
    )

    value = center.mark_text(
        fontSize=34,
        fontWeight="bold",
        color=TEXT,
        dy=-8
    ).encode(
        text="value:N"
    )

    label = center.mark_text(
        text="Win Rate",
        fontSize=14,
        color=MUTED,
        dy=22
    )

    return apply_chart_style(
        donut + value + label,
        height=300
    )


def contributor_chart(data):

    players = data.head(5).copy()

    player_order = players["player"].tolist()

    chart_data = players.melt(
        id_vars=["player", "goal_contributions"],
        value_vars=["goals", "assists"],
        var_name="contribution",
        value_name="value"
    )

    chart_data["contribution"] = (
        chart_data["contribution"].str.capitalize()
    )

    chart_data["stack_order"] = (
        chart_data["contribution"].map({
            "Goals": 0,
            "Assists": 1
        })
    )

    bars = alt.Chart(chart_data).mark_bar(
        cornerRadiusEnd=4,
        size=24
    ).encode(

        y=alt.Y(
            "player:N",
            title=None,
            sort=player_order
        ),

        x=alt.X(
            "value:Q",
            title="Goal Contributions",
            stack="zero",
            axis=alt.Axis(
                format="d",
                tickMinStep=1,
                tickCount=8
            )
        ),

        color=alt.Color(
            "contribution:N",
            scale=alt.Scale(
                domain=["Goals", "Assists"],
                range=[ORANGE, BLUE]
            ),
            legend=alt.Legend(
                title=None,
                orient="bottom"
            )
        ),

        order=alt.Order(
            "stack_order:Q",
            sort="ascending"
        ),

        tooltip=[
            alt.Tooltip("player:N", title="Player"),
            alt.Tooltip("contribution:N", title="Metric"),
            alt.Tooltip("value:Q", title="Value"),
            alt.Tooltip(
                "goal_contributions:Q",
                title="Total"
            )
        ]
    )

    labels = alt.Chart(players).mark_text(
        align="left",
        dx=8,
        color=TEXT,
        fontWeight="bold",
        fontSize=14
    ).encode(

        y=alt.Y(
            "player:N",
            sort=player_order
        ),

        x=alt.X("goal_contributions:Q"),

        text=alt.Text(
            "goal_contributions:Q",
            format=".0f"
        )
    )

    return apply_chart_style(
        (bars + labels).properties(
            padding={
                "left": 5,
                "right": 35,
                "top": 10,
                "bottom": 5
            }
        ),
        height=280
    )

def render_conference_comparison_chart(
    data,
    category,
    metric,
    title
):

    conference_order = [
        "Conference USA",
        "American Conference"
    ]

    chart_data = data.dropna(
        subset=[metric]
    ).copy()

    if chart_data.empty:
        st.info("No comparison data available.")
        return

    is_percentage = metric in [
        "win_percentage",
        "shot_accuracy"
    ]

    is_decimal = (
        is_percentage
        or "_per_match" in metric
    )

    number_format = ".2f" if is_decimal else "d"

    chart_data["value_label"] = chart_data[metric].map(
        lambda value: (
            f"{value:,.2f}%"
            if is_percentage
            else f"{value:,.2f}"
            if is_decimal
            else f"{value:,.0f}"
        )
    )

    if is_percentage:

        scale = alt.Scale(domain=[0, 100])

        axis = alt.Axis(
            values=[0, 20, 40, 60, 80, 100],
            labelExpr="datum.value + '%'"
        )

    else:

        scale = alt.Scale(
            zero=True,
            nice=True
        )

        axis = alt.Axis(
            format=number_format,
            tickCount=6
        )

    base = alt.Chart(chart_data).encode(

        x=alt.X(
            f"{category}:N",
            title=None,
            sort=conference_order,
            axis=alt.Axis(labelAngle=0)
        ),

        y=alt.Y(
            f"{metric}:Q",
            title=title,
            scale=scale,
            axis=axis
        )
    )

    bars = base.mark_bar(
        size=76,
        cornerRadiusEnd=5
    ).encode(

        color=alt.Color(
            f"{category}:N",
            scale=alt.Scale(
                domain=conference_order,
                range=[BLUE, ORANGE]
            ),
            legend=None
        ),

        tooltip=[
            alt.Tooltip(
                f"{category}:N",
                title="Conference"
            ),
            alt.Tooltip(
                "value_label:N",
                title=title
            )
        ]
    )

    labels = base.mark_text(
        dy=-12,
        color=TEXT,
        fontSize=15,
        fontWeight="bold"
    ).encode(
        text="value_label:N"
    )

    chart = (bars + labels).properties(
        padding={
            "left": 5,
            "right": 5,
            "top": 25,
            "bottom": 5
        }
    )

    st.altair_chart(
        apply_chart_style(
            chart,
            height=300
        ),
        width="stretch"
    )