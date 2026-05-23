import streamlit as st
import plotly.express as px
import pandas as pd

from utils.data_loader import (
    load_matches,
    load_deliveries,
)

from components.kpi_cards import (
    render_kpi_row,
)


def render():

    matches = load_matches()
    deliveries = load_deliveries()

    season = st.session_state.get(
        'selected_season',
        'All'
    )

    # ─────────────────────────────────────────────────────
    # Season filter
    # ─────────────────────────────────────────────────────
    if season != 'All':

        matches = matches[
            matches['season'] == int(season)
        ]

        match_ids = matches['id'].tolist()

        deliveries = deliveries[
            deliveries['match_id'].isin(match_ids)
        ]

    # ─────────────────────────────────────────────────────
    # Hero
    # ─────────────────────────────────────────────────────
    st.markdown(
        '''
        <h1 class="section-header">
            🏏 IPL InsightX Dashboard
        </h1>
        ''',
        unsafe_allow_html=True
    )

    st.markdown(
        '''
        *Transforming IPL ball-by-ball
        data into cricket intelligence*
        '''
    )

    st.markdown('---')

    # ─────────────────────────────────────────────────────
    # KPI calculations
    # ─────────────────────────────────────────────────────
    total_matches = len(matches)

    total_runs = int(
        deliveries['total_runs'].sum()
    )

    legal_balls = deliveries[
        deliveries['is_legal'] == 1
    ].shape[0]

    avg_rr = round(
        total_runs / (legal_balls / 6),
        2
    ) if legal_balls else 0

    most_wins_team = (
        matches['winner']
        .value_counts()
        .idxmax()
    )

    toss_win_rate = round(
        matches['toss_winner_won']
        .mean() * 100,
        1
    )

    kpis = [
        {
            'label': 'Total Matches',
            'value': str(total_matches),
            'icon': '🏟️',
        },

        {
            'label': 'Total Runs',
            'value': f'{total_runs:,}',
            'icon': '🏏',
        },

        {
            'label': 'Avg Run Rate',
            'value': str(avg_rr),
            'icon': '⚡',
        },

        {
            'label': 'Most Successful',
            'value': most_wins_team,
            'icon': '🏆',
        },

        {
            'label': 'Toss Win %',
            'value': f'{toss_win_rate}%',
            'icon': '🪙',
        },
    ]

    render_kpi_row(kpis)

    st.markdown('<br>', unsafe_allow_html=True)

    # ─────────────────────────────────────────────────────
    # Charts
    # ─────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            '### 📈 Season Scoring Evolution'
        )

        season_runs = matches.merge(
            deliveries.groupby('match_id')[
                'total_runs'
            ].sum().reset_index(),

            left_on='id',
            right_on='match_id'
        )

        season_runs = season_runs.groupby(
            'season'
        )['total_runs'].mean().reset_index()

        season_runs.columns = [
            'season',
            'avg_runs'
        ]

        fig = px.area(
            season_runs,
            x='season',
            y='avg_runs',
            color_discrete_sequence=['#6C63FF'],
            labels={
                'avg_runs': 'Avg Runs/Match',
                'season': 'Season'
            }
        )

        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family='Inter'
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        st.markdown(
            '### 🏆 Team Win Distribution'
        )

        team_wins = (
            matches['winner']
            .value_counts()
            .head(8)
            .reset_index()
        )

        team_wins.columns = [
            'team',
            'wins'
        ]

        fig2 = px.bar(
            team_wins,
            x='wins',
            y='team',
            orientation='h',
            color='wins',
            color_continuous_scale='Viridis'
        )

        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            yaxis={
                'categoryorder':
                'total ascending'
            }
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )