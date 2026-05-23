# app/pages/05_ml_predictions.py

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import joblib

from pathlib import Path

from utils.data_loader import (
    load_matches,
    get_all_teams
)

# =========================================================
# PATHS
# =========================================================

MODELS = (
    Path(__file__).resolve().parent.parent.parent
    / 'ml_models'
)

# =========================================================
# LOAD MODELS
# =========================================================

@st.cache_resource
def load_models():

    clf = joblib.load(
        MODELS / 'winner_model.pkl'
    )

    le_team = joblib.load(
        MODELS / 'le_team.pkl'
    )

    le_venue = joblib.load(
        MODELS / 'le_venue.pkl'
    )

    le_decision = joblib.load(
        MODELS / 'le_decision.pkl'
    )

    reg = joblib.load(
        MODELS / 'score_model.pkl'
    )

    le_venue2 = joblib.load(
        MODELS / 'le_venue2.pkl'
    )

    return (
        clf,
        le_team,
        le_venue,
        le_decision,
        reg,
        le_venue2
    )

# =========================================================
# MAIN PAGE
# =========================================================

def render():

    matches = load_matches()

    teams = get_all_teams(matches)

    venues = sorted(
        matches['venue']
        .dropna()
        .unique()
        .tolist()
    )

    st.markdown(
        '<h1 class="section-header">🤖 ML Prediction Center</h1>',
        unsafe_allow_html=True
    )

    st.markdown(
        '*Machine Learning powered IPL predictions*'
    )

    st.markdown('---')

    # =====================================================
    # LOAD MODELS
    # =====================================================

    try:

        (
            clf,
            le_team,
            le_venue,
            le_decision,
            reg,
            le_venue2
        ) = load_models()

    except FileNotFoundError:

        st.error(
            'Models not found.\n\n'
            'Run:\n'
            '`python notebooks/03_train_models.py`'
        )

        return

    # =====================================================
    # TABS
    # =====================================================

    tab1, tab2 = st.tabs(
        [
            '🏆 Match Winner',
            '📈 Score Forecaster'
        ]
    )

    # =====================================================
    # TAB 1 — MATCH WINNER
    # =====================================================

    with tab1:

        st.markdown('### 🏆 Predict Match Winner')

        col1, col2 = st.columns(2)

        team1 = col1.selectbox(
            'Team 1',
            teams,
            key='ml_team1'
        )

        default_idx = 1 if len(teams) > 1 else 0

        team2 = col2.selectbox(
            'Team 2',
            teams,
            index=default_idx,
            key='ml_team2'
        )

        if team1 == team2:
            st.warning(
                'Please select two different teams.'
            )
            return

        col3, col4 = st.columns(2)

        toss_winner = col3.selectbox(
            'Toss Winner',
            [team1, team2],
            key='ml_toss'
        )

        toss_decision = col4.selectbox(
            'Toss Decision',
            ['bat', 'field'],
            key='ml_decision'
        )

        venue = st.selectbox(
            'Venue',
            venues,
            key='ml_venue'
        )

        if st.button(
            '🔮 Predict Winner',
            key='predict_winner_btn'
        ):

            try:

                t1 = le_team.transform([team1])[0]

                t2 = le_team.transform([team2])[0]

                tw = le_team.transform([toss_winner])[0]

                td = le_decision.transform(
                    [toss_decision]
                )[0]

                if venue in le_venue.classes_:
                    v = le_venue.transform([venue])[0]
                else:
                    v = 0

                X = np.array(
                    [[t1, t2, tw, td, v]]
                )

                pred_idx = clf.predict(X)[0]

                probabilities = clf.predict_proba(X)[0]

                confidence = round(
                    float(np.max(probabilities) * 100),
                    1
                )

                winner = le_team.inverse_transform(
                    [pred_idx]
                )[0]

                st.success(
                    f'🏆 Predicted Winner: {winner}'
                )

                st.metric(
                    'Prediction Confidence',
                    f'{confidence}%'
                )

                # Gauge Chart
                fig = go.Figure(
                    go.Indicator(
                        mode='gauge+number',
                        value=confidence,

                        title={
                            'text': 'Confidence'
                        },

                        gauge={
                            'axis': {
                                'range': [0, 100]
                            },

                            'bar': {
                                'color': '#6C63FF'
                            },

                            'steps': [
                                {
                                    'range': [0, 50],
                                    'color': '#FCA5A5'
                                },
                                {
                                    'range': [50, 75],
                                    'color': '#FCD34D'
                                },
                                {
                                    'range': [75, 100],
                                    'color': '#6EE7B7'
                                }
                            ]
                        }
                    )
                )

                fig.update_layout(
                    height=300,
                    paper_bgcolor='rgba(0,0,0,0)'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            except Exception as e:

                st.error(
                    f'Prediction Error: {e}'
                )

    # =====================================================
    # TAB 2 — SCORE FORECASTER
    # =====================================================

    with tab2:

        st.markdown(
            '### 📈 Innings Score Forecaster'
        )

        pp_runs = st.slider(
            'Powerplay Runs',
            20,
            100,
            45,
            key='pp_runs'
        )

        pp_wickets = st.slider(
            'Powerplay Wickets Lost',
            0,
            6,
            1,
            key='pp_wickets'
        )

        venue2 = st.selectbox(
            'Venue',
            venues,
            key='venue_score'
        )

        if st.button(
            '📊 Forecast Final Score',
            key='forecast_btn'
        ):

            try:

                if venue2 in le_venue2.classes_:
                    v2 = le_venue2.transform(
                        [venue2]
                    )[0]
                else:
                    v2 = 0

                X2 = np.array(
                    [[pp_runs, pp_wickets, v2]]
                )

                pred_score = int(
                    reg.predict(X2)[0]
                )

                lower = pred_score - 15
                upper = pred_score + 15

                st.success(
                    f'🏏 Projected Score: {pred_score}'
                )

                st.metric(
                    'Expected Range',
                    f'{lower} – {upper}'
                )

                # Score Bar
                fig2 = go.Figure()

                fig2.add_trace(
                    go.Bar(
                        x=['Projected Score'],
                        y=[pred_score],
                        marker_color='#6C63FF',
                        text=[pred_score],
                        textposition='outside'
                    )
                )

                fig2.update_layout(
                    height=400,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    yaxis_title='Runs'
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

            except Exception as e:

                st.error(
                    f'Score Forecast Error: {e}'
                )