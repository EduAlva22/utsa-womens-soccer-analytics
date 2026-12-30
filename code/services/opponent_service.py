import pandas as pd

from repositories.match_repository import (
    get_head_to_head_statistics
)

from services.analytics_service import (
    get_opponents_analysis
)

from services.match_service import get_match_catalog


def get_opponent_rankings(year=None):

    df = get_opponents_analysis(year)

    if df.empty:
        return df

    df["goals_per_match"] = (
        df["goals_for"] / df["matches_played"]
    ).round(2)

    df["goals_conceded_per_match"] = (
        df["goals_against"] / df["matches_played"]
    ).round(2)

    df["points_per_match"] = (
        (3 * df["wins"] + df["draws"])
        / df["matches_played"]
    ).round(2)

    return df


def get_head_to_head(team_id, opponent, year=None):

    matches = get_match_catalog(year)

    matches = matches[
        matches["opponent"] == opponent
    ].copy()

    statistics = get_head_to_head_statistics(
        team_id, year
    )

    return matches, dict(statistics)


def summarize_encounters(matches):

    if matches.empty:
        return {}

    played = len(matches)
    wins = int(matches["result"].eq("W").sum())
    draws = int(matches["result"].eq("D").sum())
    losses = int(matches["result"].eq("L").sum())

    gf = matches["goals_for"].sum(min_count=1)
    ga = matches["goals_against"].sum(min_count=1)

    return {
        "matches_played": played,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "goals_for": gf,
        "goals_against": ga,
        "goal_difference": gf - ga,
        "win_percentage": round(100 * wins / played, 2),
        "points_per_match": round(
            (3 * wins + draws) / played, 2
        )
    }


def get_encounter_groups(matches, group_by):

    if group_by not in [
        "season", "venue", "competition_type"
    ]:
        raise ValueError("Invalid grouping field.")

    records = []

    for name, group in matches.groupby(group_by):

        records.append({
            group_by: name,
            **summarize_encounters(group)
        })

    return pd.DataFrame(records)


