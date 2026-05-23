import pandas as pd
import streamlit as st
from pathlib import Path

BASE = (
    Path(__file__).resolve()
    .parent.parent.parent
    / 'data'
    / 'processed'
)

# ─────────────────────────────────────────────────────────
# Core datasets
# ─────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_matches():
    df = pd.read_csv(
        BASE / 'matches_clean.csv',
        parse_dates=['date']
    )
    return df


@st.cache_data(ttl=3600)
def load_deliveries():
    return pd.read_csv(
        BASE / 'deliveries_clean.csv'
    )


@st.cache_data(ttl=3600)
def load_batter_stats():
    return pd.read_csv(
        BASE / 'batter_stats.csv'
    )


@st.cache_data(ttl=3600)
def load_bowler_stats():
    return pd.read_csv(
        BASE / 'bowler_stats.csv'
    )


@st.cache_data(ttl=3600)
def load_matchup():
    return pd.read_csv(
        BASE / 'matchup.csv'
    )

# ─────────────────────────────────────────────────────────
# Utility functions
# ─────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def get_all_players(deliveries_df):

    batters = (
        deliveries_df['batter']
        .dropna()
        .unique()
        .tolist()
    )

    bowlers = (
        deliveries_df['bowler']
        .dropna()
        .unique()
        .tolist()
    )

    return sorted(
        set(batters + bowlers)
    )


@st.cache_data(ttl=3600)
def get_all_teams(matches_df):

    teams = pd.concat([
        matches_df['team1'],
        matches_df['team2']
    ]).dropna().unique()

    return sorted(
        teams.tolist()
    )


@st.cache_data(ttl=3600)
def get_all_seasons(matches_df):

    return sorted(
        matches_df['season']
        .dropna()
        .unique()
        .tolist()
    )