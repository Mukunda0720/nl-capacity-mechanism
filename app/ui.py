"""Shared rules for the v2 dashboard: colours, Plotly template, number formats, glossary, state and page layout.

Every page imports this module, so every page follows the same rules.
"""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path
from typing import Callable

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src import dashboard_model as dm  # noqa: E402

RES = ROOT / "results"
REPO_URL = "https://github.com/Mukunda0720/nl-capacity-mechanism"
LINKEDIN_URL = "https://www.linkedin.com/in/mukunda-badarinath-79b282213"
BRIEF_URL = f"{REPO_URL}/raw/main/report/brief.pdf"
REPORT_URL = f"{REPO_URL}/raw/main/report/report.pdf"
SCOPE = ("A transparent public study built on TenneT's published MVZ 2026 runs and public data. "
         "Not a substitute for TenneT's own models.")

# ------------------------------------------------------------------ colours (Okabe-Ito, one meaning each)
VERMILLION, ORANGE, BLUE, SKY, GREEN, YELLOW = "#D55E00", "#E69F00", "#0072B2", "#56B4E9", "#009E73", "#F0E442"
GREY, LIGHT_GREY, INK = "#8C8C8C", "#D0D0D0", "#2b2b2b"
BAND, BAND_INNER = "rgba(0,114,178,0.15)", "rgba(0,114,178,0.30)"
MVZ_HIGH, MVZ_LOW, MODEL = VERMILLION, ORANGE, BLUE
GROUPS = {"households": BLUE, "other small users": SKY, "industry": GREEN, "data centres": YELLOW}
PLOTLY_CONFIG = {"displaylogo": False, "modeBarButtons": [["toImage"]]}

# ------------------------------------------------------------------ number rules (same everywhere)
def mw(x: float) -> str:
    return f"{round(x / 10) * 10:,.0f} MW"


def gw(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f} GW"


def twh(x: float) -> str:
    return f"{x:,.1f} TWh"


def meur(x: float) -> str:
    return f"EUR {x:,.0f} M"


def eur(x: float) -> str:
    return f"EUR {x:,.1f}"


def pct(x: float, d: int = 0) -> str:
    return f"{x * 100:.{d}f}%"


def rng(a: float, b: float, unit: str) -> str:
    """Ranges as '160 to 490 MW', with the same rounding as single numbers."""
    lo, hi = min(a, b), max(a, b)
    if unit == "MW":
        return f"{round(lo / 10) * 10:,.0f} to {round(hi / 10) * 10:,.0f} MW"
    if unit == "TWh":
        return f"{lo:,.1f} to {hi:,.1f} TWh"
    if unit == "GW":
        return f"{lo:,.2f} to {hi:,.2f} GW"
    if unit == "EUR M":
        return f"EUR {lo:,.0f} to {hi:,.0f} M"
    if unit == "EUR":
        return f"EUR {lo:,.1f} to {hi:,.1f}"
    if unit == "%":
        return f"{lo * 100:.0f}% to {hi * 100:.0f}%"
    raise ValueError(unit)


BID_NOTE = ("Euro ranges run from our default bid rule (first) to the Belgian-calibrated rule (second), so a range "
            "can fall.")


DD_NOTE = ("Costs are for 2029-30 with the whole volume at Y-1, an IPC of 30 kEUR/MW a year and the same exemption "
           "for closing units. Pay-as-bid, the published design direction (TenneT, 6 July 2026), runs from the lowest "
           "to the highest combination of bid rule and bidding (cost-based or shaded towards the expected clearing "
           "price). Pay-as-cleared, the CISAF fast-track design and the position argued by Energie-Nederland, uses "
           "the same volumes. The pricing rule is still in the design phase. Pay-as-clear reference ranges for later "
           "years run from our default bid rule (first) to the Belgian-calibrated rule (second), so they can fall.")
PLANNED = "Planned: 90% on R2 combined, 10% per kWh"
ACM_WINDOWS = "R3 ACM windows (sensitivity)"


def dd_costs(case: str = "coordinated", ipc: float = 30.0, cleared: bool = False) -> pd.DataFrame:
    """2029-30 at Y-1 (src/design_direction.py). Pay-as-bid: the four bid-rule and bidding combinations. With
    cleared=True: pay-as-cleared on the same volumes, IPC and exemption, one row per bid rule."""
    d = csv("dd_costs.csv")
    d = d[(d.case == case) & (d.ipc == ipc)]
    return d[d.bids == "clear"] if cleared else d[d.bids != "clear"]


