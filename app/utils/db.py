import streamlit as st
from sqlalchemy import create_engine, text
import pandas as pd

@st.cache_resource
def get_engine():
    cfg = st.secrets['mysql']

    url = (
        f"mysql+mysqlconnector://"
        f"{cfg['user']}:{cfg['password']}"
        f"@{cfg['host']}:{cfg['port']}"
        f"/{cfg['database']}"
    )

    return create_engine(url)

def run_query(sql: str) -> pd.DataFrame:

    engine = get_engine()

    with engine.connect() as conn:
        return pd.read_sql(
            text(sql),
            conn
        )