import pandas as pd

from repositories.team_repository import (
    get_season_performance,
    get_conference_transition,
    get_venue_performance
)

from repositories.player_repository import (
    get_player_performance
)

from repositories.match_repository import (
    get_opponent_performance
)

from decimal import Decimal
from repositories.team_repository import get_team_statistics

from repositories.player_repository import (
    get_player_season_statistics
)

from repositories.player_repository import (
    get_player_match_history
)


def prepare_dataframe(records):

    df = pd.DataFrame(
        [dict(record) for record in records]
    )

    for column in df.columns:

        if df[column].map(
            lambda value: isinstance(value, Decimal)
        ).any():

            df[column] = pd.to_numeric(
                df[column],
                errors="raise"
            )

    return df


def get_historical_analysis():

    df = prepare_dataframe(
        get_season_performance()
    )

    if not df.empty:

        df["win_percentage"] = df[
            "win_percentage"
        ].astype(float)

        df["goals_per_match"] = (
            df["goals_for"] / df["matches_played"]
        ).round(2)

        df["goals_conceded_per_match"] = (
            df["goals_against"] / df["matches_played"]
        ).round(2)

        df["points_per_match"] = (
            (df["wins"] * 3 + df["draws"])
            / df["matches_played"]
        ).round(2)

        df["conference_era"] = df["season"].apply(
            lambda year:
                "Conference USA" if year < 2023
                else "American Conference"
        )

    return df

def get_transition_analysis():

    return prepare_dataframe(
        get_conference_transition()
    )


def get_venue_analysis(year=None):

    return prepare_dataframe(
        get_venue_performance(year)
    )


def get_players_analysis(year=None):

    df = prepare_dataframe(
        get_player_performance(year)
    )

    if not df.empty:

        df["minutes_coverage"] = (
            100 * df["appearances_with_minutes"]
            / df["appearances"]
        ).round(2)

        df["fouls_coverage"] = (
            100 * df["appearances_with_fouls"]
            / df["appearances"]
        ).round(2)

    return df


def get_opponents_analysis(year=None):

    return prepare_dataframe(
        get_opponent_performance(year)
    )


def get_team_analysis(year=None, match_scope="All matches"):

    record = get_team_statistics(
        year=year,
        match_scope=match_scope
    )

    if not record:
        return pd.DataFrame()

    return prepare_dataframe([record])


def get_player_season_analysis(player_id):

    df = prepare_dataframe(
        get_player_season_statistics(player_id)
    )

    if not df.empty:

        df["minutes_coverage"] = (
            100 * df["appearances_with_minutes"]
            / df["appearances"]
        ).round(2)

        df["fouls_coverage"] = (
            100 * df["appearances_with_fouls"]
            / df["appearances"]
        ).round(2)

        valid_minutes = (
            (df["minutes_coverage"] == 100)
            & (df["minutes_played"] > 0)
        )

        df["goals_per_90"] = (
            90 * df["goals"]
            / df["minutes_played"].where(valid_minutes)
        ).round(2)

        df["assists_per_90"] = (
            90 * df["assists"]
            / df["minutes_played"].where(valid_minutes)
        ).round(2)

    return df


