from database.connection import get_connection
from psycopg2.extras import RealDictCursor


def get_player_performance(year=None):

    query = """
        SELECT
            p.player_id,
            p.full_name AS player,

            COUNT(*) AS appearances,

            COUNT(*) FILTER (
                WHERE pi.started = TRUE
            ) AS starts,

            SUM(pi.minutes_played) AS minutes_played,

            COUNT(pi.minutes_played)
                AS appearances_with_minutes,

            SUM(pi.goals) AS goals,
            SUM(pi.assists) AS assists,

            SUM(pi.goals + pi.assists)
                AS goal_contributions,

            SUM(pi.shots) AS shots,
            SUM(pi.shots_on_goal) AS shots_on_goal,

            ROUND(
                100.0 * SUM(pi.shots_on_goal)
                / NULLIF(SUM(pi.shots), 0),
                2
            ) AS shot_accuracy,

            SUM(pi.yellow_cards) AS yellow_cards,
            SUM(pi.red_cards) AS red_cards,

            SUM(pi.fouls) AS fouls,

            COUNT(pi.fouls)
                AS appearances_with_fouls,

            SUM(pi.saves) AS saves,
            SUM(pi.goals_against) AS goals_against,

            SUM(pi.goalkeeper_minutes)
                AS goalkeeper_minutes,

            COUNT(pi.goalkeeper_minutes)
                AS goalkeeper_appearances,

            ROUND(
                100.0 * SUM(pi.saves)
                / NULLIF(
                    SUM(pi.saves) + SUM(pi.goals_against),
                    0
                ),
                2
            ) AS save_percentage

        FROM participates_in pi

        JOIN player p
            ON pi.player_id = p.player_id

        JOIN matches m
            ON pi.match_id = m.match_id

        JOIN season s
            ON m.season_id = s.season_id

        WHERE TRUE
    """

    params = []

    if year is not None:

        query += " AND s.year = %s"
        params.append(year)

    query += """
        GROUP BY
            p.player_id,
            p.full_name

        ORDER BY
            goal_contributions DESC NULLS LAST,
            goals DESC NULLS LAST,
            appearances DESC,
            p.full_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchall()
        

def get_player_profile(player_id):

    query = """
        SELECT
            player_id,
            full_name,
            preferred_position,
            nationality
        FROM player
        WHERE player_id = %s;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, (player_id,))
            return cursor.fetchone()


def get_player_roster_history(player_id):

    query = """
        SELECT
            ip.team_id,
            ip.season_id,
            ip.player_id,
            s.year AS season,
            t.team_name,
            ip.jersey_number,
            ip.position,
            ip.height_inches,
            ip.academic_year,
            ip.hometown,
            ip.high_school,
            ip.previous_school

        FROM includes_player ip

        JOIN season s
            ON ip.season_id = s.season_id

        JOIN team t
            ON ip.team_id = t.team_id

        WHERE ip.player_id = %s

        ORDER BY s.year DESC;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, (player_id,))
            return cursor.fetchall()

def update_player_profile(
    player_id,
    full_name,
    preferred_position,
    nationality
):

    query = """
        UPDATE player
        SET
            full_name = %s,
            preferred_position = %s,
            nationality = %s
        WHERE player_id = %s

        RETURNING
            player_id,
            full_name,
            preferred_position,
            nationality;
    """

    params = (
        full_name,
        preferred_position,
        nationality,
        player_id
    )

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchone()

def update_player_roster(
    team_id,
    season_id,
    player_id,
    jersey_number,
    position,
    height_inches,
    academic_year,
    hometown,
    high_school,
    previous_school
):

    query = """
        UPDATE includes_player
        SET
            jersey_number = %s,
            position = %s,
            height_inches = %s,
            academic_year = %s,
            hometown = %s,
            high_school = %s,
            previous_school = %s

        WHERE team_id = %s
            AND season_id = %s
            AND player_id = %s

        RETURNING *;
    """

    params = (
        jersey_number,
        position,
        height_inches,
        academic_year,
        hometown,
        high_school,
        previous_school,
        team_id,
        season_id,
        player_id
    )

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchone()
        

def get_players(year=None):

    query = """
        SELECT DISTINCT
            p.player_id,
            p.full_name,
            p.preferred_position

        FROM player p

        JOIN includes_player ip
            ON p.player_id = ip.player_id

        JOIN season s
            ON ip.season_id = s.season_id

        JOIN team t
            ON ip.team_id = t.team_id

        WHERE t.abbreviation = %s
    """

    params = ["UTSA"]

    if year is not None:
        query += " AND s.year = %s"
        params.append(year)

    query += " ORDER BY p.full_name;"

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)
            return cursor.fetchall()


def get_player_season_statistics(player_id):

    query = """
        SELECT
            s.year AS season,

            COUNT(*) AS appearances,

            COUNT(*) FILTER (
                WHERE pi.started = TRUE
            ) AS starts,

            SUM(pi.minutes_played) AS minutes_played,

            COUNT(pi.minutes_played)
                AS appearances_with_minutes,

            SUM(pi.goals) AS goals,
            SUM(pi.assists) AS assists,

            SUM(pi.goals + pi.assists)
                AS goal_contributions,

            SUM(pi.shots) AS shots,
            SUM(pi.shots_on_goal) AS shots_on_goal,

            SUM(pi.yellow_cards) AS yellow_cards,
            SUM(pi.red_cards) AS red_cards,

            SUM(pi.fouls) AS fouls,
            COUNT(pi.fouls) AS appearances_with_fouls,

            SUM(pi.saves) AS saves,
            SUM(pi.goals_against) AS goals_against,
            SUM(pi.goalkeeper_minutes) AS goalkeeper_minutes,

            ROUND(
                100.0 * SUM(pi.shots_on_goal)
                / NULLIF(SUM(pi.shots), 0),
                2
            ) AS shot_accuracy

        FROM participates_in pi

        JOIN matches m
            ON pi.match_id = m.match_id

        JOIN season s
            ON m.season_id = s.season_id

        WHERE pi.player_id = %s

        GROUP BY s.year

        ORDER BY s.year;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, (player_id,))
            return cursor.fetchall()


