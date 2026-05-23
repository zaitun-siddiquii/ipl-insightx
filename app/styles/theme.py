def apply_theme():
    import streamlit as st
    st.markdown('''
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] { font-family: Inter, sans-serif; }

    .main { background: linear-gradient(135deg, #F0F2FA 0%, #E8EBF5 100%); }

    /* KPI Cards */
    .kpi-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(108,99,255,0.08);
        border-left: 4px solid #6C63FF;
        transition: all 0.3s ease;
        margin-bottom: 1rem;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 30px rgba(108,99,255,0.18);
    }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #1A1A2E; }
    .kpi-label { font-size: 0.85rem; color: #888; text-transform: uppercase; letter-spacing: 1px; }
    .kpi-delta { font-size: 0.8rem; color: #48BB78; }

    /* Player Cards */
    .player-card {
        background: linear-gradient(145deg, #ffffff, #f0f4ff);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px rgba(108,99,255,0.1);
        border: 1px solid rgba(108,99,255,0.1);
        text-align: center;
        transition: all 0.3s ease;
    }
    .player-card:hover { transform: scale(1.02); }

    /* Section Headers */
    .section-header {
        background: linear-gradient(90deg, #6C63FF, #A78BFA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.8rem; font-weight: 700;
    }

    /* Metric overrides */
    [data-testid='metric-container'] {
        background: white; border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    }

    /* Sidebar */
    [data-testid='stSidebar'] {
        background: linear-gradient(180deg, #1A1A2E 0%, #16213E 100%);
    }
    [data-testid='stSidebar'] * { color: #E8E8F0 !important; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #6C63FF, #A78BFA);
        color: white; border: none; border-radius: 10px;
        padding: 0.5rem 2rem; font-weight: 600;
        transition: all 0.3s; cursor: pointer;
    }
    .stButton > button:hover {
        box-shadow: 0 4px 20px rgba(108,99,255,0.4);
        transform: translateY(-2px);
    }
    </style>
    ''', unsafe_allow_html=True)
