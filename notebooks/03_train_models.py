# notebooks/03_train_models.py

import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import RandomForestRegressor

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from sklearn.metrics import accuracy_score
from sklearn.metrics import mean_absolute_error


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROC = BASE_DIR / 'data' / 'processed'
MODELS = BASE_DIR / 'ml_models'

MODELS.mkdir(exist_ok=True)

# =========================================================
# LOAD DATA
# =========================================================

matches = pd.read_csv(PROC / 'matches_clean.csv')
deliveries = pd.read_csv(PROC / 'deliveries_clean.csv')

print('Matches shape:', matches.shape)
print('Deliveries shape:', deliveries.shape)

# =========================================================
# COLUMN FIXES
# =========================================================

# Support old/new schemas
batter_col = 'batsman' if 'batsman' in deliveries.columns else 'batter'

over_col = 'over_num' if 'over_num' in deliveries.columns else 'over'

if 'is_legal' not in deliveries.columns:
    deliveries['is_legal'] = 1

if 'player_dismissed' not in deliveries.columns:
    deliveries['player_dismissed'] = 'none'

# =========================================================
# MODEL 1 — MATCH WINNER PREDICTOR
# =========================================================

print('\nTraining Match Winner Predictor...')

le_team = LabelEncoder()
le_venue = LabelEncoder()
le_decision = LabelEncoder()

m = matches[
    [
        'team1',
        'team2',
        'toss_winner',
        'toss_decision',
        'venue',
        'winner'
    ]
].dropna().copy()

# Fit encoders
all_teams = pd.concat(
    [
        m['team1'],
        m['team2'],
        m['toss_winner'],
        m['winner']
    ]
).unique()

le_team.fit(all_teams)

le_venue.fit(m['venue'])

le_decision.fit(m['toss_decision'])

# Encode columns
m['team1_enc'] = le_team.transform(m['team1'])
m['team2_enc'] = le_team.transform(m['team2'])

m['toss_winner_enc'] = le_team.transform(m['toss_winner'])

m['toss_decision_enc'] = le_decision.transform(
    m['toss_decision']
)

m['venue_enc'] = le_venue.transform(m['venue'])

m['winner_enc'] = le_team.transform(m['winner'])

# Features/target
X = m[
    [
        'team1_enc',
        'team2_enc',
        'toss_winner_enc',
        'toss_decision_enc',
        'venue_enc'
    ]
]

y = m['winner_enc']

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Train
clf = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42
)

clf.fit(X_train, y_train)

# Evaluate
preds = clf.predict(X_test)

acc = accuracy_score(y_test, preds)

print(f'Winner Predictor Accuracy: {acc:.3f}')

# Save
joblib.dump(clf, MODELS / 'winner_model.pkl')

joblib.dump(le_team, MODELS / 'le_team.pkl')

joblib.dump(le_venue, MODELS / 'le_venue.pkl')

joblib.dump(le_decision, MODELS / 'le_decision.pkl')

# =========================================================
# MODEL 2 — SCORE FORECASTER
# =========================================================

print('\nTraining Score Forecaster...')

pp_summary = deliveries[
    (deliveries['inning'] == 1) &
    (deliveries[over_col] <= 6)
].groupby('match_id').agg(
    pp_runs=('total_runs', 'sum'),

    pp_wickets=(
        'player_dismissed',
        lambda x: (x.notna() & (x != 'none')).sum()
    )
).reset_index()

# Final score
final_score = deliveries[
    deliveries['inning'] == 1
].groupby('match_id')['total_runs'].sum().reset_index()

final_score.columns = [
    'match_id',
    'final_score'
]

# Merge
score_df = pp_summary.merge(
    final_score,
    on='match_id'
)

score_df = score_df.merge(
    matches[['id', 'venue']],
    left_on='match_id',
    right_on='id'
)

# Encode venue
le_venue2 = LabelEncoder()

score_df['venue_enc'] = le_venue2.fit_transform(
    score_df['venue']
)

# Features/target
Xs = score_df[
    [
        'pp_runs',
        'pp_wickets',
        'venue_enc'
    ]
]

ys = score_df['final_score']

# Split
X_tr, X_te, y_tr, y_te = train_test_split(
    Xs,
    ys,
    test_size=0.2,
    random_state=42
)

# Train
reg = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

reg.fit(X_tr, y_tr)

# Evaluate
pred_scores = reg.predict(X_te)

mae = mean_absolute_error(y_te, pred_scores)

print(f'Score Forecaster MAE: {mae:.1f} runs')

# Save
joblib.dump(reg, MODELS / 'score_model.pkl')

joblib.dump(le_venue2, MODELS / 'le_venue2.pkl')

# =========================================================
# DONE
# =========================================================

print('\nAll models saved successfully!')
print(f'Models directory: {MODELS}')