from services.analytics_service import prepare_dataframe
from utils.formatters import format_score

from repositories.match_repository import (
    get_matches,
    get_match_team_statistics,
    get_match_player_statistics
)


def get_match_catalog(year=None):

    df = prepare_dataframe(get_matches(year))

    if df.empty:
        return df

    df["score"] = [
        format_score(gf, ga)
        for gf, ga in zip(df["goals_for"], df["goals_against"])
    ]

    return df


def get_match_details(match_id):

    teams = prepare_dataframe(
        get_match_team_statistics(match_id)
    )

    players = prepare_dataframe(
        get_match_player_statistics(match_id)
    )

    return teams, players