def dd_household(case: str = "coordinated", rule: str = PLANNED, sized: str = "MVZ high") -> pd.DataFrame:
    """EUR per household and device savings under the design direction, low and high end."""
    d = csv("dd_household.csv")
    return d[(d.case == case) & (d.rule == rule) & (d.sized == sized)].set_index("end")


def bid(default: float, belgian: float, unit: str) -> str:
    """A bid-rule range in fixed order, default first, Belgian-calibrated second. One value if both round the same."""
    f = {"EUR M": lambda x: f"{x:,.0f}", "EUR": lambda x: f"{x:,.1f}", "%": lambda x: f"{x * 100:.0f}%",
         "kEUR": lambda x: f"{x:,.0f}"}[unit]
    a, b = f(default), f(belgian)
    core = a if a == b else f"{a} to {b}"
    return {"EUR M": f"EUR {core} M", "EUR": f"EUR {core}", "%": core, "kEUR": f"{core} kEUR/MW/yr"}[unit]


# ------------------------------------------------------------------ glossary
GLOSSARY = {
    "LOLE": "Loss of load expectation. The expected number of hours a year in which demand cannot be met. "
            "The Dutch standard is 4 hours.",
    "Firm capacity": "Capacity that can be relied on in scarce hours. 1 MW of perfectly firm capacity is always "
                     "available.",
    "Derating": "The share of a unit's capacity that counts as firm. A gas plant counts for about 84%, a battery "
                "for much less.",
    "Pay-as-clear": "Every accepted unit is paid the same clearing price, set by the last unit needed.",
    "Pay-as-bid": "Every accepted unit is paid its own bid. Here bids are assumed truthful, so it is a lower bound.",
    "Demand curve": "How much the auction buys at each price. Vertical: a fixed volume. Sloped: it buys a bit less "
                    "when prices are high and a bit more when they are low.",
    "MVZ high and low": "TenneT's two demand scenarios in the Monitor Voorzieningszekerheid 2026 (MVZ 2026).",
    "Coordinated case": "TenneT's run in which neighbouring countries also act. The Netherlands then adds 0.4 GW.",
    "Only-NL case": "TenneT's run in which only the Netherlands acts. It then adds 3.7 GW, because part leaks "
                    "abroad. Shown as the upper bound.",
    "Over-forecast cost": "What buying for MVZ high costs above buying for the demand that actually comes. Shown at "
                    "0 MW extra connections (the floor). It is close to zero above about 500 MW.",
    "R2": "Cost-reflective scarcity. Each hour is weighted by the chance of a shortage across NL, BE, DE, GB and DK.",
    "R3": "ACM tariff windows, a sensitivity. Small users pay by ACM's time-of-use windows. Large users stay on R2.",
    "Threshold X": "Extra new data-centre load by 2030 that the coordinated run can absorb before the Dutch 400 MW "
                   "comes back.",
    "CISAF band": "The Commission's target model sets the main auction, four to six years ahead, at 75% to 90% of "
                  "the estimated target demand (C/2025/3602, Annex I, criterion 10). The rest is bought closer to "
                  "delivery.",
    "Compliant baseline": "Buy 90% of the MVZ high volume at T-4 and top up to MVZ high at T-1. The compliant "
                          "policy closest to buying all of MVZ high at T-4.",
    "Bid rule": "How existing units bid: the share of their fixed costs they recover in the energy market. Our "
                "default is 0.5. A rule calibrated to Belgian bids gives 0.28 and higher bids.",
    "System resource cost": "What the whole system spends: the auction cost paid by consumers plus what data "
                            "centres spend on their own capacity or lose in curtailed computing.",
    "Transfer": "A cost that moves from one group to another without changing the system's total, such as data "
                "centres paying for capacity that consumers paid for before.",
    "CBS trigger": "The CBS-measured data-centre use in 2030 at which the Dutch need in TenneT's coordinated run "
                   "returns: about 10.8 to 13.7 TWh. It rests only on TenneT's runs and the identity.",
    "Identity": "Flat data-centre load and perfectly firm capacity cancel hour by hour. 1 MW less load means 1 MW "
                "less firm capacity (MVZ 2026 footnote 20).",
}


