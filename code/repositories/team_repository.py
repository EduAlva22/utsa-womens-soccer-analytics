from database.connection import get_connection
from psycopg2.extras import RealDictCursor


def get_seasons():

    query = """
        SELECT season_id, year, status
        FROM season
        ORDER BY year DESC;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query)
            return cursor.fetchall()

def get_season_performance():

    query = """
        SELECT
            s.year AS season,
            COUNT(m.match_id) AS matches_played,

            SUM(CASE
                WHEN p.goals > o.goals THEN 1
                ELSE 0
            END) AS wins,

            SUM(CASE
                WHEN p.goals = o.goals THEN 1
                ELSE 0
            END) AS draws,

            SUM(CASE
                WHEN p.goals < o.goals THEN 1
                ELSE 0
            END) AS losses,

            SUM(p.goals) AS goals_for,
            SUM(o.goals) AS goals_against,
            SUM(p.goals - o.goals) AS goal_difference,

            ROUND(
                100.0 * SUM(CASE
                    WHEN p.goals > o.goals THEN 1
                    ELSE 0
                END) / COUNT(m.match_id),
                2
            ) AS win_percentage

        FROM season s

        JOIN matches m
            ON s.season_id = m.season_id

        JOIN plays_in p
            ON m.match_id = p.match_id

        JOIN team t
            ON p.team_id = t.team_id

        JOIN plays_in o
            ON m.match_id = o.match_id
            AND p.team_id <> o.team_id

        WHERE t.abbreviation = %s

        GROUP BY s.year

        ORDER BY s.year;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, ("UTSA",))
            return cursor.fetchall()

def get_conference_transition():

    query = """
        SELECT
            CASE
                WHEN s.year < 2023 THEN 'Conference USA'
                ELSE 'American Conference'
            END AS conference_era,

            COUNT(m.match_id) AS matches_played,

            COUNT(*) FILTER (
                WHERE p.goals > o.goals
            ) AS wins,

            COUNT(*) FILTER (
                WHERE p.goals = o.goals
            ) AS draws,

            COUNT(*) FILTER (
                WHERE p.goals < o.goals
            ) AS losses,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE p.goals > o.goals
                ) / COUNT(*), 2
            ) AS win_percentage,

            ROUND(AVG(p.goals), 2)
                AS goals_per_match,

            ROUND(AVG(o.goals), 2)
                AS goals_conceded_per_match,

            ROUND(AVG(p.goals - o.goals), 2)
                AS goal_difference_per_match,

            ROUND(AVG(
                CASE
                    WHEN p.goals > o.goals THEN 3
                    WHEN p.goals = o.goals THEN 1
                    ELSE 0
                END
            ), 2) AS points_per_match

        FROM matches m

        JOIN season s
            ON m.season_id = s.season_id

        JOIN plays_in p
            ON m.match_id = p.match_id

        JOIN team t
            ON p.team_id = t.team_id

        JOIN plays_in o
            ON m.match_id = o.match_id
            AND p.team_id <> o.team_id

        WHERE t.abbreviation = %s

        GROUP BY conference_era

        ORDER BY MIN(s.year);
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, ("UTSA",))
            return cursor.fetchall()

def get_venue_performance(year=None):

    query = """
        SELECT
            p.home_away_designation AS venue,

            COUNT(*) AS matches_played,

            COUNT(*) FILTER (
                WHERE p.goals > o.goals
            ) AS wins,

            COUNT(*) FILTER (
                WHERE p.goals = o.goals
            ) AS draws,

            COUNT(*) FILTER (
                WHERE p.goals < o.goals
            ) AS losses,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE p.goals > o.goals
                ) / COUNT(*), 2
            ) AS win_percentage,

            ROUND(AVG(p.goals), 2)
                AS goals_per_match,

            ROUND(AVG(o.goals), 2)
                AS goals_conceded_per_match

        FROM plays_in p

        JOIN matches m
            ON p.match_id = m.match_id

        JOIN season s
            ON m.season_id = s.season_id

        JOIN team t
            ON p.team_id = t.team_id

        JOIN plays_in o
            ON p.match_id = o.match_id
            AND p.team_id <> o.team_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += """
        GROUP BY p.home_away_designation
        ORDER BY p.home_away_designation;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchall()

def get_team_statistics(year=None, match_scope="All matches"):

    query = """
        SELECT
            COUNT(*) AS matches_played,

            SUM(p.goals) AS goals_for,
            SUM(o.goals) AS goals_against,

            SUM(p.shots) AS shots,
            SUM(o.shots) AS opponent_shots,

            SUM(p.shots_on_goal) AS shots_on_goal,
            SUM(o.shots_on_goal) AS opponent_shots_on_goal,

            SUM(p.assists) AS assists,

            SUM(p.corners) AS corners,
            SUM(o.corners) AS opponent_corners,

            SUM(p.saves) AS saves,
            SUM(o.saves) AS opponent_saves,

            SUM(p.fouls) AS fouls,
            SUM(o.fouls) AS opponent_fouls,

            SUM(p.yellow_cards) AS yellow_cards,
            SUM(p.red_cards) AS red_cards,

            SUM(o.yellow_cards) AS opponent_yellow_cards,
            SUM(o.red_cards) AS opponent_red_cards,

            SUM(p.penalties_made) AS penalties_made,
            SUM(p.penalties_attempted) AS penalties_attempted,

            COUNT(*) FILTER (
                WHERE o.goals = 0
            ) AS clean_sheets,

            COUNT(*) FILTER (
                WHERE p.goals = 0
            ) AS matches_without_scoring,

            COUNT(*) FILTER (
                WHERE m.overtime_indicator = TRUE
            ) AS overtime_matches,

            ROUND(AVG(p.shots), 2)
                AS shots_per_match,

            ROUND(AVG(p.corners), 2)
                AS corners_per_match,

            ROUND(AVG(p.saves), 2)
                AS saves_per_match,

            ROUND(AVG(p.fouls), 2)
                AS fouls_per_match,

            ROUND(AVG(o.goals), 2)
                AS goals_conceded_per_match,

            ROUND(
                100.0 * SUM(p.shots_on_goal)
                / NULLIF(SUM(p.shots), 0),
                2
            ) AS shot_accuracy,

            ROUND(
                100.0 * SUM(p.goals)
                / NULLIF(SUM(p.shots), 0),
                2
            ) AS goal_conversion,

            ROUND(
                100.0 * SUM(p.penalties_made)
                / NULLIF(SUM(p.penalties_attempted), 0),
                2
            ) AS penalty_conversion

        FROM plays_in p

        JOIN matches m
            ON p.match_id = m.match_id

        JOIN season s
            ON m.season_id = s.season_id

        JOIN team t
            ON p.team_id = t.team_id

        JOIN plays_in o
            ON p.match_id = o.match_id
            AND p.team_id <> o.team_id

        JOIN competition_edition ce
            ON m.edition_id = ce.edition_id

        JOIN competition c
            ON ce.competition_id = c.competition_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    scopes = {
        "Conference": ["Conference Regular Season"],
        "Non-Conference": ["Non-Conference"],
        "Postseason": [
            "Conference Tournament",
            "NCAA Tournament"
        ]
    }

    if match_scope != "All matches":

        if match_scope not in scopes:
            raise ValueError("Invalid match scope.")

        query += " AND c.competition_type = ANY(%s)"
        params.append(scopes[match_scope])

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchone()
        
        
if __name__ == "__main__":

    print("Overall performance:")

    for row in get_venue_performance():
        print(dict(row))

    print("\n2025 performance:")

    for row in get_venue_performance(2025):
        print(dict(row))