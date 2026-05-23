# app/pages/page_matchup.py

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data_loader import load_matchup, load_deliveries


def render():
    matchup = load_matchup()
    deliveries = load_deliveries()

    st.markdown(
        '<h1 class="section-header">⚡ Matchup Engine</h1>',
        unsafe_allow_html=True
    )

    st.markdown(
        '*Batter vs Bowler head-to-head intelligence*'
    )

    st.markdown('---')

    # ---------------------------------------------------
    # SAFETY FIXES
    # ---------------------------------------------------

    # Support both old and new schemas
    batter_col = 'batsman' if 'batsman' in deliveries.columns else 'batter'

    if 'phase' not in deliveries.columns:
        def phase_mapper(over_num):
            if over_num <= 6:
                return 'Powerplay'
            elif over_num <= 15:
                return 'Middle Overs'
            return 'Death Overs'

        over_col = 'over_num' if 'over_num' in deliveries.columns else 'over'

        deliveries['phase'] = deliveries[over_col].apply(phase_mapper)

    if 'is_legal' not in deliveries.columns:
        deliveries['is_legal'] = 1

    # ---------------------------------------------------
    # PLAYER LISTS
    # ---------------------------------------------------

    all_batters = sorted(
        deliveries[batter_col].dropna().unique().tolist()
    )

    all_bowlers = sorted(
        deliveries['bowler'].dropna().unique().tolist()
    )

    # ---------------------------------------------------
    # SELECTORS
    # ---------------------------------------------------

    col1, col2 = st.columns(2)

    batter = col1.selectbox(
        '🏏 Select Batter',
        all_batters
    )

    bowler = col2.selectbox(
        '🎳 Select Bowler',
        all_bowlers
    )

    st.markdown('---')

    # ---------------------------------------------------
    # MATCHUP DATA
    # ---------------------------------------------------

    data = matchup[
        (matchup['batsman'] == batter) &
        (matchup['bowler'] == bowler)
    ]

    if data.empty:
        st.warning(
            f'No recorded matchup between {batter} and {bowler} '
            '(minimum 6 balls required).'
        )
        return

    row = data.iloc[0]

    # ---------------------------------------------------
    # KPI CARDS
    # ---------------------------------------------------

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        'Balls Faced',
        int(row['balls'])
    )

    k2.metric(
        'Runs Scored',
        int(row['runs'])
    )

    k3.metric(
        'Dismissals',
        int(row['dismissals'])
    )

    k4.metric(
        'Strike Rate',
        round(float(row['sr']), 1)
    )

    st.markdown('---')

    # ---------------------------------------------------
    # DOMINANCE METER
    # ---------------------------------------------------

    st.markdown('### ⚖️ Dominance Meter')

    dom = min(max(float(row['sr']) / 150, 0), 1)

    st.progress(dom)

    if dom >= 0.65:
        verdict = f'🔥 {batter} dominates this matchup'
    elif dom >= 0.45:
        verdict = '⚔️ Fairly balanced contest'
    else:
        verdict = f'🎯 {bowler} controls this matchup'

    st.caption(verdict)

    # ---------------------------------------------------
    # PHASE BREAKDOWN
    # ---------------------------------------------------

    st.markdown('### 📊 Phase-wise Breakdown')

    phase_data = deliveries[
        (deliveries[batter_col] == batter) &
        (deliveries['bowler'] == bowler)
    ].groupby('phase').agg(
        balls=('is_legal', 'sum'),
        runs=('batsman_runs', 'sum')
    ).reset_index()

    if not phase_data.empty:

        phase_data = phase_data[
            phase_data['balls'] > 0
        ]

        phase_data['strike_rate'] = (
            phase_data['runs'] /
            phase_data['balls'] * 100
        ).round(1)

        fig = px.bar(
            phase_data,
            x='phase',
            y='strike_rate',
            color='phase',
            text='strike_rate',
            color_discrete_sequence=[
                '#6C63FF',
                '#A78BFA',
                '#FCA5A5'
            ],
            title='Strike Rate by Match Phase'
        )

        fig.update_traces(
            textposition='outside'
        )

        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False,
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ---------------------------------------------------
    # BALL OUTCOME DISTRIBUTION
    # ---------------------------------------------------

    st.markdown('### 🎯 Ball Outcome Distribution')

    matchup_balls = deliveries[
        (deliveries[batter_col] == batter) &
        (deliveries['bowler'] == bowler)
    ].copy()

    outcome_counts = matchup_balls['batsman_runs'] \
        .value_counts() \
        .sort_index() \
        .reset_index()

    outcome_counts.columns = ['runs', 'count']

    fig2 = px.pie(
        outcome_counts,
        names='runs',
        values='count',
        hole=0.45,
        title='Runs Scored Distribution'
    )

    fig2.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        height=450
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # ---------------------------------------------------
    # RAW DATA VIEW
    # ---------------------------------------------------

    with st.expander('📄 View Matchup Raw Data'):
        st.dataframe(
            matchup_balls.head(50),
            use_container_width=True
        )