def terms(*names: str) -> None:
    """A popover that explains the technical terms used on the page."""
    with st.popover("Terms", icon=":material/help:", width="stretch"):
        for n in names:
            st.markdown(f"**{n}.** {GLOSSARY[n]}")


def tip(name: str) -> str:
    return GLOSSARY[name]


# ------------------------------------------------------------------ state, presets, query params
DESIGN_KEYS = {"sloped": "Pay-as-clear, sloped demand (default)", "stepped": "Pay-as-clear, stepped supply",
               "bid": "Pay-as-bid (truthful bids, lower bound)"}
DESIGN_SHORT = {"sloped": "pay-as-clear with sloped demand", "stepped": "pay-as-clear with vertical demand",
                "bid": "pay-as-bid (truthful bids, lower bound)"}
CAP_KEYS = {"none": "No cap", "25": "Existing units capped at 25 kEUR/MW", "30": "Existing units capped at 30 kEUR/MW"}
CAP_SHORT = {"none": "no cap", "25": "existing units capped at 25 kEUR/MW", "30": "existing units capped at 30 kEUR/MW"}
CASE_SHORT = {"coordinated": "coordinated case", "only NL": "Netherlands alone (upper bound)"}
RULE_SHORT = {"R3": "ACM tariff windows", "R2 combined": "cost-reflective scarcity"}
POLICY_SHORT = {dm.POLICIES[0]: "buy for MVZ high", dm.POLICIES[1]: "MVZ high system, MVZ low data-centre path"}

DEFAULTS: dict[str, object] = dict(preset="tennet", case="coordinated", design="sloped", cap="none", rule="R3",
                                   ict=0.0, extra=0, policy=dm.POLICIES[0], basis="growth", year="2030",
                                   scen35=False, arch=dm.archetypes()[0], vat=False)
PRESETS = {
    "tennet": ("TenneT coordinated, planned tariffs", {}),
    "nl": ("Netherlands alone (upper bound)", dict(case="only NL")),
    "cap": ("Design with a cap on existing units", dict(cap="25")),
    "r2": ("Cost-reflective scarcity", dict(rule="R2 combined")),
}
PRESET_KEYS = ("case", "design", "cap", "rule", "ict", "extra")


def _parse(raw: str, default: object) -> object:
    if isinstance(default, bool):
        return raw in ("1", "true", "True")
    if isinstance(default, int):
        return int(float(raw))
    if isinstance(default, float):
        return float(raw)
    return raw


def init_state() -> None:
    ss, qp = st.session_state, st.query_params
    for k, v in DEFAULTS.items():
        if k not in ss:
            try:
                ss[k] = _parse(qp[k], v) if k in qp else v
            except (ValueError, TypeError):
                ss[k] = v


def write_query_params() -> None:
    """Store every non-default choice in the URL, so a copied link reopens the same view."""
    ss = st.session_state
    st.query_params.from_dict({k: str(ss[k]) for k, v in DEFAULTS.items() if ss[k] != v})


def apply_preset() -> None:
    ss = st.session_state
    key = ss["w_preset"]
    ss["preset"] = key
    for k in PRESET_KEYS:
        ss[k] = DEFAULTS[k]
    for k, v in PRESETS[key][1].items():
        ss[k] = v


def reset() -> None:
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.query_params.clear()


GLOBAL_CSS = """<style>
[data-testid="stMetricValue"] {font-size: clamp(1.35rem, 2.4vw, 2.1rem);}
[data-testid="stMetricValue"] > div {white-space: normal; overflow: visible; text-overflow: clip;}
[data-testid="stMetricLabel"] p {white-space: normal;}
[data-testid="stPopover"] button p {white-space: nowrap;}
.stMarkdownBadge {white-space: normal !important; overflow: visible !important; text-overflow: clip !important; height: auto !important;}
</style>"""


def sidebar() -> None:
    ss = st.session_state
    st.html(GLOBAL_CSS)
    st.sidebar.button("Reset to default", on_click=reset, width="stretch")
    ss["w_preset"] = ss["preset"]
    st.sidebar.selectbox("Scenario preset", list(PRESETS), format_func=lambda k: PRESETS[k][0], key="w_preset",
                         on_change=apply_preset)
    st.sidebar.caption("Each page shows its own controls above its main chart.")