def get_season_roster(year):

    query = """
        SELECT
            p.player_id,
            p.full_name AS player,
            ip.jersey_number,
            ip.position,
            ip.height_inches,
            ip.academic_year,
            ip.hometown,
            ip.high_school,
            ip.previous_school,

            COUNT(pi.match_id) AS appearances,

            COUNT(*) FILTER (
                WHERE pi.started = TRUE
            ) AS starts,

            SUM(pi.minutes_played) AS minutes_played,

            SUM(pi.goals) AS goals,
            SUM(pi.assists) AS assists

        FROM includes_player ip

        JOIN player p
            ON ip.player_id = p.player_id

        JOIN season s
            ON ip.season_id = s.season_id

        JOIN team t
            ON ip.team_id = t.team_id

        LEFT JOIN matches m
            ON ip.season_id = m.season_id

        LEFT JOIN participates_in pi
            ON m.match_id = pi.match_id
            AND ip.player_id = pi.player_id

        WHERE t.abbreviation = %s
            AND s.year = %s

        GROUP BY
            p.player_id,
            p.full_name,
            ip.jersey_number,
            ip.position,
            ip.height_inches,
            ip.academic_year,
            ip.hometown,
            ip.high_school,
            ip.previous_school

        ORDER BY
            CAST(ip.jersey_number AS INTEGER) NULLS LAST,
            ip.jersey_number,
            p.full_name;
    """

    with get_connection() as connection:
        with connection.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, ("UTSA", year))
            return cursor.fetchall()


def get_player_match_history(player_id, year=None):

    query = """
        SELECT
            m.match_id,
            m.match_date,
            s.year AS season,

            opponent.team_name AS opponent,

            c.competition_name AS competition,
            c.competition_type,

            p.home_away_designation AS venue,

            p.goals AS team_goals,
            o.goals AS opponent_goals,

            CASE
                WHEN p.goals > o.goals THEN 'W'
                WHEN p.goals = o.goals THEN 'D'
                WHEN p.goals < o.goals THEN 'L'
            END AS result,

            pi.started,
            pi.minutes_played,
            pi.goals,
            pi.assists,
            pi.shots,
            pi.shots_on_goal,
            pi.fouls,
            pi.yellow_cards,
            pi.red_cards,
            pi.saves,
            pi.goals_against,
            pi.goalkeeper_minutes

        FROM participates_in pi

        JOIN matches m
            ON pi.match_id = m.match_id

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

        WHERE t.abbreviation = %s
            AND pi.player_id = %s
    """

    params = ["UTSA", player_id]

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
        
        
if __name__ == "__main__":

    import pandas as pd

    career = pd.DataFrame(
        get_player_match_history(91)
    )

    season = pd.DataFrame(
        get_player_match_history(91, 2022)
    )

    print("Career appearances:", len(career))
    print("2022 appearances:", len(season))

    print("\n2022 Match History:")

    print(season[[
        "match_date",
        "opponent",
        "venue",
        "result",
        "started",
        "minutes_played",
        "goals",
        "assists",
        "shots",
        "shots_on_goal",
        "yellow_cards",
        "red_cards",
        "fouls"
    ]].to_string(index=False))