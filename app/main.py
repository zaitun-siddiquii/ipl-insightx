import streamlit as st
from streamlit_option_menu import option_menu
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(
    0,
    str(Path(__file__).parent)
)

from styles.theme import apply_theme
from utils.data_loader import (
    load_matches,
)

# ─────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title='IPL InsightX',
    page_icon='🏏',
    layout='wide',
    initial_sidebar_state='expanded'
)

# Apply custom theme
apply_theme()

# ─────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────
with st.sidebar:

    st.markdown(
        '''
        <h2 style="color:#6C63FF;">
            🏏 IPL InsightX
        </h2>
        ''',
        unsafe_allow_html=True
    )

    st.markdown('---')

    selected = option_menu(
        menu_title=None,

        options=[
            'Home Dashboard',
            'Team Intelligence',
            'Player Intelligence',
            'Matchup Engine',
            'ML Predictions',
            'Season Storytelling',
            'SQL Analytics',
        ],

        icons=[
            'house',
            'shield',
            'person',
            'lightning',
            'cpu',
            'book',
            'database',
        ],

        default_index=0,

        styles={
            'container': {
                'padding': '0',
                'background': 'transparent'
            },

            'icon': {
                'color': '#A78BFA',
                'font-size': '16px'
            },

            'nav-link': {
                'color': '#E8E8F0',
                'font-size': '14px',
                'border-radius': '8px',
            },

            'nav-link-selected': {
                'background': '#6C63FF',
                'color': 'white',
                'font-weight': '600',
            },
        }
    )

    st.markdown('---')

    # Season filter
    matches = load_matches()

    seasons = sorted(
        matches['season']
        .dropna()
        .unique()
        .tolist(),
        reverse=True
    )

    selected_season = st.selectbox(
        'Season',
        ['All'] + [str(s) for s in seasons]
    )

    st.session_state['selected_season'] = (
        selected_season
    )

# ─────────────────────────────────────────────────────────
# Routing
# ─────────────────────────────────────────────────────────
if selected == 'Home Dashboard':

    from pages import page_home
    page_home.render()

elif selected == 'Team Intelligence':

    from pages import page_team
    page_team.render()

elif selected == 'Player Intelligence':

    from pages import page_player
    page_player.render()

elif selected == 'Matchup Engine':

    from pages import page_matchup
    page_matchup.render()

elif selected == 'ML Predictions':

    from pages import page_ml
    page_ml.render()

elif selected == 'Season Storytelling':

    from pages import page_story
    page_story.render()

elif selected == 'SQL Analytics':

    from pages import page_sql
    page_sql.render()