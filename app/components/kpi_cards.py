import streamlit as st


def render_kpi(
    label: str,
    value: str,
    delta: str = '',
    icon: str = ''
):
    st.markdown(
        f'''
        <div class="kpi-card">
            <div class="kpi-label">
                {icon} {label}
            </div>

            <div class="kpi-value">
                {value}
            </div>

            {
                f'<div class="kpi-delta">▲ {delta}</div>'
                if delta else ''
            }
        </div>
        ''',
        unsafe_allow_html=True
    )


def render_kpi_row(kpis: list):
    """
    kpis:
    list of dicts with:
    label, value, delta, icon
    """

    cols = st.columns(len(kpis))

    for col, kpi in zip(cols, kpis):

        with col:
            render_kpi(**kpi)