"""Dutch Capacity Mechanism Dashboard — Executive Story & Interactive Labs.

Run locally:
    streamlit run app/streamlit_app.py   (or streamlit run app_v2/streamlit_app.py)

Reads only precomputed public results/ via app_v2/data_bridge.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

st.set_page_config(
    page_title="NL Capacity Mechanism (2029-30) — Executive Explorer",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

from app_v2 import theme  # noqa: E402
from app_v2.pages import auction_lab, demand_grid, fairness_flex, story  # noqa: E402

AUDIENCE_MODES = ("Plain-English Story", "Technical Deep-Dive")


def _render_sidebar() -> None:
    """Minimal, uncluttered sidebar with 1-click Audience Mode toggle."""
    if "audience_mode" not in st.session_state:
        st.session_state["audience_mode"] = AUDIENCE_MODES[0]

    with st.sidebar:
        st.markdown(
            f"""
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:1.12rem;font-weight:800;color:{theme.NAVY};line-height:1.25;">
                    NL Capacity Mechanism
                </div>
                <div style="font-size:0.82rem;color:{theme.MUTED};margin-top:0.1rem;">
                    2029-30 Y-1 Auction Explorer
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("**Audience Mode**")
        selected = st.radio(
            "Audience Mode",
            options=list(AUDIENCE_MODES),
            index=AUDIENCE_MODES.index(st.session_state["audience_mode"]),
            label_visibility="collapsed",
            key="_audience_mode_widget",
        )
        st.session_state["audience_mode"] = selected

        if selected == "Plain-English Story":
            st.caption("Intuitive framing, plain-English captions, and visual analogies.")
        else:
            st.caption("Reveals exact model parameters, CSV sources, and technical expanders.")

        st.divider()
        st.caption(
            "**Data:** TenneT MVZ 2026, ERAA 2025, CBS StatLine, PBL KEV 2026, Elia, ACER, ACM draft network tariffs "
            "and JAO Core FBMC. Money is shown as national totals (EUR M/yr) or EUR/MWh. "
            "Built from public data only. Not a substitute for TenneT's own models."
        )


def main() -> None:
    theme.inject_theme()

    pages = {
        "story": st.Page(
            story.render,
            title="Executive Story",
            icon=":material/auto_stories:",
            url_path="story",
            default=True,
        ),
        "auction_lab": st.Page(
            auction_lab.render,
            title="Auction Lab",
            icon=":material/tune:",
            url_path="auction-lab",
        ),
        "demand_grid": st.Page(
            demand_grid.render,
            title="Demand & Grid Reality",
            icon=":material/bolt:",
            url_path="demand-grid",
        ),
        "fairness_flex": st.Page(
            fairness_flex.render,
            title="Fairness & Flex Contracts",
            icon=":material/balance:",
            url_path="fairness-flex",
        ),
    }
    st.session_state["_v2_pages"] = pages

    nav = st.navigation(list(pages.values()))
    _render_sidebar()
    nav.run()
    theme.render_about_box()


if __name__ == "__main__":
    main()
