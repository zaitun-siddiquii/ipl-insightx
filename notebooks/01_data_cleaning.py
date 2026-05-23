import pandas as pd
import numpy as np
from pathlib import Path

# ─────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────
RAW = Path('../data/raw')
PROC = Path('../data/processed')

PROC.mkdir(parents=True, exist_ok=True)

# ─────────────────────────────────────────────────────────
# Load raw data
# ─────────────────────────────────────────────────────────
matches = pd.read_csv(RAW / 'matches.csv')
deliveries = pd.read_csv(RAW / 'deliveries.csv')

print('Raw matches shape:', matches.shape)
print('Raw deliveries shape:', deliveries.shape)

# ─────────────────────────────────────────────────────────
# Clean matches
# ─────────────────────────────────────────────────────────

# Convert date column
matches['date'] = pd.to_datetime(matches['date'])

# Fix season column
matches['season'] = (
    matches['season']
    .astype(str)
    .str[:4]
    .astype(int)
)

# Standardize IPL team names
team_rename = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Deccan Chargers': 'Sunrisers Hyderabad',
    'Kings XI Punjab': 'Punjab Kings',
    'Rising Pune Supergiant': 'Rising Pune Supergiants',
    'Pune Warriors': 'Rising Pune Supergiants',
}

# Replace old team names
for col in ['team1', 'team2', 'toss_winner', 'winner']:
    if col in matches.columns:
        matches[col] = matches[col].replace(team_rename)

# Remove matches with no winner
matches = matches[matches['winner'].notna()].reset_index(drop=True)

# Toss winner advantage
matches['toss_winner_won'] = (
    matches['toss_winner'] == matches['winner']
).astype(int)

# ─────────────────────────────────────────────────────────
# Clean deliveries
# ─────────────────────────────────────────────────────────

# Standardize team names
for col in ['batting_team', 'bowling_team']:
    if col in deliveries.columns:
        deliveries[col] = deliveries[col].replace(team_rename)

# Fill missing values
deliveries['player_dismissed'] = (
    deliveries['player_dismissed']
    .fillna('none')
)

deliveries['dismissal_kind'] = (
    deliveries['dismissal_kind']
    .fillna('none')
)

deliveries['fielder'] = (
    deliveries['fielder']
    .fillna('none')
)

# Legal delivery
# Wides and no-balls are not legal balls
deliveries['is_legal'] = (
    ~deliveries['extras_type'].isin(['wides', 'noballs'])
).astype(int)

# ─────────────────────────────────────────────────────────
# Match phase classification
# ─────────────────────────────────────────────────────────
def get_phase(over):
    if over <= 5:
        return 'Powerplay'
    elif over <= 14:
        return 'Middle'
    else:
        return 'Death'


deliveries['phase'] = deliveries['over'].apply(get_phase)

# ─────────────────────────────────────────────────────────
# Batter statistics
# ─────────────────────────────────────────────────────────
batter_stats = deliveries.groupby('batter').agg(
    total_runs=('batsman_runs', 'sum'),
    balls_faced=('is_legal', 'sum'),
    innings=('match_id', 'nunique'),
    fours=('batsman_runs', lambda x: (x == 4).sum()),
    sixes=('batsman_runs', lambda x: (x == 6).sum()),
).reset_index()

# Strike rate
batter_stats['strike_rate'] = (
    batter_stats['total_runs'] /
    batter_stats['balls_faced'] * 100
).round(2)

# Boundary percentage
batter_stats['boundary_pct'] = (
    (
        (batter_stats['fours'] * 4) +
        (batter_stats['sixes'] * 6)
    ) /
    batter_stats['total_runs'] * 100
).round(2)

# Minimum innings filter
batter_stats = batter_stats[
    batter_stats['innings'] >= 5
]

# ─────────────────────────────────────────────────────────
# Bowler statistics
# ─────────────────────────────────────────────────────────
wicket_kinds = [
    'bowled',
    'caught',
    'caught and bowled',
    'lbw',
    'stumped',
    'hit wicket'
]

bowler_deliveries = deliveries[
    deliveries['is_legal'] == 1
]

bowler_stats = bowler_deliveries.groupby('bowler').agg(
    balls_bowled=('is_legal', 'sum'),
    runs_conceded=('total_runs', 'sum'),
    wickets=(
        'dismissal_kind',
        lambda x: x.isin(wicket_kinds).sum()
    ),
    dot_balls=(
        'total_runs',
        lambda x: (x == 0).sum()
    ),
).reset_index()

# Economy
bowler_stats['economy'] = (
    bowler_stats['runs_conceded'] /
    bowler_stats['balls_bowled'] * 6
).round(2)

# Dot ball percentage
bowler_stats['dot_pct'] = (
    bowler_stats['dot_balls'] /
    bowler_stats['balls_bowled'] * 100
).round(2)

# Minimum balls filter
bowler_stats = bowler_stats[
    bowler_stats['balls_bowled'] >= 60
]

# ─────────────────────────────────────────────────────────
# Batter vs Bowler matchup matrix
# ─────────────────────────────────────────────────────────
matchup = deliveries.groupby(
    ['batter', 'bowler']
).agg(
    balls=('is_legal', 'sum'),
    runs=('batsman_runs', 'sum'),
    dismissals=(
        'dismissal_kind',
        lambda x: x.isin(wicket_kinds).sum()
    ),
).reset_index()

# Matchup strike rate
matchup['sr'] = (
    matchup['runs'] /
    matchup['balls'] * 100
).round(2)

# Minimum 6-ball filter
matchup = matchup[
    matchup['balls'] >= 6
]

# ─────────────────────────────────────────────────────────
# Season summary
# ─────────────────────────────────────────────────────────
season_summary = matches.groupby('season').agg(
    matches=('id', 'count'),
    teams=(
        'team1',
        lambda x: pd.concat([
            matches.loc[x.index, 'team1'],
            matches.loc[x.index, 'team2']
        ]).nunique()
    ),
).reset_index()

# ─────────────────────────────────────────────────────────
# Save processed datasets
# ─────────────────────────────────────────────────────────
matches.to_csv(
    PROC / 'matches_clean.csv',
    index=False
)

deliveries.to_csv(
    PROC / 'deliveries_clean.csv',
    index=False
)

batter_stats.to_csv(
    PROC / 'batter_stats.csv',
    index=False
)

bowler_stats.to_csv(
    PROC / 'bowler_stats.csv',
    index=False
)

matchup.to_csv(
    PROC / 'matchup.csv',
    index=False
)

season_summary.to_csv(
    PROC / 'season_summary.csv',
    index=False
)

# ─────────────────────────────────────────────────────────
# Final logs
# ─────────────────────────────────────────────────────────
print('\nAll processed files saved to data/processed/')

print('Matches clean shape:', matches.shape)
print('Deliveries clean shape:', deliveries.shape)

print('\nGenerated files:')
print('- matches_clean.csv')
print('- deliveries_clean.csv')
print('- batter_stats.csv')
print('- bowler_stats.csv')
print('- matchup.csv')
print('- season_summary.csv')
