from database.connection import get_connection
from psycopg2.extras import RealDictCursor


def get_opponent_performance(year=None):

    query = """
        SELECT
            opponent.team_id,
            opponent.team_name AS opponent,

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

            SUM(p.goals - o.goals)
                AS goal_difference,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE p.goals > o.goals
                ) / COUNT(*), 2
            ) AS win_percentage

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

        JOIN team opponent
            ON o.team_id = opponent.team_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += """
        GROUP BY
            opponent.team_id,
            opponent.team_name

        ORDER BY
            matches_played DESC,
            opponent.team_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchall()


def get_matches(year=None):

    query = """
        SELECT
            m.match_id,
            m.match_date,
            s.year AS season,
            opponent.team_name AS opponent,
            c.competition_name AS competition,
            c.competition_type,
            p.home_away_designation AS venue,

            p.goals AS goals_for,
            o.goals AS goals_against,

            p.penalty_shootout_goals AS penalties_for,
            o.penalty_shootout_goals AS penalties_against,

            m.overtime_indicator,
            st.stadium_name,
            l.city,
            l.state,
            l.country,

            CASE
                WHEN p.goals > o.goals THEN 'W'
                WHEN p.goals < o.goals THEN 'L'
                WHEN p.goals = o.goals THEN 'D'
            END AS result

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

        JOIN team opponent
            ON o.team_id = opponent.team_id

        JOIN competition_edition ce
            ON m.edition_id = ce.edition_id

        JOIN competition c
            ON ce.competition_id = c.competition_id

        LEFT JOIN stadium st
            ON m.stadium_id = st.stadium_id

        LEFT JOIN location l
            ON st.location_id = l.location_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += """
        ORDER BY
            s.year DESC,
            m.match_date DESC,
            m.match_id DESC;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()


def get_match_team_statistics(match_id):

    query = """
        SELECT
            t.team_id,
            t.team_name,
            t.abbreviation,
            p.home_away_designation,

            p.goals,
            p.assists,
            p.shots,
            p.shots_on_goal,
            p.corners,
            p.saves,
            p.fouls,
            p.yellow_cards,
            p.red_cards,
            p.penalties_made,
            p.penalties_attempted,
            p.penalty_shootout_goals

        FROM plays_in p

        JOIN team t
            ON p.team_id = t.team_id

        WHERE p.match_id = %s

        ORDER BY
            CASE
                WHEN t.abbreviation = 'UTSA' THEN 0
                ELSE 1
            END;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, (match_id,))
            return cursor.fetchall()


def get_match_player_statistics(match_id):

    query = """
        SELECT
            p.player_id,
            p.full_name AS player,

            ip.jersey_number,
            ip.position,

            pi.started,
            pi.minutes_played,
            pi.goals,
            pi.assists,
            pi.shots,
            pi.shots_on_goal,
            pi.fouls,
            pi.yellow_cards,
            pi.red_cards,
            pi.goalkeeper_minutes,
            pi.saves,
            pi.goals_against

        FROM participates_in pi

        JOIN player p
            ON pi.player_id = p.player_id

        JOIN matches m
            ON pi.match_id = m.match_id

        JOIN includes_player ip
            ON pi.player_id = ip.player_id
            AND m.season_id = ip.season_id

        JOIN team t
            ON ip.team_id = t.team_id

        WHERE pi.match_id = %s
            AND t.abbreviation = %s

        ORDER BY
            pi.started DESC NULLS LAST,
            CAST(ip.jersey_number AS INTEGER) NULLS LAST,
            p.full_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, (match_id, "UTSA"))
            return cursor.fetchall()


def get_head_to_head_statistics(team_id, year=None):

    query = """
        SELECT
            COUNT(*) AS matches_played,

            SUM(p.goals) AS goals_for,
            SUM(o.goals) AS goals_against,

            SUM(p.assists) AS assists,
            SUM(o.assists) AS opponent_assists,

            SUM(p.shots) AS shots,
            SUM(o.shots) AS opponent_shots,

            SUM(p.shots_on_goal) AS shots_on_goal,
            SUM(o.shots_on_goal) AS opponent_shots_on_goal,

            SUM(p.corners) AS corners,
            SUM(o.corners) AS opponent_corners,

            SUM(p.saves) AS saves,
            SUM(o.saves) AS opponent_saves,

            SUM(p.fouls) AS fouls,
            SUM(o.fouls) AS opponent_fouls,

            SUM(p.yellow_cards) AS yellow_cards,
            SUM(o.yellow_cards) AS opponent_yellow_cards,

            SUM(p.red_cards) AS red_cards,
            SUM(o.red_cards) AS opponent_red_cards,

            COUNT(*) FILTER (
                WHERE o.goals = 0
            ) AS clean_sheets,

            ROUND(
                100.0 * SUM(p.shots_on_goal)
                / NULLIF(SUM(p.shots), 0), 2
            ) AS shot_accuracy,

            ROUND(
                100.0 * SUM(o.shots_on_goal)
                / NULLIF(SUM(o.shots), 0), 2
            ) AS opponent_shot_accuracy

        FROM plays_in p

        JOIN team t
            ON p.team_id = t.team_id

        JOIN plays_in o
            ON p.match_id = o.match_id
            AND p.team_id <> o.team_id

        JOIN matches m
            ON p.match_id = m.match_id

        JOIN season s
            ON m.season_id = s.season_id

        WHERE t.abbreviation = %s
            AND o.team_id = %s
    """

    params = ["UTSA", team_id]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()

        
if __name__ == "__main__":

    opponents = get_opponent_performance()

    print("Total opponents:", len(opponents))

    print("Total matches:", sum(
        row["matches_played"] for row in opponents
    ))

    print("\nMost frequent opponents:")

    for row in opponents[:10]:
        print(dict(row))