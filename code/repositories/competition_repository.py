from psycopg2.extras import RealDictCursor
from database.connection import get_connection


def get_competition_history(year=None):

    query = """
        SELECT
            c.competition_id,
            ce.edition_id,
            c.competition_name AS competition,
            c.competition_type,
            c.organizer,
            s.year AS season,

            ci.final_position,
            ci.final_result,
            ci.qualified,
            ci.seed,
            ci.division_name,
            ci.standing_size

        FROM competes_in ci

        JOIN team t
            ON ci.team_id = t.team_id

        JOIN competition_edition ce
            ON ci.edition_id = ce.edition_id

        JOIN competition c
            ON ce.competition_id = c.competition_id

        JOIN season s
            ON ce.season_id = s.season_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += """
        ORDER BY s.year DESC, c.competition_type,
                 c.competition_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()


def get_competition_performance(competition_id=None, year=None):

    query = """
        SELECT
            c.competition_id,
            ce.edition_id,
            c.competition_name AS competition,
            c.competition_type,
            s.year AS season,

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

            SUM(p.goals) AS goals_for,
            SUM(o.goals) AS goals_against,

            SUM(p.goals - o.goals) AS goal_difference,

            SUM(p.shots) AS shots,
            SUM(o.shots) AS opponent_shots,
            SUM(p.shots_on_goal) AS shots_on_goal,

            SUM(p.corners) AS corners,
            SUM(p.saves) AS saves,
            SUM(p.fouls) AS fouls,

            SUM(p.yellow_cards) AS yellow_cards,
            SUM(p.red_cards) AS red_cards,

            COUNT(*) FILTER (
                WHERE o.goals = 0
            ) AS clean_sheets,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE p.goals > o.goals
                ) / NULLIF(COUNT(*), 0),
                2
            ) AS win_percentage

        FROM matches m

        JOIN competition_edition ce
            ON m.edition_id = ce.edition_id

        JOIN competition c
            ON ce.competition_id = c.competition_id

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
    """

    params = ["UTSA"]

    if competition_id is not None:
        query += " AND c.competition_id = %s"
        params.append(competition_id)

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += """
        GROUP BY
            c.competition_id,
            ce.edition_id,
            c.competition_name,
            c.competition_type,
            s.year

        ORDER BY s.year DESC, c.competition_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()