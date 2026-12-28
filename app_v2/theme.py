"""Editorial visual design system for Dutch Capacity Mechanism Dashboard v2.

Palette: TU Delft Navy (#0C2340), Cyan (#00A6D6), Slate (#4A5568), Warm Coral (#D94E4E),
Amber (#D9822B), Emerald (#1B8A5A), and Soft Mist background (#F7F9FC).
"""
from __future__ import annotations

import html
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------- Color tokens
NAVY = "#0C2340"
CYAN = "#00A6D6"
SLATE = "#4A5568"
CORAL = "#D94E4E"
AMBER = "#D9822B"
EMERALD = "#1B8A5A"
MIST = "#F7F9FC"
CARD_BG = "#FFFFFF"
BORDER = "#E2E8F0"
INK = "#1A202C"
MUTED = "#64748B"

ACCENT_MAP: dict[str, str] = {
    "navy": NAVY,
    "cyan": CYAN,
    "slate": SLATE,
    "coral": CORAL,
    "amber": AMBER,
    "emerald": EMERALD,
}

TONE_STYLES: dict[str, tuple[str, str, str]] = {
    # tone -> (left_border, background, title_color)
    "info": (CYAN, "#F0F9FF", NAVY),
    "warning": (AMBER, "#FFFBEB", "#92400E"),
    "alert": (CORAL, "#FEF2F2", "#991B1B"),
    "positive": (EMERALD, "#ECFDF5", "#065F46"),
    "neutral": (SLATE, "#F8FAFC", NAVY),
    "analogy": (NAVY, "#EEF2F7", NAVY),
}

SECTOR_COLORS: dict[str, str] = {
    "households": NAVY,
    "other small users": CYAN,
    "industry": EMERALD,
    "data centres": AMBER,
}

PLOTLY_CONFIG: dict[str, object] = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}


# --------------------------------------------------------------------------- Mode helper
def is_technical() -> bool:
    """Return True when the user toggled Technical Deep-Dive mode in the sidebar."""
    return st.session_state.get("audience_mode", "Plain-English Story") == "Technical Deep-Dive"


# --------------------------------------------------------------------------- Formatting
def fmt_eur_m(val: float, decimals: int = 0, signed: bool = False) -> str:
    """Format a value in EUR millions, e.g. 'EUR 514 M' or '+EUR 290 M'."""
    if signed:
        sign = "+" if val > 0 else ("-" if val < 0 else "")
        return f"{sign}EUR {abs(val):,.{decimals}f} M"
    if val < 0:
        return f"-EUR {abs(val):,.{decimals}f} M"
    return f"EUR {val:,.{decimals}f} M"


def fmt_gw(val: float, decimals: int = 2) -> str:
    """Format gigawatts, e.g. '1.64 GW'."""
    return f"{val:,.{decimals}f} GW"


def fmt_twh(val: float, decimals: int = 1) -> str:
    """Format terawatt-hours, e.g. '10.8 TWh'."""
    return f"{val:,.{decimals}f} TWh"


def fmt_pct(val: float, decimals: int = 0) -> str:
    """Format a 0..1 fraction as a percentage string, e.g. 0.32 -> '32%'."""
    return f"{val * 100:.{decimals}f}%"


