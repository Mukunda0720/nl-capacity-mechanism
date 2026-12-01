"""Dutch capacity mechanism dashboard, v3: built for a quick scan.

Run locally: streamlit run app/streamlit_app.py
Reads only results/ (no raw data needed).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="NL capacity mechanism", layout="wide")

import ui  # noqa: E402
from views import demand, households, method, overview, policy, price, threshold  # noqa: E402

ui.init_state()
ui.PAGES = {
    "overview": st.Page(overview.render, title="Overview", url_path="overview", default=True),
    "demand": st.Page(demand.render, title="Data-centre demand", url_path="demand"),
    "threshold": st.Page(threshold.render, title="The 400 MW", url_path="threshold"),
    "price": st.Page(price.render, title="Price and auction design", url_path="price"),
    "policy": st.Page(policy.render, title="Procurement policy", url_path="policy"),
    "households": st.Page(households.render, title="Who pays", url_path="households"),
    "method": st.Page(method.render, title="How it works", url_path="method"),
}
nav = st.navigation(list(ui.PAGES.values()))
ui.sidebar()
nav.run()
ui.write_query_params()
