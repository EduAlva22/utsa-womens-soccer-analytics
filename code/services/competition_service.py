from services.analytics_service import prepare_dataframe

from repositories.competition_repository import (
    get_competition_history,
    get_competition_performance
)


def get_competitions_history(year=None):

    return prepare_dataframe(
        get_competition_history(year)
    )


def get_competitions_analysis(competition_id=None, year=None):

    df = prepare_dataframe(
        get_competition_performance(competition_id, year)
    )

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

    df["shot_accuracy"] = (
        100 * df["shots_on_goal"]
        / df["shots"].where(df["shots"] > 0)
    ).round(2)

    return df


def summarize_competition(data):

    if data.empty:
        return {}

    columns = [
        "matches_played", "wins", "draws", "losses",
        "goals_for", "goals_against", "goal_difference",
        "shots", "opponent_shots", "shots_on_goal",
        "corners", "saves", "fouls",
        "yellow_cards", "red_cards", "clean_sheets"
    ]

    summary = {
        column: data[column].sum(min_count=1)
        for column in columns
    }

    played = summary["matches_played"]
    shots = summary["shots"]

    summary["win_percentage"] = round(
        100 * summary["wins"] / played, 2
    )

    summary["points_per_match"] = round(
        (3 * summary["wins"] + summary["draws"])
        / played, 2
    )

    summary["goals_per_match"] = round(
        summary["goals_for"] / played, 2
    )

    summary["goals_conceded_per_match"] = round(
        summary["goals_against"] / played, 2
    )

    summary["shot_accuracy"] = (
        round(100 * summary["shots_on_goal"] / shots, 2)
        if shots > 0 else None
    )

    return summary


def get_conference_comparison():

    data = get_competitions_analysis()

    if data.empty:
        return data

    regular = data[
        data["competition_type"] == "Conference Regular Season"
    ]

    records = []

    for name, group in regular.groupby("competition"):

        records.append({
            "competition": name,
            "seasons": group["season"].nunique(),
            **summarize_competition(group)
        })

    return prepare_dataframe(records)

if __name__ == "__main__":

    history = get_competitions_history()
    performance = get_competitions_analysis()

    print("Competitions:", history["competition_id"].nunique())
    print("Editions:", len(history))
    print("Total matches:", performance["matches_played"].sum())

    print("\nOFFICIAL COMPETITION HISTORY")

    print(history[[
        "season",
        "competition",
        "final_position",
        "standing_size",
        "qualified",
        "seed",
        "final_result"
    ]].to_string(index=False))

    print("\nMATCHES BY COMPETITION TYPE")

    print(
        performance.groupby("competition_type")
        ["matches_played"].sum()
    )

    print("\nCONFERENCE COMPARISON")

    comparison = get_conference_comparison()

    print(comparison[[
        "competition",
        "seasons",
        "matches_played",
        "wins",
        "draws",
        "losses",
        "goals_for",
        "goals_against",
        "win_percentage",
        "points_per_match"
    ]].to_string(index=False))