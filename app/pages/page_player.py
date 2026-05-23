import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from utils.data_loader import (
    load_batter_stats,
    load_bowler_stats,
    load_deliveries
)


def render():
    batter_stats = load_batter_stats()
    bowler_stats = load_bowler_stats()
    deliveries = load_deliveries()

    st.markdown(
        '<h1 class="section-header">👤 Player Intelligence</h1>',
        unsafe_allow_html=True
    )

    st.markdown('---')

    tab1, tab2, tab3 = st.tabs([
        '🏏 Batters',
        '🎳 Bowlers',
        '📡 Radar Compare'
    ])

    with tab1:
        _batter_module(batter_stats, deliveries)

    with tab2:
        _bowler_module(bowler_stats)

    with tab3:
        _radar_module(batter_stats)


# ─────────────────────────────────────────────
# BATTER MODULE
# ─────────────────────────────────────────────

def _batter_module(batter_stats, deliveries):

    st.markdown('### 🏏 Top Batters')

    metric = st.selectbox(
        'Rank by',
        [
            'total_runs',
            'strike_rate',
            'boundary_pct',
            'sixes'
        ],
        key='bat_rank'
    )

    top_n = st.slider(
        'Show top N',
        5,
        30,
        15,
        key='bat_n'
    )

    df = batter_stats.nlargest(top_n, metric)

    fig = px.bar(
        df,
        x='batsman',
        y=metric,
        color=metric,
        color_continuous_scale='Blues',
        title=f'Top {top_n} Batters by {metric}'
    )

    fig.update_layout(
        xaxis_tickangle=-40,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(fig, use_container_width=True)

    # ─────────────────────────────────────────
    # Player Deep Dive
    # ─────────────────────────────────────────

    st.markdown('### 🃏 Player Deep Dive')

    players = sorted(
        batter_stats['batsman']
        .dropna()
        .unique()
        .tolist()
    )

    player = st.selectbox(
        'Select Batter',
        players,
        key='batter_sel'
    )

    row = batter_stats[
        batter_stats['batsman'] == player
    ].iloc[0]

    cols = st.columns(4)

    cols[0].metric(
        'Total Runs',
        int(row['total_runs'])
    )

    cols[1].metric(
        'Strike Rate',
        round(float(row['strike_rate']), 2)
    )

    cols[2].metric(
        'Innings',
        int(row['innings'])
    )

    cols[3].metric(
        'Boundary %',
        round(float(row['boundary_pct']), 2)
    )

    # ─────────────────────────────────────────
    # Rolling Form
    # ─────────────────────────────────────────

    st.markdown('### 📈 Recent Form Trend')

    player_balls = deliveries[
        deliveries['batsman'] == player
    ].copy()

    # Ensure correct sorting
    sort_cols = [
        c for c in ['match_id', 'over_num', 'ball']
        if c in player_balls.columns
    ]

    player_balls = player_balls.sort_values(sort_cols)

    match_scores = (
        player_balls
        .groupby('match_id')
        .agg(
            runs=('batsman_runs', 'sum'),
            balls=('is_legal', 'sum')
        )
        .reset_index()
    )

    match_scores['rolling_avg'] = (
        match_scores['runs']
        .rolling(5, min_periods=1)
        .mean()
    )

    match_scores['match_num'] = range(
        1,
        len(match_scores) + 1
    )

    fig2 = px.line(
        match_scores,
        x='match_num',
        y='rolling_avg',
        markers=True,
        title=f'{player} — 5 Match Rolling Average',
        labels={
            'match_num': 'Match',
            'rolling_avg': 'Average Runs'
        }
    )

    fig2.update_traces(
        line_color='#6C63FF',
        line_width=3
    )

    fig2.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(fig2, use_container_width=True)


# ─────────────────────────────────────────────
# BOWLER MODULE
# ─────────────────────────────────────────────

def _bowler_module(bowler_stats):

    st.markdown('### 🎳 Top Bowlers')

    metric = st.selectbox(
        'Rank by',
        [
            'wickets',
            'economy',
            'dot_pct'
        ],
        key='bowl_rank'
    )

    ascending = metric == 'economy'

    top_n = st.slider(
        'Top N',
        5,
        30,
        15,
        key='bowl_n'
    )

    if ascending:
        df = bowler_stats.nsmallest(top_n, metric)
    else:
        df = bowler_stats.nlargest(top_n, metric)

    fig = px.bar(
        df,
        x='bowler',
        y=metric,
        color=metric,
        color_continuous_scale='Purples',
        title=f'Top {top_n} Bowlers by {metric}'
    )

    fig.update_layout(
        xaxis_tickangle=-40,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(fig, use_container_width=True)

    # ─────────────────────────────────────────
    # Bowler Deep Dive
    # ─────────────────────────────────────────

    st.markdown('### 🎯 Bowler Deep Dive')

    bowlers = sorted(
        bowler_stats['bowler']
        .dropna()
        .unique()
        .tolist()
    )

    bowler = st.selectbox(
        'Select Bowler',
        bowlers,
        key='bowler_sel'
    )

    row = bowler_stats[
        bowler_stats['bowler'] == bowler
    ].iloc[0]

    cols = st.columns(4)

    cols[0].metric(
        'Wickets',
        int(row['wickets'])
    )

    cols[1].metric(
        'Economy',
        round(float(row['economy']), 2)
    )

    cols[2].metric(
        'Dot Ball %',
        round(float(row['dot_pct']), 2)
    )

    cols[3].metric(
        'Balls Bowled',
        int(row['balls_bowled'])
    )


# ─────────────────────────────────────────────
# RADAR MODULE
# ─────────────────────────────────────────────

def _radar_module(batter_stats):

    st.markdown('### 📡 Batter Radar Comparison')

    batters = sorted(
        batter_stats['batsman']
        .dropna()
        .unique()
        .tolist()
    )

    col1, col2 = st.columns(2)

    p1 = col1.selectbox(
        'Player A',
        batters,
        key='rad_p1'
    )

    p2 = col2.selectbox(
        'Player B',
        batters,
        index=1,
        key='rad_p2'
    )

    cats = [
        'total_runs',
        'strike_rate',
        'boundary_pct',
        'sixes',
        'fours'
    ]

    labels = [
        'Total Runs',
        'Strike Rate',
        'Boundary %',
        'Sixes',
        'Fours'
    ]

    def normalize(player):

        row = batter_stats[
            batter_stats['batsman'] == player
        ][cats].values[0]

        max_vals = batter_stats[cats].max().values

        return (
            row / max_vals * 100
        ).tolist()

    v1 = normalize(p1)
    v2 = normalize(p2)

    fig = go.Figure()

    fig.add_trace(
        go.Scatterpolar(
            r=v1 + [v1[0]],
            theta=labels + [labels[0]],
            fill='toself',
            name=p1,
            line_color='#6C63FF',
            opacity=0.7
        )
    )

    fig.add_trace(
        go.Scatterpolar(
            r=v2 + [v2[0]],
            theta=labels + [labels[0]],
            fill='toself',
            name=p2,
            line_color='#A78BFA',
            opacity=0.7
        )
    )

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        title=f'{p1} vs {p2} — Normalized Radar',
        paper_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(fig, use_container_width=True)