def get_player_match_analysis(player_id, year=None):

    records = get_player_match_history(
        player_id,
        year
    )

    df = prepare_dataframe(records)

    if df.empty:
        return df

    numeric_columns = [
        "minutes_played",
        "goals",
        "assists",
        "shots",
        "shots_on_goal",
        "fouls",
        "yellow_cards",
        "red_cards",
        "saves",
        "goals_against",
        "goalkeeper_minutes"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df["match_date"] = pd.to_datetime(
        df["match_date"]
    )

    df["goal_contributions"] = (
        df["goals"] + df["assists"]
    )

    return df

def summarize_player_matches(df):

    if df.empty:
        return {}

    appearances = len(df)

    starts = int(
        df["started"].eq(True).sum()
    )

    summary = {
        "appearances": appearances,
        "starts": starts,

        "starting_rate": round(
            100 * starts / appearances, 2
        )
    }

    # Aggregate recorded statistics

    columns = [
        "minutes_played",
        "goals",
        "assists",
        "goal_contributions",
        "shots",
        "shots_on_goal",
        "fouls",
        "yellow_cards",
        "red_cards",
        "saves",
        "goals_against",
        "goalkeeper_minutes"
    ]

    for column in columns:

        summary[column] = df[column].sum(
            min_count=1
        )

    # Data coverage

    summary["minutes_coverage"] = round(
        100 * df["minutes_played"].notna().sum()
        / appearances,
        2
    )

    summary["fouls_coverage"] = round(
        100 * df["fouls"].notna().sum()
        / appearances,
        2
    )

    # Safe division

    def calculate_ratio(numerator, denominator,
                        multiplier=1):

        if (
            pd.isna(numerator)
            or pd.isna(denominator)
            or denominator <= 0
        ):
            return float("nan")

        return round(
            multiplier * numerator / denominator,
            2
        )

    # Attacking efficiency

    summary["shot_accuracy"] = calculate_ratio(
        summary["shots_on_goal"],
        summary["shots"],
        100
    )

    summary["goal_conversion"] = calculate_ratio(
        summary["goals"],
        summary["shots"],
        100
    )

    # Per-90 metrics

    complete_minutes = (
        df["minutes_played"].notna().all()
    )

    valid_minutes = (
        summary["minutes_played"]
        if complete_minutes
        else float("nan")
    )

    summary["minutes_per_match"] = calculate_ratio(
        valid_minutes,
        appearances
    )

    for column in [
        "goals",
        "assists",
        "shots",
        "yellow_cards",
        "red_cards"
    ]:

        complete_statistic = df[column].notna().all()

        summary[f"{column}_per_90"] = calculate_ratio(
            summary[column],
            valid_minutes if complete_statistic
            else float("nan"),
            90
        )

    summary["fouls_per_90"] = calculate_ratio(
        summary["fouls"],
        valid_minutes
        if df["fouls"].notna().all()
        else float("nan"),
        90
    )

    # Goalkeeper statistics

    summary["goalkeeper_appearances"] = int(
        df["goalkeeper_minutes"].notna().sum()
    )

    summary["save_percentage"] = calculate_ratio(
        summary["saves"],
        summary["saves"] + summary["goals_against"],
        100
    )

    summary["goals_against_per_90"] = calculate_ratio(
        summary["goals_against"],
        summary["goalkeeper_minutes"],
        90
    )

    return summary


def get_player_context_analysis(df, group_by):

    allowed_groups = [
        "season",
        "venue",
        "competition",
        "competition_type",
        "opponent"
    ]

    if group_by not in allowed_groups:
        raise ValueError("Invalid grouping field.")

    if df.empty:
        return pd.DataFrame()

    records = []

    for name, group in df.groupby(group_by):

        summary = summarize_player_matches(group)

        summary[group_by] = name

        records.append(summary)

    return pd.DataFrame(records)


if __name__ == "__main__":

    df = get_player_match_analysis(91, 2022)

    summary = summarize_player_matches(df)

    print("\nPLAYER SUMMARY")
    print("-" * 50)

    for key, value in summary.items():

        print(f"{key}: {value}")

    # Venue analysis

    venue = get_player_context_analysis(
        df,
        "venue"
    )

    print("\nVENUE ANALYSIS")

    print(venue[[
        "venue",
        "appearances",
        "goals",
        "assists",
        "yellow_cards",
        "red_cards"
    ]].to_string(index=False))

    # Competition analysis

    competition = get_player_context_analysis(
        df,
        "competition_type"
    )

    print("\nCOMPETITION ANALYSIS")

    print(competition[[
        "competition_type",
        "appearances",
        "goals",
        "assists",
        "yellow_cards"
    ]].to_string(index=False))

    # General rankings

    players = get_players_analysis(2025)

    print("\nYELLOW CARD RANKING - 2025")

    print(
        players[[
            "player",
            "appearances",
            "yellow_cards",
            "red_cards",
            "fouls"
        ]]
        .sort_values(
            "yellow_cards",
            ascending=False
        )
        .head(10)
        .to_string(index=False)
    )