# --------------------------------------------------------------------------- Global CSS
_THEME_CSS = f"""
<style>
/* Clean editorial canvas */
.stApp {{
    background-color: {MIST};
    color: {INK};
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}}
header[data-testid="stHeader"] {{
    background: rgba(247, 249, 252, 0.85);
    backdrop-filter: blur(8px);
}}
#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
[data-testid="stStatusWidget"] {{visibility: hidden;}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1220px;
}}

/* Sidebar polish */
section[data-testid="stSidebar"] {{
    background-color: {CARD_BG};
    border-right: 1px solid {BORDER};
}}
section[data-testid="stSidebar"] .block-container {{
    padding-top: 1.25rem;
}}

/* Hero banner */
.v2-hero {{
    background: linear-gradient(135deg, {NAVY} 0%, #14365D 62%, #0F4C75 100%);
    color: #FFFFFF;
    border-radius: 16px;
    padding: 1.85rem 2.1rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 10px 28px rgba(12, 35, 64, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.08);
}}
.v2-hero-kicker {{
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: {CYAN};
    margin-bottom: 0.45rem;
}}
.v2-hero-title {{
    font-size: clamp(1.55rem, 2.6vw, 2.25rem);
    font-weight: 800;
    line-height: 1.18;
    margin: 0 0 0.65rem 0;
    color: #FFFFFF;
}}
.v2-hero-sub {{
    font-size: 1.02rem;
    line-height: 1.55;
    color: rgba(255, 255, 255, 0.88);
    max-width: 860px;
    margin: 0;
}}
.v2-badge-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1.05rem;
}}
.v2-hero-pill {{
    display: inline-block;
    padding: 0.28rem 0.72rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(255, 255, 255, 0.13);
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.22);
}}

/* Pill badges */
.v2-pill {{
    display: inline-block;
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.01em;
    vertical-align: middle;
}}

/* KPI cards */
.v2-kpi {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-top: 4px solid {NAVY};
    border-radius: 12px;
    padding: 1.15rem 1.25rem;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    height: 100%;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}}
.v2-kpi:hover {{
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.07);
}}
.v2-kpi-label {{
    font-size: 0.80rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: {SLATE};
    margin-bottom: 0.35rem;
}}
.v2-kpi-value {{
    font-size: clamp(1.35rem, 2.1vw, 1.85rem);
    font-weight: 800;
    line-height: 1.18;
    color: {NAVY};
    margin-bottom: 0.40rem;
}}
.v2-kpi-sub {{
    font-size: 0.86rem;
    line-height: 1.45;
    color: {MUTED};
}}

/* Section headers */
.v2-sec {{
    margin: 1.85rem 0 0.95rem 0;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid {BORDER};
}}
.v2-sec-top {{
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    margin-bottom: 0.25rem;
}}
.v2-sec-step {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    white-space: nowrap;
    flex-shrink: 0;
    margin-top: 0.28rem;
    background: {NAVY};
    color: #FFFFFF;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
}}
.v2-sec-title {{
    font-size: 1.32rem;
    font-weight: 750;
    color: {NAVY};
    margin: 0;
}}
.v2-sec-sub {{
    font-size: 0.94rem;
    color: {SLATE};
    margin: 0.25rem 0 0 0;
    line-height: 1.48;
}}

/* Insight / callout boxes */
.v2-insight {{
    border-radius: 10px;
    padding: 0.95rem 1.15rem;
    margin: 0.75rem 0 1rem 0;
    border: 1px solid {BORDER};
    border-left-width: 4px;
}}
.v2-insight-title {{
    font-size: 0.92rem;
    font-weight: 700;
    margin-bottom: 0.28rem;
}}
.v2-insight-body {{
    font-size: 0.90rem;
    line-height: 1.52;
    color: {INK};
    margin: 0;
}}

/* Visual analogy box */
.v2-analogy {{
    background: #FFFFFF;
    border: 1px dashed {CYAN};
    border-radius: 12px;
    padding: 1.0rem 1.2rem;
    margin: 0.75rem 0;
}}
.v2-analogy-title {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {NAVY};
    margin-bottom: 0.3rem;
}}
.v2-analogy-body {{
    font-size: 0.90rem;
    line-height: 1.5;
    color: {SLATE};
    margin: 0;
}}

/* Chart header (wraps cleanly at any column width, avoids SVG title clipping) */
.v2-chart-hdr {{
    margin: 0.35rem 0 0.30rem 0;
}}
.v2-chart-title {{
    font-size: 1.02rem;
    font-weight: 700;
    line-height: 1.32;
    color: {NAVY};
    margin: 0;
}}
.v2-chart-sub {{
    font-size: 0.84rem;
    line-height: 1.42;
    color: {MUTED};
    margin: 0.16rem 0 0 0;
}}

/* Make Streamlit containers look crisp */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {CARD_BG};
    border-radius: 12px !important;
    border-color: {BORDER} !important;
}}
</style>
"""