def control(kind: str, key: str, label: str, options=None, fmt: Callable | None = None, **kw):
    """A widget bound to the persistent state key. Widget state lives under w_<key>, the value under <key>."""
    ss, wk = st.session_state, f"w_{key}"
    ss[wk] = ss[key]

    def sync() -> None:
        if ss[wk] is not None:
            ss[key] = ss[wk]
        else:
            ss[wk] = ss[key]

    fmt = fmt or (lambda x: x)
    if kind == "seg":
        st.segmented_control(label, options, format_func=fmt, key=wk, on_change=sync, **kw)
    elif kind == "radio":
        st.radio(label, options, format_func=fmt, key=wk, on_change=sync, horizontal=True, **kw)
    elif kind == "slider":
        st.slider(label, key=wk, on_change=sync, **kw)
    elif kind == "toggle":
        st.toggle(label, key=wk, on_change=sync, **kw)
    elif kind == "select":
        st.selectbox(label, options, format_func=fmt, key=wk, on_change=sync, **kw)
    return ss[key]


def showing(*parts: str) -> None:
    st.caption("**Showing:** " + ", ".join(p for p in parts if p))


def extra_text(extra: int) -> str:
    return "0 MW extra connections (floor)" if extra == 0 else f"{extra:,} MW extra connections"


# ------------------------------------------------------------------ data access (cached)
# The caches are keyed on each file's modification time, so a deploy with new results files is read at once,
# without a reboot of the running app.
def _mtime(name: str) -> float:
    return (RES / name).stat().st_mtime


@st.cache_data(show_spinner=False)
def _csv(name: str, mtime: float) -> pd.DataFrame:
    return pd.read_csv(RES / name)


def csv(name: str) -> pd.DataFrame:
    return _csv(name, _mtime(name))


@st.cache_data(show_spinner=False)
def _grid(mtime: float) -> pd.DataFrame:
    g = pd.read_csv(RES / "dash_policy_grid.csv.gz")
    return g.set_index(["case", "design", "cap", "ict", "policy", "extra_mw"]).sort_index()


def grid() -> pd.DataFrame:
    return _grid(_mtime("dash_policy_grid.csv.gz"))


def ratio_txt(x: float) -> str:
    return f"{x:.1f}" if x < 2 else f"{x:.0f}"


def step_ratio(case: str = "coordinated", design: str = "sloped") -> str:
    """c / (a + b) across the two bid rules, as 'about 0.7 to 6 euros per euro of extra capacity, depending on the
    size of the price step'. Pay-as-clear only (v3_bid_rule_range.csv); pay-as-bid falls back to the sloped design."""
    d = csv("v3_bid_rule_range.csv")
    d = d[(d.case == case) & (d.design == ("clear" if design == "stepped" else "sloped"))].inframarginal_per_extra
    lo, hi = ratio_txt(float(d.min())), ratio_txt(float(d.max()))
    core = lo if lo == hi else f"{lo} to {hi}"
    return (f"about {core} euros per euro of extra capacity"
            + (", depending on the size of the price step" if lo != hi else ""))


def policy(case: str, design: str, cap: str, ict: float, pol: str, extra: int) -> pd.Series:
    """Mean policy outcome over 2,000 draws, looked up from the precomputed grid."""
    return grid().loc[(case, DESIGN_KEYS[design], CAP_KEYS[cap], float(ict), pol, int(extra))]


@st.cache_data(show_spinner=False)
def results_zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(RES.glob("*.csv")):
            z.write(f, f.name)
    return buf.getvalue()


# ------------------------------------------------------------------ page layout
ROBUST = {
    "threshold": ("green", ":material/verified:", "Robust: built on TenneT's runs"),
    "demand": ("orange", ":material/rule:", "Conditional"),
    "x": ("orange", ":material/rule:", "Conditional: measured from our median draw"),
    "households": ("blue", ":material/tune:", "Range: depends on tariff weights not yet public"),
    "price": ("gray", ":material/science:", "Exploratory: depends on our own supply curve"),
}


def badge_md(key: str) -> str:
    """Robustness label as Streamlit badge markdown."""
    color, icon, text = ROBUST[key]
    return f":{color}-badge[{icon} {text}]"


def headline(text: str, scope: str | None = None, robust: str | None = None) -> None:
    st.title(text)
    if robust:
        st.markdown(badge_md(robust))
    if scope:
        st.caption(scope)


