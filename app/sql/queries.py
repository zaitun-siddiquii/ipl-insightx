TOP_SCORERS = """
SELECT
    batsman,
    SUM(batsman_runs) AS total_runs,
    COUNT(DISTINCT match_id) AS innings,
    ROUND(
        SUM(batsman_runs) * 100.0 /
        NULLIF(SUM(is_legal), 0),
        2
    ) AS strike_rate
FROM deliveries
WHERE is_legal = 1
GROUP BY batsman
HAVING innings >= 10
ORDER BY total_runs DESC
LIMIT 20;
"""


BEST_ECONOMY_BOWLERS = """
SELECT
    bowler,
    SUM(is_legal) AS balls,
    SUM(total_runs) AS runs_conceded,
    ROUND(
        SUM(total_runs) * 6.0 /
        NULLIF(SUM(is_legal), 0),
        2
    ) AS economy,
    SUM(CASE WHEN total_runs = 0 THEN 1 ELSE 0 END) AS dot_balls
FROM deliveries
WHERE is_legal = 1
GROUP BY bowler
HAVING balls >= 120
ORDER BY economy ASC
LIMIT 20;
"""


TOSS_IMPACT = """
SELECT
    toss_decision,
    COUNT(*) AS matches,
    SUM(toss_winner_won) AS toss_wins,
    ROUND(
        AVG(toss_winner_won) * 100,
        1
    ) AS win_pct
FROM matches
GROUP BY toss_decision;
"""


VENUE_RECORDS = """
SELECT
    m.venue,
    COUNT(DISTINCT m.id) AS matches,
    ROUND(
        SUM(d.total_runs) /
        COUNT(DISTINCT d.match_id),
        1
    ) AS avg_first_innings_score
FROM matches m
JOIN deliveries d
    ON m.id = d.match_id
WHERE d.inning = 1
GROUP BY m.venue
HAVING matches >= 5
ORDER BY avg_first_innings_score DESC
LIMIT 15;
"""


SEASON_CHAMPIONS = """
SELECT
    season,
    winner,
    COUNT(*) AS wins
FROM matches
WHERE winner IS NOT NULL
GROUP BY season, winner
ORDER BY season ASC, wins DESC;
"""


PHASE_ECONOMY = """
SELECT
    phase,
    bowler,
    ROUND(
        SUM(total_runs) * 6.0 /
        NULLIF(SUM(is_legal), 0),
        2
    ) AS economy,
    SUM(is_legal) AS balls
FROM deliveries
WHERE is_legal = 1
GROUP BY phase, bowler
HAVING balls >= 30
ORDER BY phase ASC, economy ASC;
"""