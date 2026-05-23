import streamlit as st
import plotly.express as px
import pandas as pd

from utils.db import run_query

from sql.queries import (
    TOP_SCORERS,
    BEST_ECONOMY_BOWLERS,
    TOSS_IMPACT,
    VENUE_RECORDS,
    SEASON_CHAMPIONS,
    PHASE_ECONOMY
)

QUERY_MAP = {
    'Top Scorers (All Time)': TOP_SCORERS,
    'Best Economy Bowlers': BEST_ECONOMY_BOWLERS,
    'Toss Decision Impact': TOSS_IMPACT,
    'Venue Records': VENUE_RECORDS,
    'Season Champions': SEASON_CHAMPIONS,
    'Phase Economy Leaders': PHASE_ECONOMY,
}


def render():

    st.markdown(
        '<h1 class="section-header">🗄️ SQL Analytics</h1>',
        unsafe_allow_html=True
    )

    st.markdown('---')

    selected = st.selectbox(
        'Select Analysis',
        list(QUERY_MAP.keys())
    )

    with st.expander('📜 View SQL Query'):
        st.code(QUERY_MAP[selected], language='sql')

    if st.button('▶️ Run Query'):

        with st.spinner('Running query...'):

            try:
                df = run_query(QUERY_MAP[selected])

                if df.empty:
                    st.warning('No data returned.')
                    return

                st.success(f'{len(df)} rows returned')

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                # =========================
                # Automatic Visualization
                # =========================

                numeric_cols = df.select_dtypes(
                    include=['number']
                ).columns.tolist()

                if len(numeric_cols) > 0 and len(df) > 1:

                    x_col = df.columns[0]

                    # choose first numeric column
                    y_col = numeric_cols[0]

                    fig = px.bar(
                        df.head(15),
                        x=x_col,
                        y=y_col,
                        color=y_col,
                        color_continuous_scale='Viridis',
                        title=f'{selected} Visualization'
                    )

                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        xaxis_tickangle=-30,
                        height=500
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

            except Exception as e:
                st.error(f'Query error: {str(e)}')