def inject_theme() -> None:
    """Inject the Dashboard v2 editorial CSS into the active Streamlit page."""
    st.markdown(_THEME_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- UI Components
def badge_pill(text: str, tone: str = "navy") -> str:
    """Return an HTML pill badge string."""
    palette = {
        "navy": (NAVY, "#FFFFFF"),
        "cyan": ("#E0F4FB", NAVY),
        "coral": ("#FEE2E2", "#991B1B"),
        "amber": ("#FEF3C7", "#92400E"),
        "emerald": ("#D1FAE5", "#065F46"),
        "slate": ("#E2E8F0", SLATE),
    }
    bg, fg = palette.get(tone, palette["navy"])
    safe = html.escape(text)
    return f'<span class="v2-pill" style="background:{bg};color:{fg};">{safe}</span>'


def hero_banner(
    kicker: str,
    title: str,
    subtitle: str,
    badges: list[str] | None = None,
) -> None:
    """Render an executive dark-navy editorial hero banner."""
    pills_html = ""
    if badges:
        pills = "".join(f'<span class="v2-hero-pill">{html.escape(b)}</span>' for b in badges)
        pills_html = f'<div class="v2-badge-row">{pills}</div>'
    st.markdown(
        f"""
        <div class="v2-hero">
            <div class="v2-hero-kicker">{html.escape(kicker)}</div>
            <div class="v2-hero-title">{html.escape(title)}</div>
            <p class="v2-hero-sub">{html.escape(subtitle)}</p>
            {pills_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = "navy",
) -> None:
    """Render a crisp white KPI card with a colored top accent bar."""
    color = ACCENT_MAP.get(accent, accent if accent.startswith("#") else NAVY)
    sub_html = f'<div class="v2-kpi-sub">{html.escape(subtext)}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="v2-kpi" style="border-top-color:{color};">
            <div class="v2-kpi-label">{html.escape(label)}</div>
            <div class="v2-kpi-value">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_box(title: str, body: str, tone: str = "info") -> None:
    """Render a refined editorial callout box.

    tone: 'info', 'warning', 'alert', 'positive', 'neutral', or 'analogy'.
    """
    border_c, bg_c, title_c = TONE_STYLES.get(tone, TONE_STYLES["info"])
    st.markdown(
        f"""
        <div class="v2-insight" style="border-left-color:{border_c};background:{bg_c};">
            <div class="v2-insight-title" style="color:{title_c};">{html.escape(title)}</div>
            <p class="v2-insight-body">{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def analogy_box(title: str, body: str) -> None:
    """Render a clean dashed-border analogy box for plain-English intuition."""
    st.markdown(
        f"""
        <div class="v2-analogy">
            <div class="v2-analogy-title">{html.escape(title)}</div>
            <p class="v2-analogy-body">{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(
    step_num: int | str | None,
    title: str,
    subtitle: str = "",
) -> None:
    """Render a story-act or lab section header with an optional step pill."""
    if step_num is not None and str(step_num).strip() != "":
        step_txt = f"Act {step_num}" if isinstance(step_num, int) else str(step_num)
        step_html = f'<span class="v2-sec-step">{html.escape(step_txt)}</span>'
    else:
        step_html = ""
    sub_html = f'<p class="v2-sec-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.markdown(
        f"""
        <div class="v2-sec">
            <div class="v2-sec-top">
                {step_html}
                <h2 class="v2-sec-title">{html.escape(title)}</h2>
            </div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_header(title: str, subtitle: str = "") -> None:
    """Render a responsive HTML chart title and optional muted subtitle above a Plotly chart.

    Wraps cleanly in narrow multi-column layouts so SVG titles never clip.
    Pass `title=""` to `plotly_layout(...)` when using `chart_header`.
    """
    sub_html = f'<div class="v2-chart-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="v2-chart-hdr">
            <div class="v2-chart-title">{html.escape(title)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def plotly_layout(
    fig: go.Figure,
    title: str = "",
    height: int = 400,
    legend: bool = True,
    x_title: str = "",
    y_title: str = "",
) -> go.Figure:
    """Apply consistent TU Delft editorial styling to a Plotly figure.

    Guarantees clean separation between chart title (pinned to container top),
    horizontal legend (just above plot area), and axis tick/title labels via
    generous margins and `automargin=True`. Never passes invalid `yref` to Legend.
    """
    if title and legend:
        top_margin = 92
    elif title:
        top_margin = 58
    elif legend:
        top_margin = 46
    else:
        top_margin = 24

    layout_kwargs: dict[str, object] = dict(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
            size=13,
            color=INK,
        ),
        margin=dict(l=48, r=36, t=top_margin, b=48, pad=4),
        showlegend=legend,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER, font=dict(size=13, color=INK)),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(255,255,255,0.85)",
            tracegroupgap=8,
        ),
    )
    if title:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=15, color=NAVY, family="Inter, sans-serif"),
            x=0.0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            yref="container",
            pad=dict(b=10),
        )
    fig.update_layout(**layout_kwargs)

    xaxis_kwargs: dict[str, object] = dict(
        tickfont=dict(size=12, color=SLATE),
        gridcolor="#EDF2F7",
        zerolinecolor="#CBD5E1",
        automargin=True,
    )
    if x_title:
        xaxis_kwargs["title_text"] = x_title
        xaxis_kwargs["title_font"] = dict(size=13, color=SLATE)
        xaxis_kwargs["title_standoff"] = 10
    fig.update_xaxes(**xaxis_kwargs)

    yaxis_kwargs: dict[str, object] = dict(
        tickfont=dict(size=12, color=SLATE),
        gridcolor="#EDF2F7",
        zerolinecolor="#CBD5E1",
        automargin=True,
    )
    if y_title:
        yaxis_kwargs["title_text"] = y_title
        yaxis_kwargs["title_font"] = dict(size=13, color=SLATE)
        yaxis_kwargs["title_standoff"] = 10
    fig.update_yaxes(**yaxis_kwargs)
    return fig


REPO_URL = "https://github.com/Mukunda0720/nl-capacity-mechanism"
LINKEDIN_URL = "https://www.linkedin.com/in/mukunda-badarinath-79b282213"
BRIEF_URL = f"{REPO_URL}/raw/main/report/brief.pdf"
REPORT_URL = f"{REPO_URL}/raw/main/report/report.pdf"


def render_about_box() -> None:
    """Render author attribution, public-data disclaimer, and primary links."""
    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            f"**About.** Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft). December 2026. "
            f"Version 3.5. Built from public data only. Not a substitute for TenneT's own models. Cost results rest on a public "
            f"supply curve and assumed bids, and hold energy-market income constant, so savings are upper bounds. "
            f"[Two-page brief]({BRIEF_URL}) · [Full report]({REPORT_URL}) · "
            f"[Repository]({REPO_URL}) · [LinkedIn]({LINKEDIN_URL}). "
            f"Comments welcome."
        )