def metrics(items: list[tuple[str, str, str | None]]) -> None:
    cols = st.columns(len(items))
    for c, (label, value, help_) in zip(cols, items):
        c.metric(label, value, help=help_)


def style(fig: go.Figure, height: int = 400, legend: bool = False) -> go.Figure:
    fig.update_layout(template="plotly_white", height=height, font=dict(size=14, color=INK),
                      margin=dict(l=10, r=30, t=20, b=10), showlegend=legend, hoverlabel=dict(font_size=14),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None))
    fig.update_xaxes(title_font_size=14, tickfont_size=13, gridcolor="#eeeeee")
    fig.update_yaxes(title_font_size=14, tickfont_size=13, gridcolor="#eeeeee")
    return fig


def hero(fig: go.Figure, title: str, subtitle: str, source: str, height: int = 400, legend: bool = False) -> None:
    st.subheader(title)
    st.caption(subtitle)
    st.plotly_chart(style(fig, height, legend), config=PLOTLY_CONFIG, width="stretch")
    st.caption(f"Source: {source}")


def means(bullets: list[str]) -> None:
    st.markdown("#### What this means")
    st.markdown("\n".join(f"- {b}" for b in bullets))


def numbers(tables: list[tuple[str, pd.DataFrame, dict[str, str]]], extra: Callable | None = None) -> None:
    with st.expander("Show the numbers"):
        for i, (title, df, fmt) in enumerate(tables):
            st.markdown(f"**{title}**")
            cfg = {c: st.column_config.NumberColumn(c, format=f) for c, f in fmt.items()}
            st.dataframe(df, hide_index=True, width="stretch", column_config=cfg)
            st.download_button("Download CSV", df.to_csv(index=False).encode(), file_name=f"{_slug(title)}.csv",
                               mime="text/csv", key=f"dl_{_slug(title)}_{i}")
        if extra:
            extra()


def caveats(lines: list[str]) -> None:
    with st.expander("Caveats for this page"):
        st.markdown("\n".join(f"- {c}" for c in lines))


def _slug(s: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in s.lower()).strip("_")[:50]


def end_label(fig: go.Figure, x: float, y: float, text: str, color: str, xshift: int = 8) -> None:
    """Direct label at the end of a line, instead of a legend."""
    fig.add_annotation(x=x, y=y, text=f"<b>{text}</b>", showarrow=False, xanchor="left", xshift=xshift,
                       font=dict(color=color, size=13))


CSS = """
<style>
.chain {display:flex; flex-wrap:wrap; align-items:stretch; gap:8px; margin:8px 0 4px 0;}
.chain .box {flex:1 1 140px; min-width:140px; border:1px solid #d9d9d9; border-radius:8px; padding:12px 14px; background:#fafafa;}
.chain .box .lab {font-size:13px; color:#555;}
.chain .box .num {font-size:21px; font-weight:700; color:#0072B2; margin:2px 0;}
.chain .box .txt {font-size:13px; color:#444;}
.chain .arrow {flex:0 0 auto; align-self:center; font-size:26px; color:#8C8C8C;}
.flow .box {flex:1 1 150px;}
.flow .box .num {font-size:16px;}
@media (max-width: 760px) {.chain .arrow {transform: rotate(90deg); width:100%; text-align:center;}}
</style>
"""


def chain(boxes: list[tuple[str, str, str]], cls: str = "chain") -> None:
    """A row of cards joined by arrows. Wraps and turns the arrows down on narrow screens."""
    parts = []
    for i, (lab, num, txt) in enumerate(boxes):
        if i:
            parts.append('<div class="arrow">&#10132;</div>')
        parts.append(f'<div class="box"><div class="lab">{lab}</div><div class="num">{num}</div>'
                     f'<div class="txt">{txt}</div></div>')
    st.markdown(CSS + f'<div class="chain {cls}">{"".join(parts)}</div>', unsafe_allow_html=True)


def about() -> None:
    with st.container(border=True):
        st.markdown(f"**About.** Mukunda Badarinath, MSc Sustainable Energy Technology (TU Delft). December 2026. "
                    f"Built from public data only. [Two-page brief]({BRIEF_URL}) · [Full report]({REPORT_URL}) · "
                    f"[Repository]({REPO_URL}) · [LinkedIn]({LINKEDIN_URL}). "
                    "Comments welcome.")
