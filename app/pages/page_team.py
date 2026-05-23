import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils.data_loader import (
    load_matches,
    load_deliveries,
    get_all_teams
)


def render():

    matches = load_matches()
    deliveries = load_deliveries()
    teams = get_all_teams(matches)

    st.markdown(
        '<h1 class="section-header">🛡️ Team Intelligence</h1>',
        unsafe_allow_html=True
    )

    st.markdown('---')

    tab1, tab2, tab3 = st.tabs([
        '📊 Overview',
        '⚔️ Compare',
        '🗓️ Season Trends'
    ])

    with tab1:
        _render_team_overview(matches, teams)

    with tab2:
        _render_team_compare(matches, deliveries, teams)

    with tab3:
        _render_season_trends(matches, teams)


def _render_team_overview(matches, teams):

    team_stats = []

    for team in teams:

        played = matches[
            (matches['team1'] == team) |
            (matches['team2'] == team)
        ]

        wins = matches[
            matches['winner'] == team
        ]

        win_pct = round(
            len(wins) / len(played) * 100,
            1
        ) if len(played) else 0

        bat_first_wins = matches[
            (matches['winner'] == team) &
            (matches['win_by_runs'] > 0)
        ]

        chase_wins = matches[
            (matches['winner'] == team) &
            (matches['win_by_wickets'] > 0)
        ]

        team_stats.append({
            'Team': team,
            'Matches': len(played),
            'Wins': len(wins),
            'Win %': win_pct,
            'Bat First Wins': len(bat_first_wins),
            'Chase Wins': len(chase_wins)
        })

    df = pd.DataFrame(team_stats).sort_values(
        'Win %',
        ascending=False
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    fig = px.scatter(
        df,
        x='Matches',
        y='Win %',
        size='Wins',
        color='Win %',
        text='Team',
        color_continuous_scale='Viridis',
        title='Team Win % vs Matches Played'
    )

    fig.update_traces(
        textposition='top center'
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def _render_team_compare(matches, deliveries, teams):

    col1, col2 = st.columns(2)

    team_a = col1.selectbox(
        'Team A',
        teams,
        key='cmp_a'
    )

    team_b = col2.selectbox(
        'Team B',
        teams,
        index=1,
        key='cmp_b'
    )

    def get_metrics(team):

        played = matches[
            (matches['team1'] == team) |
            (matches['team2'] == team)
        ]

        wins = matches[
            matches['winner'] == team
        ]

        win_pct = round(
            len(wins) / len(played) * 100,
            1
        ) if len(played) else 0

        chase_wins = matches[
            (matches['winner'] == team) &
            (matches['win_by_wickets'] > 0)
        ]

        chase_pct = round(
            len(chase_wins) / len(wins) * 100,
            1
        ) if len(wins) else 0

        team_del = deliveries[
            deliveries['batting_team'] == team
        ]

        pp_runs = team_del[
            team_del['over'] <= 5
        ]['total_runs'].sum()

        avg_pp = round(
            pp_runs / max(len(played), 1),
            1
        )

        return [
            win_pct,
            chase_pct,
            avg_pp,
            len(played),
            len(wins)
        ]

    cats = [
        'Win %',
        'Chase Win %',
        'Avg PP Runs',
        'Matches Played',
        'Total Wins'
    ]

    m_a = get_metrics(team_a)
    m_b = get_metrics(team_b)

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            name=team_a,
            x=cats,
            y=m_a,
            marker_color='#6C63FF'
        )
    )

    fig.add_trace(
        go.Bar(
            name=team_b,
            x=cats,
            y=m_b,
            marker_color='#A78BFA'
        )
    )

    fig.update_layout(
        barmode='group',
        title=f'{team_a} vs {team_b}',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def _render_season_trends(matches, teams):

    team = st.selectbox(
        'Select Team',
        teams,
        key='trend_team'
    )

    played = matches[
        (matches['team1'] == team) |
        (matches['team2'] == team)
    ]

    wins = matches[
        matches['winner'] == team
    ]

    s_played = played.groupby(
        'season'
    ).size().reset_index(name='played')

    s_wins = wins.groupby(
        'season'
    ).size().reset_index(name='wins')

    s = s_played.merge(
        s_wins,
        on='season',
        how='left'
    ).fillna(0)

    s['win_pct'] = (
        s['wins'] / s['played'] * 100
    ).round(1)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=s['season'],
            y=s['win_pct'],
            mode='lines+markers',
            name='Win %',
            line=dict(
                color='#6C63FF',
                width=3
            )
        )
    )

    fig.update_layout(
        title=f'{team} — Season Win %',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )