"""Executive Story: the landing page.

One question per section, answered in the title. Plain-English mode is for readers without a background in energy.
Technical mode is for people who work on the market design: same messages, official terms, methods and sources.
All figures come from data_bridge.py and results/. No per-household EUR/yr amounts.
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from app_v2 import data_bridge, theme

GAS_PLANT_GW = data_bridge.TYPICAL_GAS_TURBINE_MW / 1000.0


def _plants(gw: float) -> str:
    """'about seven large gas plants' style comparison."""
    n = round(gw / GAS_PLANT_GW)
    return "less than one large gas plant" if n < 1 else f"about {n} large gas plant{'s' if n > 1 else ''}"


# --------------------------------------------------------------------------- Act 1
def _trigger_figure(hm: dict[str, float], ev: dict[str, object], dc_twh: float, tech: bool) -> go.Figure:
    lo, hi = hm["trigger_low_twh"], hm["trigger_high_twh"]
    fig = go.Figure()
    zones = (
        (5.0, lo, "rgba(27, 138, 90, 0.14)", theme.EMERALD, "No extra backup", "Below trigger"),
        (lo, hi, "rgba(217, 130, 43, 0.24)", theme.AMBER, "It depends", f"Trigger: {lo:.1f}-{hi:.1f} TWh"),
        (hi, 25.5, "rgba(217, 78, 78, 0.15)", theme.CORAL, "Extra backup needed", "Missing capacity above zero"),
    )
    for x0, x1, fill, col, plain, technical in zones:
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=0.30, y1=0.68, fillcolor=fill, line_width=0)
        fig.add_annotation(
            x=(x0 + x1) / 2.0, y=1.08, showarrow=False, font=dict(color=col, size=12),
            text=f"<b>{technical if tech else plain}</b>",
        )

    # PBL projection on its own lower track
    mid, k_lo, k_hi = hm["pbl_kev_2030_twh"], hm["pbl_kev_2030_low_twh"], hm["pbl_kev_2030_high_twh"]
    y = -0.22
    fig.add_trace(go.Scatter(
        x=[k_lo, k_hi], y=[y, y], mode="lines", line=dict(color="#6B46C1", width=4), showlegend=False,
        hovertemplate=f"Range: {k_lo:.1f} to {k_hi:.1f} TWh<extra></extra>",
    ))
    for cap_x in (k_lo, k_hi):
        fig.add_shape(type="line", x0=cap_x, x1=cap_x, y0=y - 0.05, y1=y + 0.05, line=dict(color="#6B46C1", width=2.5))
    fig.add_trace(go.Scatter(
        x=[mid], y=[y], mode="markers", showlegend=False,
        marker=dict(color="#6B46C1", size=12, symbol="star", line=dict(width=1.2, color="#FFFFFF")),
        hovertemplate=f"Middle: {mid:.1f} TWh<extra></extra>",
    ))
    fig.add_annotation(
        x=mid, y=-0.40, showarrow=False, font=dict(size=11, color="#553C9A"),
        text=(
            f"PBL KEV 2026: {mid:.1f} [{k_lo:.1f}-{k_hi:.1f}] TWh"
            if tech
            else f"Government projection: {mid:.1f} (between {k_lo:.1f} and {k_hi:.1f})"
        ),
    )

    refs = (
        (hm["cbs_2025_twh"], "CBS 2025", "2025", theme.SLATE, "square", -8, 22, "right"),
        (hm["model_2030_p50_twh"], "Visible-routes floor", "Our low estimate", theme.NAVY, "circle", 0, 34, "center"),
        (hm["backtest_2030_p50_twh"], "Back-test corrected", "Same, corrected", theme.CYAN, "circle-open", 14, 20, "left"),
        (hm["mvz_high_cbs_equiv_2030_twh"], "MVZ high (CBS base)", "TenneT's high case", theme.CORAL, "triangle-up", 30, -26, "left"),
    )
    for x, technical, plain, col, sym, ax, ay, anchor in refs:
        lab = f"{technical if tech else plain}: {x:.1f}"
        fig.add_trace(go.Scatter(
            x=[x], y=[0.30], mode="markers", showlegend=False,
            marker=dict(color=col, size=10, symbol=sym, line=dict(width=1.8, color=col)),
            hovertemplate=f"{lab} TWh<extra></extra>",
        ))
        fig.add_annotation(
            x=x, y=0.30, ax=ax, ay=ay, arrowhead=0, arrowwidth=1, arrowcolor=theme.BORDER,
            xanchor=anchor, text=lab, font=dict(size=11, color=theme.SLATE),
        )

    sel = {"below": theme.EMERALD, "uncertainty": theme.AMBER, "above": theme.CORAL}[str(ev["zone"])]
    fig.add_shape(type="line", x0=dc_twh, x1=dc_twh, y0=0.22, y1=0.74, line=dict(color=sel, width=2.2, dash="dash"))
    fig.add_trace(go.Scatter(
        x=[dc_twh], y=[0.49], mode="markers", showlegend=False,
        marker=dict(color=sel, size=17, symbol="diamond", line=dict(color="#FFFFFF", width=2)),
        hovertemplate=f"Your choice: {dc_twh:.1f} TWh<extra></extra>",
    ))
    fig.add_annotation(
        x=dc_twh, y=0.86, showarrow=False, text=f"<b>Your choice: {dc_twh:.1f}</b>",
        xanchor="left" if dc_twh < 8.0 else ("right" if dc_twh > 22.0 else "center"),
        font=dict(size=12, color=theme.NAVY), bgcolor="rgba(255, 255, 255, 0.96)",
        bordercolor=sel, borderwidth=1.2, borderpad=4,
    )
    fig.update_yaxes(visible=False, range=[-0.54, 1.24])
    fig.update_xaxes(range=[2.8, 25.8], dtick=2.5, automargin=True)
    theme.plotly_layout(
        fig, title="", height=350, legend=False,
        x_title="Data-centre use in 2030, CBS definition (TWh/yr)" if tech else "Electricity used by data centres in 2030 (TWh a year)",
    )
    fig.update_layout(margin=dict(l=20, r=24, t=16, b=46))
    return fig


def _render_act1(hm: dict[str, float], tech: bool) -> None:
    """Act 1: when does the Dutch need start?"""
    theme.section_header(
        1,
        "Coordinated Missing Capacity Starts at 10.8 to 13.7 TWh of Data-Centre Use" if tech
        else "Data Centres Could Tip the Netherlands Into Needing Extra Backup",
        "TenneT's 2030 high-demand run with capacity added across Europe (MVZ 2026, Table 4-4; we call it the coordinated run) gives 0.4 GW of missing capacity for the Netherlands: the extra firm capacity needed to meet the norm of 4 shortage hours a year (LOLE). We lower data-centre "
        "use until that is zero, 1 MW for 1 MW. CBS definition." if tech
        else "Drag the slider to choose how much electricity data centres use in 2030. The colours show whether the "
        "Netherlands then needs extra backup power, if neighbouring countries build some too.",
    )
    dc_twh = st.slider(
        "Data-centre electricity use in 2030 (TWh a year)",
        min_value=5.7, max_value=25.0, step=0.1, key="story_dc_slider",
        help=(
            "CBS 2025: 5.7. Visible-routes floor (our low estimate): 9.4. PBL KEV 2026: 15.6 [8.1-19.4]. MVZ high: 17.2 on the CBS base, or 20.0 on "
            "MVZ's wider 'Datacenters' category, which we read as including other ICT."
            if tech
            else "In 2025 it was 5.7. Our low estimate for 2030 is 9.4. The government's planning agency (PBL) expects 15.6. "
            "TenneT's high case is 17.2 on this scale."
        ),
    )
    ev = data_bridge.evaluate_demand_point(dc_twh)
    theme.chart_header(
        "Data-Centre Use in 2030 Against the Coordinated Trigger" if tech else "How Much Is Too Much?",
        "Trigger range if 25% to 0% of the growth in MVZ's 'Datacenters' category is other ICT" if tech
        else "Green: no extra backup. Orange: it depends. Red: extra backup needed. Purple: the government projection.",
    )
    st.plotly_chart(_trigger_figure(hm, ev, dc_twh, tech), config=theme.PLOTLY_CONFIG, width="stretch")

    c0, c25, nl = float(ev["coord_need_ict0_gw"]), float(ev["coord_need_ict25_gw"]), float(ev["only_nl_need_gw"])
    zone = str(ev["zone"])
    if tech:
        title = str(ev["zone_label"])
        tail = f"If only the Netherlands adds capacity (Only NL), missing capacity for 2030 is {nl:.2f} GW, against {hm['only_nl_need_mvz_high_2030_gw']:.2f} at MVZ high."
        body = {
            "below": (
                f"At {dc_twh:.1f} TWh/yr, use is below both ends of the 10.8-13.7 TWh trigger, so the calculated coordinated missing capacity is zero. The "
                f"trigger is uncertain by about +/-4 to 6 TWh (90% range), and PBL's central 15.6 is above it. It assumes 12.8 GW is added "
                f"abroad. {tail}"
            ),
            "uncertainty": (
                f"At {dc_twh:.1f} TWh/yr, use sits in the 10.8-13.7 TWh uncertainty zone. The coordinated missing capacity is 0.00 GW if none "
                f"of MVZ's growth is ICT, and {c25:.2f} GW if 25% is. {tail}"
            ),
            "above": (
                f"At {dc_twh:.1f} TWh/yr, use clears the trigger under both ICT shares. The coordinated missing capacity is {c0:.2f} to "
                f"{c25:.2f} GW. {tail}"
            ),
        }[zone]
    else:
        alone = f"If the Netherlands builds alone, it needs about {nl:.1f} GW: {_plants(nl)}."
        title = {
            "below": "Probably no extra backup needed, if neighbours build too",
            "uncertainty": "It depends on a detail we cannot see",
            "above": "Extra backup needed, even if neighbours build too",
        }[zone]
        body = {
            "below": (
                f"At {dc_twh:.1f} TWh, data centres stay below the 10.8-13.7 TWh range where extra backup starts to be needed. This is not certain: "
                f"the range could be off by about 4 to 6 TWh, and the government projection of 15.6 is above it. {alone}"
            ),
            "uncertainty": (
                f"At {dc_twh:.1f} TWh, data centres are inside the 10.8-13.7 TWh range. TenneT's forecast mixes data centres with "
                f"other IT, and the split is not public. That split decides whether extra backup is needed. {alone}"
            ),
            "above": (
                f"At {dc_twh:.1f} TWh, data centres are above the 10.8-13.7 TWh range. The Netherlands then needs up to "
                f"{c25:.1f} GW more, even with neighbours' help. {alone}"
            ),
        }[zone]

    left, right = st.columns([1.3, 1.0], gap="medium")
    with left:
        theme.insight_box(title, body, tone={"below": "positive", "uncertainty": "warning", "above": "alert"}[zone])
    with right:
        gw = float(ev["delta_gw_flat"])
        theme.analogy_box(
            "Scale" if tech else "How big is that?",
            f"{float(ev['nl_share_pct']):.1f}% of today's Dutch use (about 120 TWh). Growth on 2025: "
            f"{float(ev['delta_vs_2025_twh']):.1f} TWh, or {gw:.2f} GW of flat load."
            if tech
            else f"{dc_twh:.1f} TWh is about {float(ev['nl_share_pct']):.0f}% of all electricity the Netherlands uses today. "
            f"The growth since 2025 is like running {_plants(gw)} day and night.",
        )

    if tech:
        theme.notes([
            f"**Trigger** (`results/v3_cbs_trigger.csv`): {hm['trigger_low_twh']:.2f} TWh at 25% ICT, {hm['trigger_high_twh']:.2f} TWh at "
            "0% ICT. It is arithmetic on TenneT's 2030 high-demand run, the only 2030 scenario with a published added-capacity run.",
            "**What moves it:** 9.8 TWh at 33% ICT. 15.4 TWh if the 2023 gap between the CBS and MVZ bases is held constant. "
            "TenneT's choice of simulated years adds about +/-4 to 6 TWh.",
            "**How we get 4 to 6 TWh** (`results/trigger_uncertainty.csv`): TenneT's own bootstrap (MVZ 2026, p. 58) gives +/-0.74 h at the "
            "norm. One GW changes LOLE by 1.07 to 1.84 h, so the error is worth 0.40 to 0.68 GW. Times 8.76 gives TWh. Other weather scenarios would give 11 to 18 TWh.",
            "**What it assumes:** about 12.8 GW is added abroad, and every other sector follows TenneT's high scenario. With lower "
            "demand elsewhere, missing capacity starts at a higher data-centre use.",
            "**1:1 rule:** 1 MW of flat load needs 1 MW of perfectly firm capacity, under NTC and flow-based coupling (Tindemans et al., "
            "2019; see src/volume.py). MVZ footnote 20 defines firm capacity as always available.",
            "**Two years:** the band is for calendar 2030. For delivery year 2029-30 the only-NL missing capacity is 3.64 GW at MVZ high and "
            "2.79 GW at our floor, as in the brief. With interpolated demand and 0.40 GW unchanged, the band would be 10.4 to 13.1 TWh.",
            "**Two definitions:** CBS counts data centres only (5.7 TWh in 2025). MVZ's 'Datacenters' has the same values as Netbeheer Nederland's 'Datacenters & ICT' (8.5 TWh in 2025, "
            "20.0 in 2030). We put MVZ's growth on the CBS base, which gives 17.2 TWh.",
            f"**Our model** (`results/v3_backtest_corrected.csv`): the visible-routes floor (our low estimate) crosses the trigger in 6% of draws at 25% ICT and 0% at 0% "
            f"ICT. Scaled by the 9-pair CBS back-test (median {hm['backtest_2030_p50_twh']:.1f} TWh) it is 80% and 21%.",
        ], label="Method and sensitivities")
    else:
        theme.notes([
            "**The range is our own calculation**, based on numbers TenneT published. It is not a TenneT figure. TenneT simulates 360 possible years. With "
            "other years it could be off by about 4 to 6 TWh.",
            "**It counts on the neighbours.** TenneT's calculation assumes other countries add about 12.8 GW of backup. If they add "
            "less, the Netherlands needs more.",
            "**Our 9.4 TWh is a low estimate.** It only counts growth that shows up in public data. On past years this method came out about 25% "
            "too low, so real use could well be higher.",
            "**It assumes everyone else uses as much power as in TenneT's high case.** If other use is lower, data centres can use more before extra backup is needed.",
        ])


# --------------------------------------------------------------------------- Act 2
def _cost_figure(hm: dict[str, float], tech: bool, show_multiyear: bool) -> go.Figure:
    short = f"({hm['only_nl_1yr_shortfall_gw']:.2f} GW short)"
    unit = "EUR {} M"
    rows = [
        ("Coordinated, pay-as-bid (low)", "Neighbours too: own price (low)", hm["coord_pab_low_meur"], None, "", theme.CYAN),
        ("Coordinated, pay-as-bid (high)", "Neighbours too: own price (high)", hm["coord_pab_high_meur"], None, "", theme.NAVY),
        ("Coordinated, pay-as-cleared", "Neighbours too: one price", hm["coord_pac_meur"], None, "", theme.SLATE),
        ("Only NL 1-year, pay-as-bid", "Netherlands alone: own price", hm["only_nl_1yr_pab_high_meur"], hm["only_nl_1yr_pab_low_meur"], short, theme.AMBER),
        ("Only NL 1-year, pay-as-cleared", "Netherlands alone: one price", hm["only_nl_1yr_pac_meur"], None, short, theme.CORAL),
    ]
    if show_multiyear:
        rows += [
            ("Only NL long contracts, pay-as-bid", "Alone, new plants: own price", hm["only_nl_multiyear_pab_high_meur"], hm["only_nl_multiyear_pab_low_meur"], "", theme.EMERALD),
            ("Only NL long contracts, pay-as-cleared", "Alone, new plants: one price", hm["only_nl_multiyear_pac_meur"], None, "", "#2B6CB0"),
        ]
    labels = []
    for _, _, v, low, note, _ in rows:
        amount = unit.format(f"{low:,.0f}-{v:,.0f}" if low is not None else f"{v:,.0f}")
        labels.append(f"{amount}<br>{note}" if note else amount)
    vals = [r[2] for r in rows]
    fig = go.Figure(go.Bar(
        y=[r[0] if tech else r[1] for r in rows], x=vals, orientation="h", marker_color=[r[5] for r in rows],
        text=labels, textposition=["inside" if v > 1000 else "outside" for v in vals], insidetextanchor="middle",
        cliponaxis=False, hovertemplate="%{y}<br>EUR %{x:,.0f} million a year<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", automargin=True)
    fig.update_xaxes(range=[0, max(vals) * 1.42], automargin=True)
    theme.plotly_layout(fig, title="", height=405 if show_multiyear else 365, legend=False,
                        x_title="Auction cost (EUR M/yr)" if tech else "Cost (EUR million a year)")
    fig.update_layout(margin=dict(l=16, r=32, t=18, b=44))
    return fig


def _waterfall_figure(hm: dict[str, float], tech: bool, height: int) -> go.Figure:
    base = hm["coord_default_cost_meur"]
    shade = hm["coord_default_shaded_meur"] - base
    gap = hm["coord_pac_meur"] - hm["coord_default_shaded_meur"]
    total = hm["coord_pac_meur"]
    fig = go.Figure(go.Waterfall(
        orientation="v", measure=["absolute", "relative", "relative", "total"],
        x=["Pay-as-bid<br>(cost-based)", "Bid<br>shading", "Remaining<br>rule gap", "Pay-as-<br>cleared"] if tech
        else ["Plants ask what<br>they need", "Plants ask<br>for more", "Rest of<br>the gap", "Everyone gets<br>one price"],
        y=[base, shade, gap, total],
        text=[f"EUR {base:.0f} M", f"+{shade:.0f} M", f"+{gap:.0f} M", f"EUR {total:.0f} M"],
        textposition="outside", cliponaxis=False, connector=dict(line=dict(color=theme.BORDER, width=1.5)),
        increasing=dict(marker=dict(color=theme.AMBER)), totals=dict(marker=dict(color=theme.NAVY)),
        hovertemplate="%{x}<br>EUR %{y:,.0f} million a year<extra></extra>",
    ))
    fig.update_yaxes(range=[0, total * 1.28], automargin=True)
    fig.update_xaxes(automargin=True)
    theme.plotly_layout(fig, title="", height=height, legend=False, y_title="EUR M/yr" if tech else "EUR million a year")
    fig.update_layout(margin=dict(l=20, r=20, t=18, b=48))
    return fig


def _render_act2(hm: dict[str, float], tech: bool) -> None:
    """Act 2: what the auction costs under each rule."""
    theme.section_header(
        2,
        "Coordinated Case: Pay-as-Cleared Costs EUR 64-290 M a Year More Than Pay-as-Bid" if tech
        else "The Auction Rules Can Change the Bill by Hundreds of Millions",
        "Published direction (July 2026, design phase): pay-as-bid, an intermediate price cap (IPC) with a proven-cost exemption, and 100% bought at Y-1 for the "
        "first three delivery years. Pay-as-cleared is shown for comparison." if tech
        else "This is the bill for all plants together, not only the extra ones. The current plan pays each plant the price it asks for. The other option "
        "pays every plant the same price.",
    )
    show_multiyear = st.toggle(
        "Add Only NL with long contracts (new plants allowed)" if tech else "Also show: what if new plants can be built?",
        key="story_multiyear_toggle",
    )
    left, right = st.columns([1.15, 1.0], gap="medium")
    with left:
        theme.chart_header(
            "Auction Cost by Case, 2029-30" if tech else "What the Auction Could Cost",
            "Two bid rules (default and Belgian-calibrated), IPC of 30 kEUR/MW/yr, 30% of closing gas mothballed, volume for MVZ high" if tech
            else "For 2029-30. If the Netherlands builds alone, some backup is still missing",
        )
        st.plotly_chart(_cost_figure(hm, tech, show_multiyear), config=theme.PLOTLY_CONFIG, width="stretch")
    with right:
        theme.chart_header(
            "Coordinated Case: From Pay-as-Bid to Pay-as-Cleared" if tech else "The Saving Shrinks If Plants Ask for More",
            f"Default bid rule, rounded. Belgian-calibrated: {hm['coord_belgian_cost_meur']:.0f}, "
            f"+{hm['shading_swing_low_meur']:.0f}, +{hm['pricing_swing_shaded_low_meur']:.0f}, {hm['coord_pac_meur']:.0f}" if tech
            else "If neighbours build too. Rounded",
        )
        st.plotly_chart(_waterfall_figure(hm, tech, 405 if show_multiyear else 365), config=theme.PLOTLY_CONFIG, width="stretch")

    s_lo, s_hi = hm["pricing_swing_shaded_low_meur"], hm["pricing_swing_shaded_high_meur"]
    if tech:
        theme.insight_box(
            "What this means",
            f"Coordinated: pay-as-cleared costs EUR {hm['pricing_swing_cost_low_meur']:.0f}-{hm['pricing_swing_max_meur']:.0f} M/yr more "
            f"than cost-based bids, but only EUR {s_lo:.0f}-{s_hi:.0f} M/yr more than fully shaded bids. Only NL with 1-year contracts is "
            f"{hm['only_nl_1yr_shortfall_gw']:.2f} GW short. Pay-as-cleared then hits the {hm['global_cap_keur_mw_yr']:.1f} kEUR/MW cap and "
            f"costs EUR {hm['only_nl_1yr_pac_meur']:,.0f} M/yr. For scale: sizing to our demand floor saves EUR "
            f"{hm['sizing_saving_pab_low_meur']:.0f}-{hm['sizing_saving_pab_high_meur']:.0f} M/yr under pay-as-bid.",
        )
        theme.notes([
            "**IPC of 30 kEUR/MW/yr** is our working value. No Dutch level is published.",
            "**Pay-as-bid moves too.** Across 31 cases for gas-plant income and fixed costs it runs from EUR 9 M (cost-based) to 581 M (shaded).",
            "**Volume:** buying for MVZ high is our assumption. The Minister decides, on ACM's proposal (TenneT, 18 November slides, slide 12).",
            "**Only NL:** MVZ 2026 (p. 62) calls this missing capacity 'very likely an overestimate'. We assume no new plant on a 1-year contract at Y-1. "
            f"The auction shortfall is valued at EUR {hm['only_nl_1yr_shortfall_value_meur']:.0f} M/yr (4 h x VoLL). That is a low estimate, "
            "because shortage hours rise above 4 when the auction falls short.",
            f"**Closing gas sets the coordinated price.** These plants would otherwise close. Other assumptions about their market income turn EUR 514 M into {hm['coord_pac_sweep_low_meur']:.0f}-"
            f"{hm['coord_pac_sweep_high_meur']:.0f} M. With TenneT's own range of gas-plant fixed costs (39.7 / 53.4 / 67.1 kEUR/MW) it "
            f"reaches EUR {hm['coord_pac_eva_high_meur']:,.0f} M across 31 cases (`results/eva_gas_income_sensitivity.csv`).",
            "**The shaded gap** exists only because an IPC of 30 is below the 34.8 kEUR/MW closing-gas bid. At 34.8 or higher it is zero.",
            "**Fewer closing plants:** if only 1.3 GW can be kept (our case, from MVZ Table B3-2, p. 80), the Only-NL shortfall is 2.6-2.9 GW.",
            "**Long contracts** are priced at a gas turbine's net CONE (60.2 kEUR/MW/yr). ACM's proposal in the 8 October sounding board caps contracts at 8 years for "
            "existing plants and 15 for new non-fossil ones. Its preparatory paper suggests 8 for new fossil plants, so a new gas turbine could need more.",
            "**ACER cost data** (net CONE 77.4): Only-NL pay-as-cleared becomes EUR 1,396 M (long contracts) or 1,904 M (1-year). Coordinated "
            "costs do not change (`results/dutch_cone_sensitivity.csv`).",
        ], label="Assumptions and sensitivities")
    else:
        theme.insight_box(
            "What this means",
            f"If neighbours build too, paying each plant its own price costs EUR {hm['coord_pab_low_meur']:.0f}-{hm['coord_pab_high_meur']:.0f} "
            f"million a year. One price for all costs EUR {hm['coord_pac_meur']:.0f} million. The saving is large only if plants ask for "
            f"what they really need, and nobody knows yet what they will ask. If the Netherlands builds alone, {hm['only_nl_1yr_shortfall_gw']:.2f} GW is still missing, and one price "
            f"would cost EUR {hm['only_nl_1yr_pac_meur']:,.0f} million.",
        )
        theme.notes([
            "**What plants will ask is our assumption.** Belgium already pays each plant its own price. Existing plants there got about EUR 14,000 to "
            "26,000 per MW, against 15,000 to 30,000 here. So our high end may be too high.",
            f"**The bill depends on a few old gas plants** that would otherwise close. With other assumptions about gas plants, the one-price bill "
            f"becomes anything from EUR {hm['coord_pac_sweep_low_meur']:.0f} to {hm['coord_pac_eva_high_meur']:,.0f} million.",
            "**'Netherlands alone' is a worst case.** TenneT itself says this estimate is very likely too high.",
            "**We assume TenneT buys enough for its highest forecast of demand.** The energy minister decides that, not us.",
        ])


# --------------------------------------------------------------------------- Act 3
def _render_act3(hm: dict[str, float], tech: bool) -> None:
    """Act 3: who uses electricity and who pays."""
    alloc = data_bridge.allocation_data(cost_meur=hm["coord_pab_high_meur"], dc_twh=hm["model_2030_p50_twh"])
    sec, summ = alloc["sectors"], alloc["summary"]
    use, r3, rule = (summ[k] * 100.0 for k in ("hh_energy_share", "hh_r3_share", "hh_planned_share"))
    theme.section_header(
        3,
        f"Households Use {use:.0f}% of Electricity and Carry 23-27% of the Cost" if tech
        else "Homes Would Pay More Than Their Share of Electricity Use",
        "Design direction of TenneT, the ministry and ACM, in line with CISAF (the EU state-aid framework): at least 90% of the cost on the scarcest 1-5% of hours. We spread the "
        "other 10% per kWh." if tech
        else "The plan is to charge the cost in the hours when power is scarcest. Those are mostly winter evenings and some mornings, when homes use a lot.",
    )
    rules = (
        ("R0 per kWh", "Electricity use<br>(R0)", "Share of<br>electricity use"),
        ("R3", "Small users on<br>ACM windows (R3)", "Cost, if homes pay<br>by fixed time slots"),
        ("Planned (90% R2 + 10% R0)", "Scarcity rule<br>(90/10)", "Cost, if charged in<br>the scarcest hours"),
    )
    groups = (
        ("households", "Households"), ("other small users", "Other small users" if tech else "Small businesses and others"),
        ("industry", "Industry"), ("data centres", "Data centres"),
    )
    fig = go.Figure()
    for key, name in groups:
        d = sec[sec["sector"] == key].set_index("rule")
        pct = [float(d.loc[r, "share"]) * 100.0 for r, _, _ in rules]
        meur = [float(d.loc[r, "cost_meur"]) for r, _, _ in rules]
        text = [
            (f"{p:.1f}%" if key == "households" and abs(p - r3) < 1e-6 else f"{p:.0f}%") + (f"<br>(EUR {m:.0f} M)" if tech and p >= 18 else "")
            if p >= 6 else "" for p, m in zip(pct, meur)
        ]
        fig.add_trace(go.Bar(
            name=name, x=[r[1] if tech else r[2] for r in rules], y=pct, marker_color=theme.SECTOR_COLORS[key],
            text=text, textposition="inside", insidetextanchor="middle", textfont=dict(color="#FFFFFF", size=11), customdata=meur,
            hovertemplate=f"<b>{name}</b><br>%{{y:.1f}}%" + ("<br>EUR %{customdata:,.0f} M/yr" if tech else "") + "<extra></extra>",
        ))
    fig.update_layout(barmode="stack", bargap=0.35, uniformtext=dict(minsize=10, mode="hide"))
    fig.update_yaxes(range=[0, 102], ticksuffix="%", automargin=True)
    fig.update_xaxes(tickangle=0, automargin=True)
    theme.plotly_layout(fig, title="", height=410, legend=True, y_title="Share of the total")
    fig.update_layout(margin=dict(l=20, r=20, t=18, b=105), legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="left", x=0.0))

    left, right = st.columns([1.45, 1.0], gap="medium")
    with left:
        theme.chart_header(
            "Share of Use and Share of Cost" if tech else "Who Uses Electricity, and Who Pays",
            "Amounts for EUR 450 M/yr (coordinated, pay-as-bid, high end). Shares do not depend on the total" if tech
            else "Each bar adds up to 100%",
        )
        st.plotly_chart(fig, config=theme.PLOTLY_CONFIG, width="stretch")
    with right:
        theme.kpi_card(
            "Household share" if tech else "Homes",
            f"{use:.0f}% of use, 23-27% of cost",
            f"At 27%, pay-as-bid gives EUR {hm['coord_pab_low_meur'] * rule / 100:.0f}-{hm['coord_pab_high_meur'] * rule / 100:.0f} M/yr and "
            f"pay-as-cleared EUR {hm['coord_pac_meur'] * rule / 100:.0f} M/yr." if tech
            else "It depends on how many hours count as scarce, and on whether homes pay by fixed times of day. That is how the new network tariff, "
            "the fee for using the grid, will work.",
            accent="navy",
        )
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        theme.analogy_box(
            "Why the shares differ" if tech else "Why homes pay more",
            "Flat users such as data centres take a smaller share in scarce hours than over the year. Household demand peaks between 17:00 "
            "and 22:00 in winter, which is when shortage risk is often highest." if tech
            else "A factory or data centre uses about the same power all day. Homes use far more between 17:00 and 22:00 in winter. That "
            "is often when power is scarcest, so that is when it costs most.",
        )
    if tech:
        theme.notes([
            "**The rule is our reading.** The published text says at least 90%, and is still in the design phase. We put 90% on the "
            "loss-of-load weight of NL, BE, DE, GB and DK (R2) and 10% per kWh.",
            "**Hour count:** the published rule is the scarcest 1-5% of hours. Our R2 weight falls almost entirely in about 50 hours a year, or 0.6%. "
            "90% on the tightest 100 hours (1.1%) gives 25.1%, on 500 hours (5.7%) 23.2%.",
            "**R3** (without the 10% per kWh) charges small users through ACM's 8 October draft network tariff weights (0 / 0.31 / 0.48 / 0.65 / 1.00). The cabinet wants "
            "small users to pay through that tariff. The grid operators' proposal is still to come.",
            "**Source:** `results/allocation_group_shares.csv`. All shares per rule are on the Fairness page.",
        ], label="Method and checks")
    else:
        theme.notes([
            "**The rule is not final.** The government wants homes to pay through the new time-based network tariff. How exactly is still open.",
            "**The more hours count as scarce, the less homes pay.** With about 50 hours a year they pay 27%. With 100 it is 25%, with 500 it is 23%.",
        ])


# --------------------------------------------------------------------------- Act 4
def _render_act4(hm: dict[str, float], tech: bool) -> None:
    """Act 4: switching off instead of building."""
    flex, spread = data_bridge.flex_contract_data(), data_bridge.shortage_spread_data()
    anc = flex["anchors"]
    grid_h, scar_h, grid_be = anc["tdtr85_hours_yr"], anc["scarcity_hours_yr"], anc["tdtr85_breakeven_eur_mwh"]
    s_lo, s_hi = anc["scarcity_breakeven_low_eur_mwh"], anc["scarcity_breakeven_high_eur_mwh"]
    theme.section_header(
        4,
        "A Shortage-Only Contract Breaks Even Near EUR 14,000/MWh, but Does Not Exist Yet" if tech
        else "Data Centres Could Switch Off Instead, but the Contract Does Not Exist Yet",
        "TDTR85, the existing time-duration-linked transport right, is a congestion product: it can limit transport in up to 15% of hours. At the Dutch norm (LOLE of 4 hours a "
        "year) a shortage-only contract would be called about 4 hours a year on average." if tech
        else "A data centre could agree to switch off when the country runs short, about 4 hours a year on average. The closest contract today "
        "is for power lines that are too full, not for too little power. It can cut power for up to 1,310 hours a year.",
    )
    cards = (
        ("Shortage-only contract" if tech else "A contract for shortages only", f"about {scar_h:.0f} hours a year",
         f"Average, not a cap. Break-even EUR {s_lo:,.0f}-{s_hi:,.0f}/MWh. Does not exist yet." if tech
         else "On average. Switching off pays if the lost work is worth less than about EUR 14,000/MWh. This contract does not exist yet.", "emerald"),
        ("TDTR85, if used for adequacy" if tech else "Today's grid contract", f"up to {grid_h:,.0f} hours a year",
         f"Yearly maximum. Break-even about EUR {grid_be:.0f}/MWh if all hours are called. Exists, for congestion." if tech
         else f"That is 55 days. Switching off pays only if the lost work is worth less than about EUR {grid_be:.0f}/MWh.", "coral"),
    )
    for col, (label, value, text, accent) in zip(st.columns(2, gap="medium"), cards):
        with col:
            theme.kpi_card(label, value, text, accent=accent)
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    theme.insight_box(
        "What this means",
        f"Below break-even, switching off is cheaper than own firm capacity. That line is about EUR 14,000/MWh at 4.1 to 4.4 hours a year. "
        f"If TDTR85 were used for adequacy and all its hours were called, it would be about EUR {grid_be:.0f}/MWh. TDTR85 follows grid "
        f"capacity, not shortages, so it is not an adequacy product." if tech
        else f"With about 4 hours off a year, switching off beats paying for backup if the lost work is worth less than about EUR 14,000/MWh. With "
        f"1,310 hours off, the limit drops to about EUR {grid_be:.0f}/MWh, because the same backup cost is spread over far more hours. So pausing "
        f"flexible work could pay off, but only with a new kind of contract.",
        tone="positive",
    )
    if tech:
        theme.notes([
            f"**Break-even:** net CONE (EUR {flex['net_cone_eur_mw_yr']:,.0f}/MW/yr) divided by the hours called.",
            f"**4 hours is an average, not a cap.** TenneT's 2030 low-demand run, before capacity is added: mean {spread['mean_h']:.1f} h, "
            f"{spread['share_zero']:.0%} of years at zero, 1 in {spread['one_in_gt_30h']} above 30 h. High-demand run: mean "
            f"{spread['high_mean_h']:.1f} h, 1 in {spread['high_one_in_gt_30h']} above 30 h.",
            "**Value of lost computing:** published values run from USD 183 to EUR 84,942/MWh. See the Fairness page for the list and for the "
            "savings by option.",
        ], label="Method and checks")
    else:
        theme.notes([
            f"**4 hours is an average. Some years are much worse.** In TenneT's low-demand runs for 2030, {spread['share_zero']:.0%} of years have "
            f"no shortage at all, but 1 year in {spread['one_in_gt_30h']} has more than 30 hours. Those runs are before any backup is added.",
            "**Nobody has published what lost computing costs Dutch data centres.** Other studies range from about USD 183 to EUR 85,000 per MWh.",
            "**The EUR 46 assumes all 1,310 hours are used.** With fewer hours it would be higher.",
        ])


# --------------------------------------------------------------------------- Act 5
def _render_act5(hm: dict[str, float], tech: bool) -> None:
    """Act 5: open questions with links to the other pages."""
    theme.section_header(
        5,
        "Four Open Questions for Market Design" if tech else "Four Questions Still Open",
        "Answers to these would move the numbers most.",
    )
    pages = st.session_state.get("_v2_pages", {})
    cards = (
        ("Demand", "cyan", "How much of the forecast growth is data centres?",
         "The split of MVZ's 'Datacenters' category between data centres and other ICT is not public. Knowing it would narrow the 10.8-13.7 TWh trigger directly." if tech
         else "TenneT's forecast mixes data centres with other IT. The split would show much better whether extra backup is needed.",
         "See the demand page", "demand_grid", "jump_demand_grid"),
        ("Contracts", "coral", "Can new plants win a contract in time?",
         "With 1-year contracts at Y-1 we assume none, which leaves Only NL 1.64 GW short. Long contracts remove the gap. So would 2.5 GW of "
         "cross-border entry, but only on top of the imports already in TenneT's run." if tech
         else "We assume nobody builds a new plant for a contract of one year: that is too little certainty. If the Netherlands builds alone, 1.64 GW is "
         "then missing. Longer contracts would solve that in our model.",
         "Try it in the auction lab", "auction_lab", "jump_auction_1"),
        ("Bidding", "amber", "How far above their real costs would plants bid?" if not tech else "How far would bidders shade under pay-as-bid?",
         f"The saving against pay-as-cleared is up to EUR {hm['pricing_swing_max_meur']:.0f} M/yr with cost-based bids and EUR "
         f"{hm['pricing_swing_shaded_low_meur']:.0f}-{hm['pricing_swing_shaded_high_meur']:.0f} M/yr with full shading." if tech
         else f"If plants ask only what it costs them to stay ready, paying each its own price is up to EUR {hm['pricing_swing_max_meur']:.0f} million a year cheaper than one price for all. If they ask for more, only "
         f"about EUR {hm['pricing_swing_shaded_low_meur']:.0f}-{hm['pricing_swing_shaded_high_meur']:.0f} million of that saving is left.",
         "Test it in the auction lab", "auction_lab", "jump_auction_2"),
        ("Fairness", "emerald", "How should homes and data centres pay?",
         "Open points: how small users pay through the time-based tariff, and whether a shortage-only contract should exist." if tech
         else "Two choices are open: how homes pay, and whether data centres can be paid to switch off in a shortage.",
         "See who pays", "fairness_flex", "jump_fairness_flex"),
    )
    for row in (cards[:2], cards[2:]):
        for col, (tag, tone, question, text, button, target, key) in zip(st.columns(2, gap="medium"), row):
            with col, st.container(border=True, height="stretch"):
                st.markdown(theme.badge_pill(tag, tone), unsafe_allow_html=True)
                st.markdown(f"#### {question}")
                st.markdown(text)
                if st.button(button, key=key, width="stretch") and target in pages:
                    st.switch_page(pages[target])
        st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)


def render() -> None:
    """Render the landing page."""
    hm = data_bridge.headline_metrics()
    tech = theme.is_technical()
    theme.hero_banner(
        kicker="The first Dutch capacity auction, 2029-30",
        title="Will Data Centres Make the Netherlands Need More Backup Power?",
        subtitle=(
            "A public-data study of delivery year 2029-30: the data-centre trigger, auction cost by pricing rule, cost allocation and "
            "interruptible contracts."
            if tech
            else "In 2028 the Netherlands plans its first auction to keep enough power ready for shortages, starting in 2029-30. We used "
            "public data to ask three things: is extra backup needed, what does it cost, and who pays?"
        ),
        badges=["DY 2029-30, Y-1", "TenneT MVZ 2026", "Public data only"] if tech else ["First auction: 2028", "Covers 2029-30", "Public data only"],
    )
    if not tech:
        theme.analogy_box(
            "First, the basics",
            "TenneT runs the Dutch power grid. From 2029-30 it will pay plants to stay ready for shortages. Most of the money goes to plants that "
            "already exist, about 14.4 of the 14.8 GW in our main case. So the auction costs money even if nothing extra is needed. One GW is about "
            "two and a half large gas plants. A TWh is electricity used over a year: all Dutch homes together use about 23.",
        )
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        theme.kpi_card(
            "Coordinated trigger, 2030" if tech else "When extra backup is needed",
            f"{hm['trigger_low_twh']:.1f}-{hm['trigger_high_twh']:.1f} TWh",
            f"Data-centre use at which Dutch missing capacity rises above zero if all of Europe adds capacity (the coordinated run). CBS 2025: {hm['cbs_2025_twh']:.1f}. PBL 2030: 15.6 [8.1-19.4]."
            if tech
            else f"Extra backup is needed once data centres use this much in a year. In 2025 they used {hm['cbs_2025_twh']:.1f}. The government's planning agency "
            "expects 15.6 in 2030. This assumes neighbouring countries add backup too.",
            accent="cyan",
        )
    with k2:
        theme.kpi_card(
            "Coordinated cost, pay-as-bid" if tech else "What it could cost",
            f"EUR {hm['coord_pab_low_meur']:.0f}-{hm['coord_pab_high_meur']:.0f} " + ("M/yr" if tech else "million a year"),
            f"Two bid rules, at our assumed IPC (intermediate price cap) of 30 kEUR/MW/yr. Gas income and fixed costs widen it to EUR 9-581 M. Pay-as-cleared: "
            f"{hm['coord_pac_meur']:.0f}. Cabinet: 300-600, scaled from Belgian costs." if tech
            else "For all plants, old and new, under the current plan. Nobody knows yet what plants will ask, so this is a range. The cabinet "
            "estimates EUR 300-600 million.",
            accent="amber",
        )
    with k3:
        theme.kpi_card(
            "Household share of cost" if tech else "What homes would pay",
            "23-27% of the cost",
            f"Against {hm['hh_energy_share'] * 100:.0f}% of use. 27% on our loss-of-load weight, 23-25% on the tightest 100-500 hours, 23.5% on ACM's "
            "draft windows." if tech
            else f"Homes use {hm['hh_energy_share'] * 100:.0f}% of electricity. They pay more because they use a lot on winter evenings, when "
            "power is scarce.",
            accent="coral",
        )
    choices = {"story_dc_slider": round(hm["model_2030_p50_twh"], 1), "story_multiyear_toggle": False}
    theme.restore_choices("story", choices)
    _render_act1(hm, tech)
    _render_act2(hm, tech)
    theme.remember_choices("story", choices)
    _render_act3(hm, tech)
    _render_act4(hm, tech)
    _render_act5(hm, tech)
