-- Read-only checks; each violation count should return zero.
SELECT 'invalid_participant_count_or_UTSA_absent' AS rule, COUNT(*) AS violations
FROM (
  SELECT m.match_id FROM matches m
  LEFT JOIN plays_in p ON p.match_id=m.match_id
  LEFT JOIN team t ON t.team_id=p.team_id
  GROUP BY m.match_id
  HAVING COUNT(p.team_id)<>2 OR SUM(CASE WHEN t.abbreviation='UTSA' THEN 1 ELSE 0 END)<>1
) q
UNION ALL
SELECT 'invalid_designation', COUNT(*) FROM (
  SELECT match_id FROM plays_in GROUP BY match_id
  HAVING NOT (
    (SUM(CASE WHEN home_away_designation='Neutral' THEN 1 ELSE 0 END)=2)
    OR (SUM(CASE WHEN home_away_designation='Home' THEN 1 ELSE 0 END)=1
        AND SUM(CASE WHEN home_away_designation='Away' THEN 1 ELSE 0 END)=1))
) q
UNION ALL
SELECT 'missing_utsa_roster', COUNT(*) FROM matches m
WHERE NOT EXISTS (SELECT 1 FROM roster r JOIN team t ON t.team_id=r.team_id
                  WHERE t.abbreviation='UTSA' AND r.season_id=m.season_id)
UNION ALL
SELECT 'appearance_outside_roster', COUNT(*) FROM participates_in p JOIN matches m ON m.match_id=p.match_id
WHERE NOT EXISTS (SELECT 1 FROM includes_player i JOIN team t ON t.team_id=i.team_id
                  WHERE t.abbreviation='UTSA' AND i.season_id=m.season_id AND i.player_id=p.player_id)
UNION ALL
SELECT 'missing_match_score', COUNT(*) FROM plays_in WHERE goals IS NULL;

-- Row counts (historical and demonstration datasets differ).
SELECT 'team' AS table_name, COUNT(*) AS row_count FROM team
UNION ALL
SELECT 'season' AS table_name, COUNT(*) AS row_count FROM season
UNION ALL
SELECT 'location' AS table_name, COUNT(*) AS row_count FROM location
UNION ALL
SELECT 'stadium' AS table_name, COUNT(*) AS row_count FROM stadium
UNION ALL
SELECT 'player' AS table_name, COUNT(*) AS row_count FROM player
UNION ALL
SELECT 'staff' AS table_name, COUNT(*) AS row_count FROM staff
UNION ALL
SELECT 'roster' AS table_name, COUNT(*) AS row_count FROM roster
UNION ALL
SELECT 'competition' AS table_name, COUNT(*) AS row_count FROM competition
UNION ALL
SELECT 'competition_edition' AS table_name, COUNT(*) AS row_count FROM competition_edition
UNION ALL
SELECT 'matches' AS table_name, COUNT(*) AS row_count FROM matches
UNION ALL
SELECT 'includes_player' AS table_name, COUNT(*) AS row_count FROM includes_player
UNION ALL
SELECT 'has_staff' AS table_name, COUNT(*) AS row_count FROM has_staff
UNION ALL
SELECT 'competes_in' AS table_name, COUNT(*) AS row_count FROM competes_in
UNION ALL
SELECT 'plays_in' AS table_name, COUNT(*) AS row_count FROM plays_in
UNION ALL
SELECT 'participates_in' AS table_name, COUNT(*) AS row_count FROM participates_in;
