import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data_loader import load_matches, load_deliveries


def render():
    matches = load_matches()
    deliveries = load_deliveries()

    st.markdown(
        '<h1 class="section-header">📖 Season Storytelling</h1>',
        unsafe_allow_html=True
    )
    st.markdown('*How IPL evolved over the years*')
    st.markdown('---')

    # =========================
    # Merge season data
    # =========================
    yearly = deliveries.merge(
        matches[['id', 'season', 'venue']],
        left_on='match_id',
        right_on='id',
        how='left'
    )

    # =========================
    # Scoring Evolution
    # =========================
    st.markdown('### 📈 Batting Aggression Over the Years')

    rr_by_season = (
        yearly.groupby('season')
        .apply(
            lambda x: (
                x['total_runs'].sum() /
                max(x['is_legal'].sum() / 6, 1)
            )
        )
        .reset_index(name='avg_run_rate')
        .sort_values('season')
    )

    fig1 = px.line(
        rr_by_season,
        x='season',
        y='avg_run_rate',
        markers=True,
        color_discrete_sequence=['#6C63FF'],
        title='Average Run Rate Per Season',
        labels={
            'avg_run_rate': 'Run Rate',
            'season': 'Season'
        }
    )

    fig1.add_annotation(
        x=rr_by_season['season'].max(),
        y=rr_by_season['avg_run_rate'].max(),
        text='Peak Scoring Era',
        showarrow=True,
        arrowhead=2
    )

    fig1.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=450
    )

    st.plotly_chart(fig1, use_container_width=True)

    # =========================
    # Phase Scoring
    # =========================
    st.markdown('### ⚡ Phase Scoring Evolution')

    if 'phase' in yearly.columns:

        phase_yr = (
            yearly.groupby(['season', 'phase'])['total_runs']
            .mean()
            .reset_index()
        )

        fig2 = px.line(
            phase_yr,
            x='season',
            y='total_runs',
            color='phase',
            markers=True,
            color_discrete_sequence=[
                '#6C63FF',
                '#A78BFA',
                '#FCA5A5'
            ],
            title='Average Runs Per Ball by Match Phase'
        )

        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=450
        )

        st.plotly_chart(fig2, use_container_width=True)

    else:
        st.info('Phase column not found in deliveries dataset.')

    # =========================
    # Team Dynasty Heatmap
    # =========================
    st.markdown('### 👑 Team Dynasty Heatmap')

    team_season = (
        matches.groupby(['winner', 'season'])
        .size()
        .reset_index(name='wins')
    )

    pivot = team_season.pivot(
        index='winner',
        columns='season',
        values='wins'
    ).fillna(0)

    fig3 = px.imshow(
        pivot,
        aspect='auto',
        color_continuous_scale='Viridis',
        title='Wins by Team Across Seasons'
    )

    fig3.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        height=550
    )

    st.plotly_chart(fig3, use_container_width=True)

    # =========================
    # Venue Run Rates
    # =========================
    st.markdown('### 🏟️ Highest Scoring Venues')

    venue_rr = (
        yearly.groupby('venue')
        .apply(
            lambda x: (
                x['total_runs'].sum() /
                max(x['is_legal'].sum() / 6, 1)
            )
        )
        .reset_index(name='run_rate')
    )

    venue_counts = (
        matches['venue']
        .value_counts()
        .reset_index()
    )

    venue_counts.columns = ['venue', 'matches']

    venue_rr = venue_rr.merge(
        venue_counts,
        on='venue',
        how='left'
    )

    venue_rr = venue_rr[
        venue_rr['matches'] >= 10
    ].nlargest(15, 'run_rate')

    fig4 = px.bar(
        venue_rr,
        x='run_rate',
        y='venue',
        orientation='h',
        color='run_rate',
        color_continuous_scale='Blues',
        title='Highest Scoring Venues (Minimum 10 Matches)'
    )

    fig4.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        yaxis={'categoryorder': 'total ascending'},
        height=600
    )

    st.plotly_chart(fig4, use_container_width=True)