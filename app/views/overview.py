"""Page 0. Executive overview: systemic costs, trigger & late-2026 design levers."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm


def _mini(fig: go.Figure, height: int = 130) -> None:
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=16, r=24, t=8, b=8),
        showlegend=False,
        font=dict(size=13, color=ui.INK),
        hoverlabel=dict(font_size=13),
    )
    st.plotly_chart(fig, config={"displayModeBar": False}, width="stretch")


def cbs_gauge(extra: int = 0) -> None:
    """The CBS trigger as a gauge: measured use, our model, the back-test-corrected model, and the trigger band."""
    trig = ui.csv("v3_cbs_trigger.csv")
    t = trig[(trig.year.astype(str) == "2030") & (trig.basis == "growth")].set_index("ict_share").cbs_trigger_twh
    lo, hi = float(t.loc[0.25]), float(t.loc[0.0])
    bt = ui.csv("v3_backtest_corrected.csv").set_index("correction")
    shift_twh = float(extra) * calc.H / 1e6
    m0 = float(bt.loc["model as published", "dc_2030_p50"]) + shift_twh
    m1 = float(bt.loc["mean", "dc_2030_p50"]) + shift_twh
    b10 = float(bt.loc["mean", "dc_2030_p10"]) + shift_twh
    b90 = float(bt.loc["mean", "dc_2030_p90"]) + shift_twh
    cbs25, mvz_cbs = 5.664, 17.164
    with st.container(border=True):
        st.markdown(ui.badge_md("threshold") + " **The first thing to watch: CBS data-centre use against the trigger**")
        fig = go.Figure()
        fig.add_shape(type="rect", x0=lo, x1=hi, y0=0, y1=1, fillcolor="rgba(213,94,0,0.18)", line_width=0)
        fig.add_annotation(
            x=(lo + hi) / 2, y=1.0, yanchor="bottom", showarrow=False,
            text=f"<b>Trigger {lo:.1f} to {hi:.1f} TWh</b>", font=dict(color=ui.VERMILLION, size=13),
        )
        fig.add_shape(type="line", x0=b10, x1=b90, y0=0.35, y1=0.35, line=dict(color=ui.SKY, width=8))
        pts = [
            (cbs25, 0.72, "CBS 2025: 5.7", ui.INK, "square", "top center"),
            (m0, 0.35, f"Model 2030: {m0:.1f}", ui.BLUE, "circle", "top center"),
            (m1, 0.35, f"Back-test-corrected: {m1:.1f}", ui.SKY, "diamond", "bottom center"),
            (mvz_cbs, 0.72, "MVZ high 2030 (CBS): 17.2", ui.MVZ_HIGH, "triangle-up", "top center"),
        ]
        for x, y, lab, col, sym, pos in pts:
            fig.add_trace(go.Scatter(
                x=[x], y=[y], mode="markers+text",
                marker=dict(color=col, size=13, symbol=sym),
                text=[lab], textposition=pos, textfont=dict(size=12, color=ui.INK),
                cliponaxis=False,
                hovertemplate=lab + " TWh<extra></extra>",
            ))
        fig.update_yaxes(visible=False, range=[-0.15, 1.25])
        fig.update_xaxes(
            title_text="Data-centre electricity use — CBS definition (TWh a year)",
            range=[2.5, max(21.0, m1 + 3.0)], title_font_size=12,
        )
        _mini(fig, 200)
        bt0 = ui.csv("v3_backtest_corrected.csv").set_index("correction")
        n0 = float(bt0.loc["model as published", "share_need_2030_ict25"])
        n25 = float(bt0.loc["mean", "share_need_2030_ict25"])
        n00 = float(bt0.loc["mean", "share_need_2030_ict0"])
        x25, x0 = calc.x_range("2030")
        extra_note = f" (markers shifted +{shift_twh:.1f} TWh for {extra:,} MW extra DC load)" if extra > 0 else ""
        st.caption(
            f"In TenneT's coordinated run the Dutch need of 0.4 GW returns only when CBS-measured use passes "
            f"about {lo:.1f} TWh in 2030 if a quarter of MVZ's 'Datacenters & ICT' growth is ICT, or "
            f"{hi:.1f} TWh if none is. The trigger rests only on TenneT's runs and the identity. "
            f"On our model as published the need stays at zero if none of the category is ICT, and returns "
            f"in {n0:.0%} of draws if a quarter is. Corrected for the back-test error (light bar, P10 to P90 "
            f"{b10:.1f} to {b90:.1f} TWh), it returns in {n25:.0%} of draws if a quarter is ICT and in "
            f"{n00:.0%} if none is. Room left on our model before the need returns (Conditional): "
            f"{ui.rng(x25, x0, 'MW')}{extra_note}."
        )


def _active_reg_row(case: str, ipc: float, bids: str, bid_rule: str, lever: str) -> pd.Series | None:
    if lever == "baseline":
        return None
    reg = ui.dd_regulatory(case=case, ipc=float(ipc), bid_rule=bid_rule)
    sub = reg[(reg.bids == bids) & (reg.lever == lever)]
    return sub.iloc[0] if len(sub) else None


def _active_ro_row(case: str, bids: str, bid_rule: str, strike: float, ro_mode: str, h_infra: float) -> pd.Series:
    pb = ui.dd_payback(case=case, sized="MVZ high", strike=float(strike), ro_mode=ro_mode, h_infra=float(h_infra))
    sub = pb[(pb.bids == bids) & (pb.bid_rule == bid_rule)]
    return sub.iloc[0]


def _levers_tornado_preview(s: dict) -> go.Figure:
    """Compact horizontal bar/tornado comparison of late-2026 design levers (EUR M/yr social cost delta)."""
    df = calc.late2026_levers_df(
        case=s["case"],
        ipc=float(s["dd_ipc"]),
        bids=str(s["dd_bids"]),
        bid_rule=str(s["dd_bid_rule"]),
        mec_gw=float(s["mec"]),
        ro_strike=float(s["ro_strike"]),
        ro_h_infra=float(s["ro_h_infra"]),
    ).copy()

    active_ids: set[str] = set()
    if s["reg_lever"] != "baseline":
        active_ids.add(str(s["reg_lever"]))
    if s["ro_mode"] == "endogenous_ipc_exempt":
        active_ids.add("ro_endogenous_exempt")
    elif s["ro_mode"] == "endogenous_ipc_capped":
        active_ids.add("ro_ipc_wedge")
    active_ids.add("nov18_explicit_y1_xb" if s["case"] == "coordinated" else "only_nl_xb_relief")

    df["abs_val"] = df["social_delta_meur"].abs()
    # Always keep active levers + largest impact levers for a compact executive visual
    df_top = df.sort_values("abs_val", ascending=False).head(9).copy()
    missing_active = df[df["lever_id"].isin(active_ids) & ~df["lever_id"].isin(df_top["lever_id"])]
    if len(missing_active):
        df_top = pd.concat([df_top, missing_active], ignore_index=True)
    df_top = df_top.sort_values("social_delta_meur", ascending=True).reset_index(drop=True)

    colors = []
    line_colors = []
    line_widths = []
    labels = []
    for _, r in df_top.iterrows():
        is_act = r["lever_id"] in active_ids
        val = float(r["social_delta_meur"])
        if is_act:
            colors.append(ui.BLUE if val <= 0 else ui.ORANGE)
            line_colors.append(ui.INK)
            line_widths.append(2.0)
            labels.append(f"★ {r['label']}")
        else:
            colors.append(ui.GREEN if val <= 0 else ui.VERMILLION)
            line_colors.append("white")
            line_widths.append(0.5)
            labels.append(str(r["label"]))

    fig = go.Figure(go.Bar(
        y=labels,
        x=df_top["social_delta_meur"],
        orientation="h",
        marker=dict(color=colors, line=dict(color=line_colors, width=line_widths), opacity=0.88),
        text=[f"{v:+,.0f} M" for v in df_top["social_delta_meur"]],
        textposition="outside",
        cliponaxis=False,
        customdata=np.c_[
            df_top["auction_delta_meur"],
            df_top["unserved_gw"],
            df_top["wedge_meur"],
            df_top["note"],
        ],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Social cost delta: %{x:+,.0f} EUR M/yr<br>"
            "Auction delta: %{customdata[0]:+,.0f} EUR M/yr<br>"
            "Unserved: %{customdata[1]:.2f} GW | IPC wedge: %{customdata[2]:,.0f} EUR M/yr<br>"
            "%{customdata[3]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0.0, line=dict(color=ui.INK, width=1.2))
    lo_x = min(0.0, float(df_top["social_delta_meur"].min()))
    hi_x = max(0.0, float(df_top["social_delta_meur"].max()))
    span = max(hi_x - lo_x, 120.0)
    fig.update_yaxes(autorange="reversed", tickfont_size=11)
    fig.update_xaxes(
        title_text="Social cost delta vs baseline (EUR M/yr)",
        range=[lo_x - 0.30 * span, hi_x + 0.32 * span],
        title_font_size=12,
    )
    return ui.style(fig, height=340)


def render() -> None:
    ui.headline("NL capacity mechanism: systemic costs, trigger & 2029-30 design levers", ui.SCOPE)

    # Inline synced quick controls (prefix="w_" avoids duplicate keys with sidebar "sb_")
    c = st.columns([2.2, 2.0, 2.8, 1.8])
    with c[0]:
        case = ui.control(
            "seg", "case", "Case", ["coordinated", "only NL"],
            fmt=lambda v: "Coordinated" if v == "coordinated" else "Only NL",
        )
    with c[1]:
        dd_ipc = float(ui.control(
            "seg", "dd_ipc", "2029-30 IPC (kEUR/MW)", [30.0, 25.0],
            fmt=lambda v: f"{v:.0f}",
        ))
    with c[2]:
        extra = int(ui.control(
            "slider", "extra", "Extra DC load, 2030 (MW)",
            min_value=0, max_value=1000, step=50,
        ))
    with c[3]:
        ict = float(ui.control(
            "seg", "ict", "ICT share", [0.0, 0.25],
            fmt=lambda v: f"{v:.0%}",
        ))

    s = calc.state()
    p = ui.policy(case, s["design"], s["cap"], ict, s["policy"], extra)

    # Active design callout reflecting sidebar / late-2026 controls
    ro_row = _active_ro_row(case, s["dd_bids"], s["dd_bid_rule"], s["ro_strike"], s["ro_mode"], s["ro_h_infra"])
    reg_row = _active_reg_row(case, dd_ipc, s["dd_bids"], s["dd_bid_rule"], s["reg_lever"])
    reg_txt = (
        f"Reg. lever: {ui.REG_LEVER_LABELS[s['reg_lever']]} ({float(reg_row.delta_cost_vs_base):+,.0f} EUR M/yr)"
        if reg_row is not None
        else "Reg. lever: Baseline (30% mothball, 1-yr Y-1)"
    )
    ro_txt = (
        f"RO: {ui.RO_MODE_LABELS[s['ro_mode']]} @ K={s['ro_strike']:.0f} EUR/MWh "
        f"(net consumer {ui.meur(float(ro_row.net_high))}/yr"
        + (f", IPC wedge {ui.meur(float(ro_row.ipc_wedge_meur))}/yr" if float(ro_row.ipc_wedge_meur) > 0 else "")
        + ")"
    )
    ui.showing(
        ui.CASE_SHORT[case],
        f"IPC {dd_ipc:.0f} kEUR/MW",
        ui.BIDS_LABELS[s["dd_bids"]],
        f"MEC {s['mec']:g} GW",
        ro_txt,
        reg_txt,
        ui.RULE_SHORT[s["rule"]],
        ui.extra_text(extra),
        f"ICT {ict:.0%}",
    )

    # Precompute 2029-30 and reference values cleanly
    ddc_active = ui.dd_costs(case, ipc=dd_ipc)
    clc_active = ui.dd_costs(case, ipc=dd_ipc, cleared=True)
    ddc = ui.dd_costs("coordinated", ipc=30.0)
    ddn = ui.dd_costs("only NL", ipc=30.0)
    clc = ui.dd_costs("coordinated", ipc=30.0, cleared=True)
    cln = ui.dd_costs("only NL", ipc=30.0, cleared=True)
    d25 = ui.dd_costs("coordinated", ipc=25.0)
    ddn_my = ui.dd_costs("only NL", ipc=30.0, y1_regime="multiyear_backstop")

    stk = clc.set_index("bid_rule").cost_mvz_high.reindex(ddc.bid_rule).to_numpy() - ddc.cost_mvz_high.to_numpy()
    shd = ddc[ddc.bids == "shaded"]
    stk_s = clc.set_index("bid_rule").cost_mvz_high.reindex(shd.bid_rule).to_numpy() - shd.cost_mvz_high.to_numpy()

    # KPI 1: 2029-30 Auction Cost (EUR M/yr)
    reg_delta = float(reg_row.delta_cost_vs_base) if reg_row is not None else 0.0
    if reg_row is not None:
        reg_all = ui.dd_regulatory(case=case, ipc=float(dd_ipc))
        reg_sub = reg_all[(reg_all.lever == s["reg_lever"]) & (
            reg_all.bids == "clear" if s["dd_bids"] == "clear" else reg_all.bids != "clear"
        )]
        k1_lo = float(reg_sub.cost_mvz_high.min())
        k1_hi = float(reg_sub.cost_mvz_high.max())
    elif s["dd_bids"] == "clear":
        k1_lo = float(clc_active.cost_mvz_high.min())
        k1_hi = float(clc_active.cost_mvz_high.max())
    else:
        k1_lo = float(ddc_active.cost_mvz_high.min())
        k1_hi = float(ddc_active.cost_mvz_high.max())

    if s["dd_bids"] == "clear":
        k1_val = (ui.meur(k1_lo) if round(k1_lo) == round(k1_hi) else ui.rng(k1_lo, k1_hi, "EUR M")) + "/yr"
        k1_mode = "Pay-as-cleared"
    else:
        k1_val = ui.rng(k1_lo, k1_hi, "EUR M") + "/yr"
        k1_mode = f"Pay-as-bid (cost to shaded, IPC {dd_ipc:.0f})"
    if reg_row is not None:
        k1_val += f" ({reg_delta:+,.0f} M lever)"
    elif s["ro_mode"] == "endogenous_ipc_capped" and float(ro_row.ipc_wedge_meur) > 0:
        k1_val += f" (+{float(ro_row.ipc_wedge_meur):,.0f} M RO wedge)"
    elif s["ro_mode"] == "fixed_bids":
        k1_val += f" (RO fixed net {ui.meur(float(ro_row.net_high))})"
    elif float(s["ro_strike"]) != 500.0:
        k1_val += f" (RO K={s['ro_strike']:.0f}: net {ui.meur(float(ro_row.net_high))})"

    k1_help = (
        f"{k1_mode} for {ui.CASE_SHORT[case]} at MVZ high (1-yr Y-1, 30% mothball). "
        f"Coordinated IPC 30 benchmark: pay-as-bid {ui.rng(float(ddc.cost_mvz_high.min()), float(ddc.cost_mvz_high.max()), 'EUR M')} "
        f"vs pay-as-clear {ui.meur(float(clc.cost_mvz_high.mean()))} "
        f"(pricing stake {ui.rng(float(stk.min()), float(stk.max()), 'EUR M')}, "
        f"{ui.rng(float(stk_s.min()), float(stk_s.max()), 'EUR M')} shaded). "
        f"Only NL IPC 30: pay-as-bid {ui.rng(float(ddn.cost_mvz_high.min()), float(ddn.cost_mvz_high.max()), 'EUR M')} "
        f"vs pay-as-clear {ui.meur(float(cln.cost_mvz_high.mean()))}. "
        f"Active RO ({ui.RO_MODE_LABELS[s['ro_mode']]}, K={s['ro_strike']:.0f}): net consumer cost {ui.meur(float(ro_row.net_high))}/yr."
    )

    # KPI 2: Over-forecast Cost (EUR M/yr) — monotonic separation between 2029-30 Y-1 (0 MW) & T-4 reference
    z = ui.csv("v3_cisaf_sizing.csv")
    sz_c = z[(z.design == "sloped") & z.t1_new & (z.t4_share == 0.9) & (z.case == "coordinated")].set_index("bid_rule").saving_sizing
    if extra == 0:
        if case == "coordinated":
            ov_lo, ov_hi = float(ddc_active.over_cost.min()), float(ddc_active.over_cost.max())
            k2_val = ui.rng(ov_lo, ov_hi, "EUR M") + "/yr"
            k2_lbl = f"2029-30 Y-1 over-forecast cost (0 MW)"
        else:
            k2_val = f"EUR 0 M/yr (Y-1) | {ui.meur(float(p.over))}/yr (T-4)"
            k2_lbl = "Over-forecast cost (Only NL)"
    else:
        k2_val = f"{ui.meur(float(p.over))}/yr (T-4 ref)"
        k2_lbl = f"T-4 over-forecast cost ({extra:,} MW)"
    k2_help = (
        f"T-4 sloped reference at {ui.extra_text(extra)} ({ict:.0%} ICT): {ui.meur(float(p.over))}/yr "
        "(falls monotonically as DC load grows). "
        f"At 0 MW floor (2029-30 Y-1, coordinated IPC 30): pay-as-bid "
        f"{ui.rng(float(ddc.over_cost.min()), float(ddc.over_cost.max()), 'EUR M')}/yr, "
        f"pay-as-clear {ui.rng(float(clc.over_cost.min()), float(clc.over_cost.max()), 'EUR M')}/yr; "
        f"IPC 25 cuts shaded upper end to {ui.meur(float(d25.over_cost.max()))}. "
        f"Only-NL 1-yr Y-1 over-forecast cost is EUR 0 M (shortfall-bound), rising to EUR {float(ddn_my.over_cost.max()):,.0f} M "
        f"under multi-year backstop. Later-year CISAF top-up sizing saves {ui.bid(float(sz_c['default']), float(sz_c['Belgian-calibrated']), 'EUR M')}/yr."
    )

    # KPI 3: Firm Capacity Need & Shortfall (GW) — surfaces X_p50 so ict (0% -> 25%) visibly updates Overview
    nc = calc.need_curves("DY2029-30", ict)
    coord_gw = float(np.interp(extra, nc.extra_mw, nc.coordinated))
    nl_gw = float(np.interp(extra, nc.extra_mw, nc.only_nl))
    xp50 = float(calc.x_row("DY2029-30", ict).x_p50)
    sf_nl = float(cln.unserved_gw_mvz_high.mean())
    sf_val_nl = float(cln.shortfall_value_mvz_high.mean())

    if case == "coordinated":
        k3_val = f"{coord_gw:.2f} GW (X: {ui.mw(xp50)})"
        k3_lbl = "P50 coordinated need & headroom X"
    else:
        k3_val = f"{nl_gw:.2f} GW (+{sf_nl:.2f} GW unserved)"
        k3_lbl = "P50 Only-NL need & 1-yr Y-1 shortfall"
    k3_help = (
        f"At {ui.extra_text(extra)} and {ict:.0%} ICT: P50 need is {coord_gw:.2f} GW coordinated (TenneT MVZ high: 0.40 GW; "
        f"headroom X = {ui.mw(xp50)}) vs {nl_gw:.2f} GW Only NL (falls from 3.64 to 2.79 GW at P50, 0 MW extra). "
        f"1-yr non-bankable Y-1 leaves {sf_nl:.2f} GW unserved in Only NL ({ui.meur(sf_val_nl)} shortfall at 4 h x VoLL)."
    )

    # 1. 3-KPI Executive Strip (EUR M/yr and GW only)
    ui.metrics([
        (f"2029-30 Auction Cost ({'Only NL' if case == 'only NL' else 'Coordinated'})", k1_val, k1_help),
        (k2_lbl, k2_val, k2_help),
        (k3_lbl, k3_val, k3_help),
    ])

    # 2. 4-Step Hero Chain ending on Systemic Cost & Rent Transfer (EUR M/yr)
    gap = calc.gap_p50(extra, ict)
    vol = float(ddc_active.v_h.iat[0])
    unserved_c = float(ddc_active.unserved_gw_mvz_high.mean())
    vol_txt = (
        "Derated firm capacity target at Y-1 for MVZ high"
        + (f", leaving {unserved_c:.2f} GW unserved on a 1-yr Y-1 contract."
           if unserved_c > 1e-6 else ", the whole volume of the first delivery year.")
    )
    if s["dd_bids"] == "clear":
        price_str = f"{float(clc_active.avg_price_mvz_high.mean()):.0f} kEUR/MW/yr"
        price_txt = f"Clearing price per derated MW a year (pay-as-clear, IPC {dd_ipc:.0f})."
    else:
        price_str = f"{float(ddc_active.avg_price_mvz_high.min()):.0f} to {float(ddc_active.avg_price_mvz_high.max()):.0f} kEUR/MW/yr"
        price_txt = f"Average paid per derated MW a year, pay-as-bid (IPC {dd_ipc:.0f}), cost-based to shaded."

    br = ui.csv("v3_bid_rule_range.csv")
    br_row = br[(br.bid_rule == "default") & (br.design == "sloped") & (br.case == "coordinated")].iloc[0]
    rent_share = float(br_row.step_on_need) / float(br_row.over_cost)
    sys_cost_core = k1_val.replace("/yr", "")
    step4_txt = (
        f"Active 2029-30 cost; ~{rent_share:.0%} of sloped pay-as-clear over-forecast cost "
        f"({ui.rng(float(clc.over_cost.min()), float(clc.over_cost.max()), 'EUR M')} clear vs "
        f"{ui.rng(float(ddc.over_cost.min()), float(ddc.over_cost.max()), 'EUR M')} bid) is inframarginal rent transfer."
    )
    st.subheader("From a data-centre forecast to systemic cost & rent transfer")
    ui.chain([
        ("1. Data-centre forecast gap", f"{gap:.2f} GW",
         f"P50 2029-30 demand below MVZ high (flat load; X = {ui.mw(xp50)})."),
        ("2. Capacity volume", f"{vol:.1f} GW", vol_txt),
        ("3. Auction price", price_str, price_txt),
        ("4. Systemic cost & rent transfer", sys_cost_core, step4_txt),
    ])

    # 3. 2x2 Scannable Finding Cards (1-2 line takeaways + Explore -> buttons)
    st.markdown("#### Key systemic findings")
    dc0 = dm.dc_twh(0)
    e0 = dm.energy_shares(dc0)
    shp = ui.csv("dd_household_shares.csv").set_index("rule").household_share
    sh_active = dm.shares(s["rule"], calc.dc_twh())
    xb = ui.dd_cross_border(ipc=30.0)
    xb_nov = xb[(xb.xb_regime == "Nov18_explicit_Y1_XB") & (xb.mec_gw == 3.7)]
    xb_rel = xb[(xb.xb_regime == "OnlyNL_with_XB_relief") & (xb.mec_gw >= 2.5) & (xb.bids == "clear")]
    reg = ui.dd_regulatory(case="coordinated", ipc=30.0)
    reg_sde = reg[(reg.lever == "sde_excluded") & (reg.bids.isin(["shaded", "clear"]))].delta_cost_vs_base.abs()

    r1c1, r1c2 = st.columns(2)
    with r1c1, st.container(border=True, height="stretch"):
        st.markdown("**1. Trigger & 1:1 Identity** " + ui.badge_md("threshold"))
        st.markdown(
            "Coordinated 0.4 GW need returns at **10.8 TWh (25% ICT) to 13.7 TWh if none is** ICT "
            "(**6% of draws** published; **in 80% of draws** / **in 21% if none is** back-test-corrected); "
            "Only-NL need falls from **3.64 to 2.79 GW** via 1:1 flat-load identity."
        )
        if st.button("Explore ->", key="exp_thresh"):
            st.switch_page(ui.PAGES["threshold"])

    with r1c2, st.container(border=True, height="stretch"):
        st.markdown("**2. Pricing Rule & Only-NL Shortfall** " + ui.badge_md("price"))
        st.markdown(
            f"Coordinated 2029-30 pay-as-bid runs **{ui.rng(float(ddc.cost_mvz_high.min()), float(ddc.cost_mvz_high.max()), 'EUR M')}** "
            f"vs pay-as-clear **{ui.meur(float(clc.cost_mvz_high.mean()))}** "
            f"(**{ui.rng(float(stk.min()), float(stk.max()), 'EUR M')}** stake; "
            f"**{ui.rng(float(stk_s.min()), float(stk_s.max()), 'EUR M')}** shaded); "
            f"Only NL costs **{ui.rng(float(ddn.cost_mvz_high.min()), float(ddn.cost_mvz_high.max()), 'EUR M')}** / "
            f"**{ui.meur(float(cln.cost_mvz_high.mean()))}** plus **{sf_nl:.2f} GW** unserved (**{ui.meur(sf_val_nl)}** shortfall)."
        )
        if st.button("Explore ->", key="exp_price"):
            st.switch_page(ui.PAGES["price"])

    r2c1, r2c2 = st.columns(2)
    with r2c1, st.container(border=True, height="stretch"):
        st.markdown("**3. Late-2026 Cross-Border, Regulatory & DC Levers** " + ui.badge_md("price"))
        st.markdown(
            f"Nov 18 explicit Y-1 XB adds **{ui.rng(float(xb_nov.delta_cost_vs_derogation.min()), float(xb_nov.delta_cost_vs_derogation.max()), 'EUR M')}**/yr "
            f"coord. (**{ui.rng(float((-xb_rel.delta_social_cost_vs_only_nl_no_xb).min()), float((-xb_rel.delta_social_cost_vs_only_nl_no_xb).max()), 'EUR M')}**/yr Only-NL relief); "
            f"SDE++ exclusion saves **{ui.rng(float(reg_sde.min()), float(reg_sde.max()), 'EUR M')}**/yr; CISAF sizing saves **34 to 31** M/yr; "
            "adequacy-only DC breaks even at **13,800 to 14,700** vs **EUR 46 per MWh**."
        )
        if st.button("Explore ->", key="exp_policy"):
            st.switch_page(ui.PAGES["policy"])

    with r2c2, st.container(border=True, height="stretch"):
        st.markdown("**4. Systemic Cost Allocation** " + ui.badge_md("households"))
        st.markdown(
            f"Planned rule assigns households **{ui.pct(float(shp[ui.PLANNED]))}** of CRM cost on "
            f"**{ui.pct(e0['households'])}** of electricity use (`R0 per kWh`); active rule "
            f"(`{s['rule']}`) assigns **{ui.pct(sh_active['households'])}** while ACM windows blunt peak flexibility signals."
        )
        if st.button("Explore ->", key="exp_alloc"):
            st.switch_page(ui.PAGES["households"])

    # 4. Visual Strip: CBS Trigger Gauge + Late-2026 Design Levers Impact Comparison
    v1, v2 = st.columns([1.0, 1.35])
    with v1:
        st.markdown("#### CBS trigger watch")
        cbs_gauge(extra=extra)
    with v2:
        st.markdown("#### Late-2026 design levers impact (EUR M/yr)")
        with st.container(border=True):
            st.plotly_chart(_levers_tornado_preview(s), config=ui.PLOTLY_CONFIG, width="stretch")
            st.caption(
                f"Social cost impact (auction delta + 4 h x VoLL shortfall + IPC wedge) for {ui.CASE_SHORT[case]}, "
                f"IPC {dd_ipc:.0f}, {ui.BIDS_LABELS[s['dd_bids']]}, MEC {s['mec']:g} GW, RO K={s['ro_strike']:.0f}. "
                "★ marks active controls."
            )
            if st.button("Open full lever explorer", key="open_levers"):
                st.switch_page(ui.PAGES["price"])

    # 5. Collapsed "Model assumptions" Expander (contains ui.DD_NOTE verbatim)
    with st.expander("Model assumptions", expanded=False):
        st.markdown(ui.DD_NOTE)
        st.markdown(
            "- **Means & 1:1 identity.** Costs are expected values over Monte Carlo data-centre draws. "
            "1 MW of flat data-centre load offsets 1 MW of perfectly firm capacity hour for hour (MVZ 2026 fn. 20).\n"
            f"- **IPC 25 & CISAF sizing.** Lowering the 2029-30 IPC from 30 to 25 kEUR/MW/yr cuts the upper end of "
            f"coordinated pay-as-bid over-forecast cost from {ui.meur(float(ddc.over_cost.max()))} to "
            f"{ui.meur(float(d25.over_cost.max()))}. Later-year CISAF top-up sizing saves "
            f"{ui.bid(float(sz_c['default']), float(sz_c['Belgian-calibrated']), 'EUR M')}/yr.\n"
            "- **No raw data required.** All values are read from precomputed public `results/` files."
        )

    # 6. About footer
    ui.about()
