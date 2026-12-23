"""Page 3. Over-forecasting costs most through the price."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import calc
import ui
from src import dashboard_model as dm
from src import procurement as pr

DESIGN_ROWS = [
    ("pay-as-clear, stepped supply", "Pay-as-clear, vertical demand"),
    ("pay-as-clear, stepped supply, existing capped at 25", "Pay-as-clear, vertical, cap 25"),
    ("pay-as-clear, sloped demand", "Pay-as-clear, sloped demand"),
    ("pay-as-clear, sloped demand, existing capped at 25", "Pay-as-clear, sloped, cap 25"),
    ("pay-as-clear, VoLL-sloped (68.9 kEUR/MWh)", "Pay-as-clear, VoLL-sloped (68.9)"),
    ("pay-as-clear, VoLL-sloped (30.0 kEUR/MWh)", "Pay-as-clear, VoLL-sloped (30.0)"),
    ("pay-as-bid", "Pay-as-bid (truthful bids, lower bound)"),
]


def _late2026_tornado(case: str, s: dict) -> None:
    """Dedicated interactive Tornado / Lever Impact Comparison chart (EUR M/yr) for Late-2026 design levers."""
    ipc = float(s["dd_ipc"])
    bids = str(s["dd_bids"])
    bid_rule = str(s["dd_bid_rule"])
    mec_gw = float(s["mec"])
    ro_strike = float(s["ro_strike"])
    ro_mode = str(s["ro_mode"])
    ro_h_infra = float(s["ro_h_infra"])
    reg_lever = str(s["reg_lever"])

    df = calc.late2026_levers_df(
        case=case,
        ipc=ipc,
        bids=bids,
        bid_rule=bid_rule,
        mec_gw=mec_gw,
        ro_strike=ro_strike,
        ro_h_infra=ro_h_infra,
    )

    active_ro_id = {
        "endogenous_ipc_exempt": "ro_endogenous_exempt",
        "endogenous_ipc_capped": "ro_ipc_wedge",
    }.get(ro_mode, "")
    active_xb_id = "nov18_explicit_y1_xb" if case == "coordinated" else "only_nl_xb_relief"
    active_ids = {active_xb_id}
    if reg_lever != "baseline":
        active_ids.add(reg_lever)
    if active_ro_id:
        active_ids.add(active_ro_id)

    by_id = df.set_index("lever_id")
    r_bank = by_id.loc["y1_multiyear_backstop"]
    r_xb = by_id.loc[active_xb_id]

    if reg_lever == "baseline":
        reg_val = "EUR 0 M/yr"
        reg_help = "Baseline selected (30% mothball, 1-yr Y-1). Pick a regulatory lever above to highlight its impact."
    else:
        rr = by_id.loc[reg_lever]
        reg_val = f"{float(rr.social_delta_meur):+,.0f} M/yr"
        reg_help = f"Auction delta {float(rr.auction_delta_meur):+,.0f} M; unserved {float(rr.unserved_gw):.2f} GW. {rr.note}"

    if ro_mode == "fixed_bids":
        ro_val = "EUR 0 M/yr"
        ro_help = "Legacy non-equilibrium fixed bids baseline (IPC 30 precomputed)."
    elif ro_mode == "endogenous_ipc_exempt":
        rr_ex = by_id.loc["ro_endogenous_exempt"]
        ro_val = f"{float(rr_ex.social_delta_meur):+,.0f} M/yr"
        ro_help = f"Endogenous RO pass-through with HLD exemption (K={ro_strike:.0f}, h_infra={ro_h_infra:.1f} h, IPC 30 precomputed)."
    else:
        rr_cap = by_id.loc["ro_ipc_wedge"]
        ro_val = f"Wedge {float(rr_cap.wedge_meur):,.0f} M/yr"
        ro_help = f"Strict IPC cap creates an uncompensated regulatory squeeze on existing generators (K={ro_strike:.0f}, IPC 30 precomputed)."

    xb_val = f"{float(r_xb.social_delta_meur):+,.0f} M/yr"
    xb_help = f"Unserved {float(r_xb.unserved_gw):.2f} GW. {r_xb.note}"
    bank_val = f"{float(r_bank.social_delta_meur):+,.0f} M/yr"
    bank_help = f"Auction delta {float(r_bank.auction_delta_meur):+,.0f} M. {r_bank.note}"

    ui.metrics([
        ("Active regulatory lever (social delta)", reg_val, reg_help),
        ("Active RO mode / IPC wedge (IPC 30)", ro_val, ro_help),
        (f"Nov 18 Y-1 XB at MEC {mec_gw:g} GW", xb_val, xb_help),
        ("15-yr backstop vs 1-yr Y-1", bank_val, bank_help),
    ])

    if np.isclose(ipc, 25.0):
        st.caption(
            "**Precomputed caveat (IPC 25 selected):** Y-1 bankability, Nov 18 cross-border Y-1, and regulatory "
            "sensitivities reflect `IPC = 25 kEUR/MW/yr`, while Endogenous RO payback & IPC wedge rows "
            "(`dd_payback.csv`) are precomputed at `IPC = 30 kEUR/MW/yr` only."
        )

    plot_df = df.sort_values("social_delta_meur", ascending=True).reset_index(drop=True)
    y_labels = [
        ("★ " + r.label) if r.lever_id in active_ids else str(r.label)
        for _, r in plot_df.iterrows()
    ]
    colors = [ui.GREEN if float(v) <= 0 else ui.VERMILLION for v in plot_df.social_delta_meur]
    line_colors = [ui.INK if lid in active_ids else "rgba(0,0,0,0)" for lid in plot_df.lever_id]
    line_widths = [2.5 if lid in active_ids else 0.0 for lid in plot_df.lever_id]
    opacities = [1.0 if lid in active_ids else 0.82 for lid in plot_df.lever_id]

    texts = []
    for _, r in plot_df.iterrows():
        v = float(r.social_delta_meur)
        tag = f"{v:+,.0f} M"
        if float(r.unserved_gw) > 1e-6:
            tag += f" ({float(r.unserved_gw):.2f} GW unserved)"
        elif float(r.wedge_meur) > 1e-6:
            tag += f" (wedge {float(r.wedge_meur):,.0f} M)"
        texts.append(tag)

    fig = go.Figure(go.Bar(
        y=y_labels,
        x=plot_df.social_delta_meur,
        orientation="h",
        marker=dict(
            color=colors,
            opacity=opacities,
            line=dict(color=line_colors, width=line_widths),
        ),
        text=texts,
        textposition="outside",
        cliponaxis=False,
        customdata=np.column_stack([
            plot_df.category,
            plot_df.auction_delta_meur,
            plot_df.unserved_gw,
            plot_df.wedge_meur,
            plot_df.note,
        ]),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Category: %{customdata[0]}<br>"
            "Social cost delta: EUR %{x:+,.0f} M/yr<br>"
            "Auction cost delta: EUR %{customdata[1]:+,.0f} M/yr<br>"
            "Unserved: %{customdata[2]:.2f} GW | IPC wedge: EUR %{customdata[3]:,.0f} M/yr<br>"
            "%{customdata[4]}<extra></extra>"
        ),
    ))
    fig.add_vline(x=0, line=dict(color=ui.INK, width=1.2))
    fig.update_yaxes(autorange="reversed")
    lo_x = min(0.0, float(plot_df.social_delta_meur.min()))
    hi_x = max(0.0, float(plot_df.social_delta_meur.max()))
    span = max(hi_x - lo_x, 100.0)
    fig.update_xaxes(
        title_text=f"Social cost delta vs baseline (EUR M/yr, {ui.CASE_SHORT[case]}, {ui.BIDS_LABELS[bids]})",
        range=[lo_x - 0.25 * span, hi_x + 0.48 * span],
    )
    ui.hero(
        fig,
        f"Late-2026 design levers impact comparison ({ui.CASE_SHORT[case]}, IPC {ipc:.0f}, MEC {mec_gw:g} GW)",
        "Social cost delta (EUR M/yr, including 4 h x VoLL shortfall valuation) across all late-2026 levers: "
        "green bars reduce social cost; vermillion bars add cost, shortfall risk, or an uncompensated IPC wedge. "
        "Outlined bars with ★ mark your active selections.",
        "own model, results/dd_costs.csv, dd_cross_border.csv, v3_cisaf_xb.csv, dd_payback.csv, dd_regulatory.csv",
        height=520,
    )

    disp_t = df[[
        "category", "label", "auction_delta_meur", "social_delta_meur", "unserved_gw", "wedge_meur", "note"
    ]].copy()
    disp_t.columns = [
        "Category", "Lever", "Auction delta (EUR M/yr)", "Social delta (EUR M/yr)",
        "Unserved (GW)", "IPC wedge (EUR M/yr)", "Note",
    ]
    ui.numbers([(
        "Late-2026 design levers comparison (EUR M/yr)",
        disp_t,
        {
            "Auction delta (EUR M/yr)": "%+.0f",
            "Social delta (EUR M/yr)": "%+.0f",
            "Unserved (GW)": "%.2f",
            "IPC wedge (EUR M/yr)": "%.0f",
        },
    )])


def _y1_late2026_section(case: str) -> None:
    """Foreground 2029-30 Y-1 design direction and late-2026 TenneT/ACM/EC insights."""
    st.subheader("2029-30 Y-1 design direction and late-2026 sensitivities")
    st.caption(
        "Full-year Y-1 procurement for DY 2029-30 with symmetric 30% mothballing, 1-year non-bankable new build, "
        "Nov 18 explicit cross-border participation, Art. 22 / SDE++ / DSR / VoLL-sloped sensitivities, and "
        "endogenous Reliability Option pass-through. Use the shared bar below to drive both the tornado chart and all four deep-dive tabs."
    )

    r1 = st.columns([1.7, 2.2, 1.9, 2.2])
    with r1[0]:
        ui.control("seg", "dd_ipc", "2029-30 IPC cap (kEUR/MW)", [30.0, 25.0], fmt=lambda v: f"{v:.0f}")
    with r1[1]:
        ui.control("seg", "dd_bids", "2029-30 bidding mode", list(ui.BIDS_LABELS), fmt=ui.BIDS_LABELS.get)
    with r1[2]:
        ui.control("seg", "dd_bid_rule", "Bid rule", ["default", "Belgian-calibrated"])
    with r1[3]:
        ui.control("select_slider", "mec", "Cross-border MEC (GW)", [0.0, 1.5, 2.22, 2.5, 3.7],
                   fmt=lambda v: f"{v:.2f}" if v == 2.22 else f"{v:.1f}")

    r2 = st.columns([2.2, 2.8, 2.2, 2.8])
    with r2[0]:
        ui.control("seg", "ro_strike", "RO strike K (EUR/MWh)", [300.0, 500.0, 1000.0],
                   fmt=lambda v: f"EUR {v:.0f}/MWh")
    with r2[1]:
        ui.control("select", "ro_mode", "RO pass-through mode", list(ui.RO_MODE_LABELS),
                   fmt=ui.RO_MODE_LABELS.get)
    with r2[2]:
        ui.control("seg", "ro_h_infra", "Inframarginal scarcity hours", [6.8, 0.0],
                   fmt=lambda v: "6.8 h @ 1,500 + cap" if v > 0 else "0 h (cap only)")
    with r2[3]:
        ui.control("select", "reg_lever", "Regulatory sensitivity", list(ui.REG_LEVER_LABELS),
                   fmt=ui.REG_LEVER_LABELS.get)

    s = calc.state()
    _late2026_tornado(case, s)

    t_bank, t_xb, t_reg, t_ro = st.tabs([
        "Y-1 bankability",
        "Cross-border Y-1 (Nov 18)",
        "Regulatory sensitivities",
        "Reliability Option & IPC wedge",
    ])

    ipc = float(s["dd_ipc"])
    bids = str(s["dd_bids"])
    bid_rule = str(s["dd_bid_rule"])
    mec_gw = float(s["mec"])
    ro_k = float(s["ro_strike"])
    ro_mode = str(s["ro_mode"])
    ro_h = float(s["ro_h_infra"])
    reg_lever = str(s["reg_lever"])

    with t_bank:
        dc_all = ui.csv("dd_costs.csv")
        sub = dc_all[
            np.isclose(dc_all.ipc, ipc)
            & (dc_all.mothball == 0.3)
            & (dc_all.bid_rule == bid_rule)
        ].copy()
        g_rows = []
        for reg_key, reg_lab in (("1yr_non_bankable", "1-yr Y-1 (non-bankable)"),
                                 ("multiyear_backstop", "15-yr multi-year backstop")):
            for cs_key, cs_lab in (("coordinated", "Coordinated"), ("only NL", "Only NL")):
                for b_key, b_lab in (("cost", "Pay-as-bid (cost)"),
                                     ("shaded", "Pay-as-bid (shaded)"),
                                     ("clear", "Pay-as-cleared")):
                    r = sub[(sub.y1_regime == reg_key) & (sub.case == cs_key) & (sub.bids == b_key)]
                    auc = float(r.cost_mvz_high.iloc[0])
                    sf = float(r.shortfall_value_mvz_high.iloc[0])
                    un = float(r.unserved_gw_mvz_high.iloc[0])
                    nw = float(r.new_gw_mvz_high.iloc[0])
                    g_rows.append(dict(
                        Regime=reg_lab, Case=cs_lab, BidsKey=b_key, Design=b_lab,
                        Auction=auc, Shortfall=sf, Social=auc + sf,
                        Unserved_GW=un, New_GW=nw,
                    ))
        gdf = pd.DataFrame(g_rows)
        sel = gdf[gdf.Case == ("Coordinated" if case == "coordinated" else "Only NL")]
        line_c = [ui.INK if bk == bids else "rgba(0,0,0,0)" for bk in sel.BidsKey]
        line_w = [2.5 if bk == bids else 0.0 for bk in sel.BidsKey]
        fig_b = go.Figure()
        fig_b.add_trace(go.Bar(
            name="Auction cost (EUR M/yr)",
            x=[f"{'★ ' if r.BidsKey == bids else ''}{r.Design}<br>{r.Regime}" for _, r in sel.iterrows()],
            y=sel.Auction, marker=dict(color=ui.BLUE, line=dict(color=line_c, width=line_w)),
            text=[ui.meur(v) for v in sel.Auction], textposition="inside",
        ))
        fig_b.add_trace(go.Bar(
            name="Shortfall value at 4 h x VoLL (EUR M/yr)",
            x=[f"{'★ ' if r.BidsKey == bids else ''}{r.Design}<br>{r.Regime}" for _, r in sel.iterrows()],
            y=sel.Shortfall, marker=dict(color=ui.VERMILLION, line=dict(color=line_c, width=line_w)),
            text=[ui.meur(v) if v > 0 else "" for v in sel.Shortfall], textposition="outside",
        ))
        fig_b.update_layout(barmode="stack")
        fig_b.update_yaxes(title_text=f"EUR M a year (IPC {ipc:.0f}, {bid_rule} bid rule)",
                           range=[0, max(sel.Social.max() * 1.18, 100.0)])
        ui.hero(
            fig_b,
            f"1-year Y-1 leaves {gdf[gdf.Case == 'Only NL'].Unserved_GW.max():.2f} GW unserved in Only NL without multi-year contracts",
            f"Comparison of 1-year non-bankable Y-1 (0 GW new build in 12 months) against a 15-year multi-year "
            f"backstop at net CONE (60.2 kEUR/MW/yr), symmetric 30% mothballing, IPC {ipc:.0f}, {bid_rule} bid rule. "
            f"Outlined ★ bars mark active bidding mode ({ui.BIDS_LABELS[bids]}).",
            "own model, results/dd_costs.csv", height=360, legend=True,
        )
        disp_b = gdf.drop(columns=["BidsKey"]).rename(columns={
            "Auction": "Auction cost (EUR M)", "Shortfall": "Shortfall value (EUR M)",
            "Social": "Total social cost (EUR M)", "Unserved_GW": "Unserved (GW)", "New_GW": "New build (GW)",
        })
        st.dataframe(disp_b, hide_index=True, width="stretch", column_config={
            "Auction cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Shortfall value (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Total social cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Unserved (GW)": st.column_config.NumberColumn(format="%.2f"),
            "New build (GW)": st.column_config.NumberColumn(format="%.2f"),
        })

    with t_xb:
        xb = ui.dd_cross_border(ipc=ipc, bid_rule=bid_rule, bids=bids).copy()
        xb_lo = xb[xb.p_xb_keur.isna() | np.isclose(xb.p_xb_keur, 14.01)].copy()
        xb_mec = 2.5 if np.isclose(mec_gw, 2.22) else mec_gw
        fig_x = go.Figure()
        reg_styles = [
            ("July_derogation", "July derogation (coord., MEC=0)", ui.GREY, "circle"),
            ("Nov18_explicit_Y1_XB", "Nov 18 explicit Y-1 XB (Art. 26 gross-up)", ui.BLUE, "diamond"),
            ("OnlyNL_with_XB_relief", "Only NL with XB relief (1.64 GW gap)", ui.VERMILLION, "square"),
        ]
        for rkey, rlab, col, sym in reg_styles:
            sub_x = xb_lo[xb_lo.xb_regime == rkey].sort_values("mec_gw")
            fig_x.add_trace(go.Scatter(
                x=sub_x.mec_gw, y=sub_x.total_social_cost_mvz_high,
                mode="lines+markers", name=rlab,
                line=dict(color=col, width=3), marker=dict(size=10, symbol=sym),
                customdata=np.c_[sub_x.unserved_gw_mvz_high, sub_x.rsi_median],
                hovertemplate=rlab + "<br>MEC %{x:.1f} GW: EUR %{y:,.0f} M<br>Unserved %{customdata[0]:.2f} GW, "
                              "RSI %{customdata[1]:.2f}<extra></extra>",
            ))
            act_pt = sub_x[np.isclose(sub_x.mec_gw, xb_mec)]
            if len(act_pt):
                fig_x.add_trace(go.Scatter(
                    x=act_pt.mec_gw, y=act_pt.total_social_cost_mvz_high,
                    mode="markers", showlegend=False,
                    marker=dict(size=16, symbol=sym, color=col, line=dict(color=ui.INK, width=2.5)),
                    hoverinfo="skip",
                ))
        fig_x.add_vline(x=xb_mec, line=dict(color=ui.INK, width=1.5, dash="dash"))
        mec_note = f"Active MEC = {mec_gw:g} GW" + (" (2.5 GW grid)" if np.isclose(mec_gw, 2.22) else "")
        fig_x.add_annotation(x=xb_mec, y=1.02, yref="paper", text=mec_note, showarrow=False,
                             font=dict(color=ui.INK, size=12))
        fig_x.update_xaxes(title_text="Maximum Entry Capacity, MEC (GW derated)")
        fig_x.update_yaxes(title_text="Total social cost (EUR M a year)", rangemode="tozero")
        ui.hero(
            fig_x,
            "Cross-border Y-1 entry prices Art. 26 imports in coordinated runs and removes the Only-NL shortfall at MEC >= 2.5 GW",
            f"DY 2029-30 total social cost (auction + 4 h x VoLL shortfall) across MEC = 0 to 3.7 GW ({ui.BIDS_LABELS[bids]}, "
            f"IPC {ipc:.0f}, {bid_rule} bid rule; lower XB bid 14.01 kEUR/MW/yr shown on lines).",
            "own model, results/dd_cross_border.csv", height=360, legend=True,
        )
        disp_x = xb[["xb_regime", "mec_gw", "p_xb_keur", "v_auction_gw", "xb_cleared_gw", "cost_mvz_high",
                     "unserved_gw_mvz_high", "total_social_cost_mvz_high", "rsi_median",
                     "delta_cost_vs_derogation"]].copy()
        disp_x.columns = ["Regime", "MEC (GW)", "XB bid (kEUR/MW)", "Target (GW)", "XB cleared (GW)",
                          "Auction cost (EUR M)", "Unserved (GW)", "Social cost (EUR M)", "RSI", "Delta vs derog. (EUR M)"]
        st.dataframe(disp_x, hide_index=True, width="stretch", column_config={
            "MEC (GW)": st.column_config.NumberColumn(format="%.1f"),
            "XB bid (kEUR/MW)": st.column_config.NumberColumn(format="%.2f"),
            "Target (GW)": st.column_config.NumberColumn(format="%.2f"),
            "XB cleared (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Auction cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Unserved (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Social cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "RSI": st.column_config.NumberColumn(format="%.2f"),
            "Delta vs derog. (EUR M)": st.column_config.NumberColumn(format="%+.0f"),
        })

        if (ui.RES / "jao_fbmc_summary.csv").exists():
            st.divider()
            st.markdown("#### Empirical Core Flow-Based cross-check (JAO, 2024–2026 winters)")
            st.markdown(":gray-badge[:material/science: Exploratory: Core commercial grid domain only]")
            st.caption(
                "**Exploratory check.** Tests whether 2.5 to 3.7 GW of NL import headroom appears inside the live Core "
                "Flow-Based domain (`-minNL`) during winter hours, rather than assuming static NTCs. "
                "Here `-minNL` measures the grid domain corner (commercial import headroom) rather than foreign "
                "generation availability during shared scarcity. "
                "`Stressed (shadowPrice >= 50 EUR/MWh)` covers 2,397/2,928 hours (82% = routine Core congestion, not "
                "system scarcity; `NL net importing & stressed` is 318 hours). In all three named Dunkelflaute / "
                "cold-spell episodes (Nov 2024, Dec 2024, Jan 2025), `mean_realized_import_gw` is negative "
                "(-3.2 to -4.2 GW: -4.16, -3.21, and -3.78 GW, meaning NL was net exporting)."
            )
            jf_sum = ui.csv("jao_fbmc_summary.csv")
            st_row = jf_sum[jf_sum["slice"] == "NL net importing & stressed"].iloc[0]
            all_st = jf_sum[jf_sum["slice"] == "Stressed (shadowPrice >= 50 EUR/MWh)"].iloc[0]
            ui.metrics([
                (
                    "Stressed NL max import (P10–P50)",
                    f"{float(st_row.p10_gw):.2f} to {float(st_row.p50_gw):.2f} GW",
                    f"Exploratory grid domain corner (-minNL) across {int(st_row.n_hours):,} stressed hours when NL was net importing (mean {float(st_row.mean_gw):.2f} GW).",
                ),
                (
                    "Stressed hours >= 2.5 GW MEC",
                    f"{float(st_row.share_ge_2_5_gw) * 100:.1f}%",
                    f"{float(all_st.share_ge_2_5_gw) * 100:.1f}% across all {int(all_st.n_hours):,}/2,928 routine-congestion winter hours (82% of sample; 2.5 GW removes the Only-NL shortfall if foreign supply is available).",
                ),
                (
                    "Stressed hours >= 3.7 GW MEC",
                    f"{float(st_row.share_ge_3_7_gw) * 100:.1f}%",
                    f"{float(all_st.share_ge_3_7_gw) * 100:.1f}% across all {int(all_st.n_hours):,}/2,928 routine-congestion hours (65.1% in Winter 2025-26 stressed hours).",
                ),
            ])
            fig_j = go.Figure()
            fig_j.add_trace(go.Bar(
                y=jf_sum["slice"],
                x=jf_sum["p50_gw"] - jf_sum["p10_gw"],
                base=jf_sum["p10_gw"],
                orientation="h",
                name="P10 to P50 NL max import (GW)",
                marker_color=ui.SKY,
                opacity=0.65,
                customdata=np.c_[jf_sum["p10_gw"], jf_sum["p50_gw"], jf_sum["share_ge_2_5_gw"] * 100, jf_sum["share_ge_3_7_gw"] * 100, jf_sum["n_hours"]],
                hovertemplate=(
                    "<b>%{y}</b> (n=%{customdata[4]:.0f} h)<br>"
                    "P10–P50 max import: %{customdata[0]:.2f} – %{customdata[1]:.2f} GW<br>"
                    "Hours >= 2.5 GW: %{customdata[2]:.1f}% | >= 3.7 GW: %{customdata[3]:.1f}%<extra></extra>"
                ),
            ))
            fig_j.add_trace(go.Scatter(
                y=jf_sum["slice"],
                x=jf_sum["p50_gw"],
                mode="markers+text",
                name="Median (P50)",
                marker=dict(color=ui.BLUE, size=9),
                text=[f"{v:.2f} GW" for v in jf_sum["p50_gw"]],
                textposition="middle right",
                cliponaxis=False,
                hoverinfo="skip",
            ))
            fig_j.add_vline(x=2.5, line=dict(color=ui.GREEN, width=1.8, dash="dash"),
                            annotation_text="2.5 GW (Only-NL gap = 0)", annotation_position="top")
            fig_j.add_vline(x=3.7, line=dict(color=ui.VERMILLION, width=1.8, dash="dot"),
                            annotation_text="3.7 GW (MVZ shortage import)", annotation_position="bottom right")
            fig_j.update_yaxes(autorange="reversed")
            fig_j.update_xaxes(title_text="Empirical NL Core FBMC max import headroom, -minNL (GW)",
                               range=[0, max(float(jf_sum["p50_gw"].max()) * 1.18, 11.5)])
            ui.hero(
                fig_j,
                "Exploratory Core FBMC check is consistent with 2.5 GW grid headroom in 97–99% of stressed hours, while 3.7 GW binds in ~23–35%",
                "Exploratory: empirical Core FBMC is consistent with (grid domain only; NL was net exporting in the "
                "2024-25 Dunkelflaute episodes and this does not prove foreign generation availability) 2.5 GW of "
                "commercial import headroom across 2,928 winter hours (2024–2026). `-minNL` measures the grid domain "
                "corner rather than foreign generation availability during shared scarcity. "
                "`Stressed (shadowPrice >= 50 EUR/MWh)` covers 2,397/2,928 hours (82% = routine Core congestion, not "
                "system scarcity); in Nov 2024 (-4.16 GW), Dec 2024 (-3.21 GW), and Jan 2025 (-3.78 GW), "
                "`mean_realized_import_gw` is negative (-3.2 to -4.2 GW, meaning NL was net exporting). "
                "Caveat: reflects today's grid and Core commercial domain, not 2030 reinforcements or ACER's CRM MEC methodology.",
                "JAO Core Publication Tool API (maxNetPos, netPos, shadowPrices), results/jao_fbmc_summary.csv",
                height=390,
                legend=True,
            )
            if (ui.RES / "jao_fbmc_binding_cnecs.csv").exists():
                cnecs = ui.csv("jao_fbmc_binding_cnecs.csv").rename(columns={
                    "tso": "TSO", "cnec_name": "Binding CNEC", "binding_hours": "Binding hours",
                    "mean_shadow_price": "Mean shadow price (EUR/MWh)", "max_shadow_price": "Max shadow price (EUR/MWh)",
                    "mean_nl_max_import_gw": "Mean NL max import (GW)",
                })
                with st.expander("Top binding Core CNECs during stressed NL import hours"):
                    st.dataframe(cnecs, hide_index=True, width="stretch", column_config={
                        "Mean shadow price (EUR/MWh)": st.column_config.NumberColumn(format="%.1f"),
                        "Max shadow price (EUR/MWh)": st.column_config.NumberColumn(format="%.1f"),
                        "Mean NL max import (GW)": st.column_config.NumberColumn(format="%.2f"),
                    })

    with t_reg:
        reg = ui.dd_regulatory(case=case, ipc=ipc, bid_rule=bid_rule).copy()
        reg = reg[reg.bids == bids].copy()
        base_unserved = float(reg[reg.lever == "baseline"].unserved_gw_mvz_high.iat[0])
        reg["social_delta_meur"] = reg.delta_cost_vs_base + (reg.unserved_gw_mvz_high - base_unserved) * pr.SHORT_COST
        reg_nonbase = reg[reg.lever != "baseline"].copy()
        reg_nonbase["label"] = [
            ("★ " if lv == reg_lever else "") + ui.REG_LEVER_LABELS.get(lv, lv)
            for lv in reg_nonbase.lever
        ]
        fig_r = go.Figure(go.Bar(
            y=reg_nonbase.label, x=reg_nonbase.delta_cost_vs_base, orientation="h",
            marker=dict(
                color=[ui.GREEN if v <= 0 else ui.VERMILLION for v in reg_nonbase.delta_cost_vs_base],
                line=dict(
                    color=[ui.INK if lv == reg_lever else "rgba(0,0,0,0)" for lv in reg_nonbase.lever],
                    width=[2.5 if lv == reg_lever else 0.0 for lv in reg_nonbase.lever],
                ),
            ),
            text=[f"{v:+.0f} M" + (f" ({u:.2f} GW unserved)" if u > 1e-6 else "")
                  for v, u in zip(reg_nonbase.delta_cost_vs_base, reg_nonbase.unserved_gw_mvz_high)],
            textposition="outside",
        ))
        fig_r.update_yaxes(autorange="reversed")
        lo_x = min(0.0, float(reg_nonbase.delta_cost_vs_base.min()))
        hi_x = max(0.0, float(reg_nonbase.delta_cost_vs_base.max()))
        span = max(hi_x - lo_x, 50.0)
        fig_r.update_xaxes(title_text="Change in auction cost vs baseline (EUR M/yr)",
                           range=[lo_x - 0.15 * span, hi_x + 0.35 * span])
        ui.hero(
            fig_r,
            f"Regulatory levers in {ui.CASE_SHORT[case]}: Art. 22 / exit risk vs SDE++ / viable gas",
            f"Change in DY 2029-30 MVZ-high auction cost (EUR M/yr, IPC {ipc:.0f}, {ui.BIDS_LABELS[bids]}, {bid_rule} bid rule). "
            "Outlined ★ bar marks active regulatory selection. Shortfalls carry an additional 4 h x VoLL adequacy penalty (shown in tornado above).",
            "own model, results/dd_regulatory.csv", height=380,
        )
        disp_r = reg[["lever", "cost_mvz_high", "over_cost", "unserved_gw_mvz_high", "delta_cost_vs_base",
                      "rsi_median"]].copy()
        disp_r["lever"] = disp_r.lever.map(ui.REG_LEVER_LABELS)
        disp_r.columns = ["Lever", "Cost MVZ high (EUR M)", "Over-forecast (EUR M)",
                          "Unserved (GW)", "Delta vs base (EUR M)", "RSI median"]
        st.dataframe(disp_r, hide_index=True, width="stretch", column_config={
            "Cost MVZ high (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Over-forecast (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Unserved (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Delta vs base (EUR M)": st.column_config.NumberColumn(format="%+.0f"),
            "RSI median": st.column_config.NumberColumn(format="%.2f"),
        })

    with t_ro:
        if np.isclose(ipc, 25.0):
            st.caption("Note: `results/dd_payback.csv` is precomputed at `IPC = 30 kEUR/MW/yr` only.")
        pb = ui.dd_payback(case=case, sized="MVZ high", strike=ro_k, h_infra=ro_h)
        pb = pb[pb.bid_rule == bid_rule].copy()
        pb["mode_lab"] = [
            ("★ " if m == ro_mode else "") + ui.RO_MODE_LABELS[m]
            for m in pb.ro_mode
        ]
        sub_b = pb[pb.bids == bids]
        line_c = [ui.INK if m == ro_mode else "rgba(0,0,0,0)" for m in sub_b.ro_mode]
        line_w = [2.5 if m == ro_mode else 0.0 for m in sub_b.ro_mode]
        fig_ro = go.Figure()
        for col_name, lab, clr in (
            ("gross", "Gross auction cost", ui.BLUE),
            ("net_high", "Net consumer cost (conservative)", ui.GREEN),
            ("ipc_wedge_meur", "Uncompensated IPC wedge", ui.VERMILLION),
        ):
            fig_ro.add_trace(go.Bar(
                name=lab, x=sub_b.mode_lab, y=sub_b[col_name],
                marker=dict(color=clr, line=dict(color=line_c, width=line_w)),
                text=[ui.meur(v) for v in sub_b[col_name]], textposition="outside",
            ))
        fig_ro.update_layout(barmode="group")
        fig_ro.update_yaxes(title_text=f"EUR M a year ({ui.BIDS_LABELS[bids]}, {bid_rule}, IPC 30)",
                            range=[0, max(sub_b.gross.max(), sub_b.ipc_wedge_meur.max()) * 1.2])
        ui.hero(
            fig_ro,
            f"Endogenous RO pass-through at K = {ro_k:.0f} EUR/MWh ({pb.payback_per_mw_kEUR.iat[0]:.1f} kEUR/MW/yr expected)",
            f"Comparison of fixed bids, endogenous pass-through with HLD proven-cost IPC exemption, and strict IPC "
            f"capping (h_infra = {ro_h:.1f} h). Outlined ★ bars mark active RO mode ({ui.RO_MODE_LABELS[ro_mode]}).",
            "own model, results/dd_payback.csv", height=360, legend=True,
        )
        disp_ro = pb[["mode_lab", "bids", "gross", "payback_low", "net_high", "ipc_wedge_meur"]].copy()
        disp_ro.columns = ["RO mode", "Bids", "Gross (EUR M)", "Payback (EUR M)", "Net cost (EUR M)",
                           "IPC wedge (EUR M)"]
        st.dataframe(disp_ro, hide_index=True, width="stretch", column_config={
            "Gross (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Payback (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Net cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "IPC wedge (EUR M)": st.column_config.NumberColumn(format="%.0f"),
        })


def render() -> None:
    ui.headline("Over-forecasting costs most through the price, and the auction design decides how much",
                robust="price")
    ddc = ui.dd_costs("coordinated")
    clc = ui.dd_costs("coordinated", cleared=True)
    st.info("**2029-30, like for like.** With the whole volume at Y-1 and an IPC of 30 kEUR/MW a year, the "
            "coordinated case bought for MVZ high costs "
            f"{ui.rng(float(ddc.cost_mvz_high.min()), float(ddc.cost_mvz_high.max()), 'EUR M')} a year under "
            "pay-as-bid (the published design direction), from cost-based to shaded bids, and "
            f"{ui.meur(float(clc.cost_mvz_high.mean()))} under pay-as-cleared (the CISAF fast-track design and the "
            "position argued by Energie-Nederland). Sizing the Y-1 volume to the evidence saves "
            f"{ui.rng(float(ddc.over_cost.min()), float(ddc.over_cost.max()), 'EUR M')} and "
            f"{ui.rng(float(clc.over_cost.min()), float(clc.over_cost.max()), 'EUR M')}. This page shows the price "
            "effect on the pay-as-clear reference for later years, where it is clearest, with pay-as-bid at "
            "cost-based bids beside it.")
    c = st.columns([2, 2.8, 2.2, 2.4, 2.6, 1.8])
    with c[0]:
        case = ui.control("seg", "case", "Case", list(ui.CASE_SHORT),
                          fmt=lambda v: "Coordinated" if v == "coordinated" else "Only NL")
    with c[1]:
        design = ui.control("seg", "design", "Pricing design", list(ui.DESIGN_KEYS),
                            fmt=lambda v: {"sloped": "Clear, sloped", "stepped": "Clear, vertical",
                                           "bid": "Pay-as-bid"}[v])
    with c[2]:
        cap = ui.control("seg", "cap", "Cap on existing units", list(ui.CAP_KEYS),
                         fmt=lambda v: "None" if v == "none" else f"{v} kEUR/MW")
    with c[3]:
        pol = ui.control("seg", "policy", "Volume policy", list(dm.POLICIES),
                         fmt=lambda v: "MVZ high" if v == dm.POLICIES[0] else "MVZ low DC path")
    with c[4]:
        extra = ui.control("slider", "extra", "Extra DC load, 2030 (MW)", min_value=0, max_value=1000, step=50)
    with c[5]:
        ict = ui.control("seg", "ict", "ICT share", [0.0, 0.25], fmt=lambda v: f"{v:.0%}")
    s = calc.state()
    a, b = st.columns([7, 1])
    with a:
        ui.showing(ui.CASE_SHORT[case], ui.DESIGN_SHORT[design], ui.CAP_SHORT[cap], ui.POLICY_SHORT[pol],
                   ui.extra_text(extra), f"ICT share {ict:.0%}")
    with b:
        ui.terms("Pay-as-clear", "Pay-as-bid", "Demand curve", "Derating", "Over-forecast cost",
                 "Symmetric mothballing", "Y-1 bankability", "Cross-border Y-1 (Nov 18)",
                 "Reliability Option (RO)", "Art. 22 and SDE++")

    _y1_late2026_section(case)

    st.subheader("Later-year pay-as-clear price mechanism (100% T-4 reference)")

    p = ui.policy(case, design, cap, s["ict"], pol, extra)
    ws = calc.width_saving(case, cap)
    z = ui.csv("v3_cisaf_sizing.csv")
    z = z[(z.case == case) & (z.design == ("sloped" if design == "sloped" else "clear")) & z.t1_new
          & (z.t4_share == 0.9)].set_index("bid_rule").saving_sizing
    st.info("This page explains the mechanism on the **reference of buying all of MVZ high at T-4, which is not "
            "CISAF-compliant**. It isolates the over-forecast cost and shows what the band protects against. "
            "Under the compliant baseline (90% at T-4, top-up to MVZ high at T-1) the remaining forecast cost is "
            f"the saving from sizing the top-up to the evidence: "
            f"{ui.bid(float(z['default']), float(z['Belgian-calibrated']), 'EUR M')} a year in this case, default "
            "bid rule first and Belgian-calibrated second. Euros on this page use the default bid rule. "
            "The procurement policy page gives both ends.")
    floor_note = ("At 0 MW extra connections (the floor). " if extra == 0 else f"At {extra:,} MW extra. ") + \
        "It is close to zero above about 500 MW."
    ui.metrics([
        ("Total cost, reference", f"{ui.meur(p.cost)} a year", "100% at T-4, not CISAF-compliant. Mean over 2,000 "
                                                                "draws, default bid rule."),
        ("Over-forecast cost, reference", f"{ui.meur(p.over)} a year", "Cost of the policy minus the cost of each "
                                                                        "draw's own need. " + floor_note),
        ("Saving a year from MVZ low's DC path", ui.rng(ws.saving_meur.min(), ws.saving_meur.max(), 'EUR M'), "Range across the demand curves below."),
    ])

    sp = calc.supply_points(design, cap, s["ict"], pol, extra, case)
    curve = sp["curve"]
    xs = np.r_[0.0, curve.cum_gw.to_numpy(), curve.cum_gw.iat[-1] + 4]
    ys = np.r_[curve.bid.iat[0], curve.bid.to_numpy(), sp["net_cone"]]
    q0, p0, q1, p1 = sp["q_own"], sp["p_own"], sp["q_b"], sp["p_b"]
    fig = go.Figure()
    if q1 > q0 + 1e-6 and p1 > p0 + 1e-6:
        fig.add_shape(type="rect", x0=0, x1=q0, y0=p0, y1=p1, fillcolor="rgba(0,114,178,0.35)", line_width=0)
        fig.add_annotation(x=(max(0, q0 - 8) + q0) / 2, y=(p0 + p1) / 2, showarrow=False,
                           text="<b>(c) Step on MW<br>bought anyway</b>:<br>a transfer, no extra MW", font=dict(size=13, color=ui.INK))
        fig.add_shape(type="rect", x0=q0, x1=q1, y0=p0, y1=p1, fillcolor="rgba(213,94,0,0.75)", line_width=0)
    if q1 > q0 + 1e-6:
        fig.add_shape(type="rect", x0=q0, x1=q1, y0=0, y1=p0, fillcolor="rgba(213,94,0,0.45)", line_width=0)
        fig.add_annotation(x=q1, y=p0 * 0.5, ax=90, ay=0, arrowhead=2, xanchor="left",
                           text="<b>Extra MW</b>: a + b",
                           font=dict(size=13, color=ui.MVZ_HIGH), arrowcolor=ui.MVZ_HIGH)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(shape="vh", color=ui.INK, width=2),
                             hovertemplate="%{x:.1f} GW: bid %{y:.1f} kEUR/MW/yr<extra></extra>"))
    fig.add_vline(x=q0, line=dict(color=ui.BLUE, width=2))
    fig.add_vline(x=q1, line=dict(color=ui.MVZ_HIGH, width=2, dash="dash"))
    fig.add_annotation(x=q0, y=1.02, yref="paper", text=f"Own need, P50 draw: target {sp['t_own']:.1f}, cleared {q0:.1f} GW", showarrow=False,
                       xanchor="right", font=dict(color=ui.BLUE, size=13))
    pol_lbl = "Bought for MVZ high" if pol == dm.POLICIES[0] else "Bought for MVZ low DC path"
    fig.add_annotation(x=q1, y=1.02, yref="paper", text=f"{pol_lbl}: target {sp['t_b']:.1f}, cleared {q1:.1f} GW",
                       showarrow=False, xanchor="left", font=dict(color=ui.MVZ_HIGH, size=13))
    fig.update_xaxes(title_text="Derated firm capacity (GW)", range=[max(0, q0 - 8), xs[-1]])
    fig.update_yaxes(title_text="Price (kEUR per derated MW a year)", range=[0, max(ys.max(), p1) * 1.12])
    share = p.step_on_need / p.over if p.over > 1 else None
    extra_ab = float(p.volume_part + p.step_on_extra)
    ttl = (f"{ui.pct(share)} of the over-forecast cost is a price step on MW that would be bought anyway: "
           + (ui.step_ratio(case, design) if design != "bid" else
              (f"about {ui.ratio_txt(p.step_on_need / extra_ab)} euros per euro of extra capacity"
               if extra_ab > 1e-6 else "almost all is a price step on existing capacity")) if share is not None
           else "At this connection level there is almost no over-forecast cost")
    ui.hero(fig, ttl, "Supply curve (bids, kEUR per derated MW a year) against derated firm capacity (GW). Lines: "
                      "the P50 draw's own need and the volume bought, delivery year 2029-30. Target is the volume asked for. "
                      "Cleared is what the sloped demand curve buys, which runs past the target while the price is "
                      "below net CONE. Prices are averages paid per MW"
                      + (" (pay-as-bid pays each bid)." if design == "bid" else "."),
            "MVZ 2026 fleet and shortage contributions, Elia CRM fixed costs, ERAA 2025 CONE. P50 draw.", height=430)

    ins = ui.csv("v3_insurance.csv")

    def be(rule: str) -> str:
        r = ins[ins.bid_rule == rule]
        return (f"{r.breakeven_voll_consumer_upper_keur.min():.0f} to "
                f"{r.breakeven_voll_consumer_curve_keur.max():.0f}")
    d = ui.csv("procurement_designs.csv")
    d = d[(d.extra_mw == 0) & (d.case == case)].set_index("market")
    rows = [(lab, float(d.loc[m, "volume_part_mean"]), float(d.loc[m, "step_on_extra_mean"]),
             float(d.loc[m, "step_on_need_mean"])) for m, lab in DESIGN_ROWS]
    tot = [a + b + c for _, a, b, c in rows]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[3] for r in rows], orientation="h", marker_color=ui.BLUE,
                         name="(c) Step on MW bought anyway",
                         hovertemplate="%{y}: step on MW bought anyway EUR %{x:,.0f} M<extra></extra>"))
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[2] for r in rows], orientation="h", marker_color=ui.SKY,
                         name="(b) Step on the extra MW",
                         hovertemplate="%{y}: step on the extra MW EUR %{x:,.0f} M<extra></extra>"))
    fig.add_trace(go.Bar(y=[r[0] for r in rows], x=[r[1] for r in rows], orientation="h", marker_color=ui.LIGHT_GREY,
                         name="(a) Extra MW at the old price", text=[ui.meur(t) for t in tot], textposition="outside",
                         hovertemplate="%{y}: extra MW at the old price EUR %{x:,.0f} M<extra></extra>"))
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="Over-forecast cost (EUR M a year)", range=[0, max(tot) * 1.25])
    ui.hero(fig, f"On the reference, the auction design puts the over-forecast cost at "
                 f"{ui.rng(min(tot), max(tot), 'EUR M')} a year",
            f"Over-forecast cost of buying for MVZ high ({ui.CASE_SHORT[case]}, 0 MW extra), EUR M a year, in three "
            "parts: (a) the extra MW at the old price (grey), (b) the price step on the extra MW (light blue) and "
            "(c) the price step on MW that would be bought anyway (blue). The extra capacity costs a + b. In the "
            f"coordinated case it costs {ui.rng(ins.extra_capacity.min(), ins.extra_capacity.max(), 'EUR M')} a "
            "year and, on TenneT's LOLE response, avoids unserved energy worth "
            f"{ui.rng(ins.eens_curve_value_meur.min(), ins.eens_upper_value_meur.max(), 'EUR M')} a year at VoLL, "
            "several times its own cost. Part c buys no extra MW. It is a transfer to plant owners, a question of who "
            "pays rather than of reliability. In a single pay-as-clear auction a + b cannot be bought without c. "
            "Counting c, consumers break even at a VoLL of "
            f"{be('default')} kEUR/MWh with default bids and {be('Belgian-calibrated')} kEUR/MWh with "
            "Belgian-calibrated bids, against the published 68.9. These multiples are arithmetic from the published "
            "VoLL and CONE, not a view on the 4-hour standard, which the government has still to set.",
            "This study, 10,000 draws. Belgium pays each unit its own bid (Elia Y-4 2029-30 auction report). The "
            "Dutch rule is not yet decided.", height=330)

    wt = ws.copy()
    fig = go.Figure(go.Bar(y=wt.curve, x=wt.saving_meur, orientation="h",
                           marker_color=[ui.BLUE if "Vertical" in c else ui.SKY for c in wt.curve],
                           text=[ui.meur(v) for v in wt.saving_meur], textposition="outside",
                           hovertemplate="%{y}: saving EUR %{x:,.0f} M a year<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title_text="Saving from MVZ low's data-centre path (EUR M a year)",
                     range=[0, wt.saving_meur.max() * 1.3])
    ui.hero(fig, "The shape of the demand curve decides whether a better forecast saves money",
            "Saving from sizing on MVZ low's data-centre path instead of MVZ high, by demand curve. The sloped "
            "curve's width either side of the target is a working assumption (0.5 GW default).",
            "This study, 2,000 draws, 0 MW extra connections.", height=260)

    ui.means([
        "On the reference, buying for MVZ high when demand comes in lower costs mostly through the price. One "
        "higher clearing price is paid on every MW, also on the MW that would be bought anyway. That part is a "
        "transfer to plant owners, a question of who pays rather than of reliability. The step rule says when it "
        "is large.",
        "On the reference, a cap on existing units, or paying each unit its bid, cuts that cost sharply. Under the "
        "compliant baseline a cap with the cost-based exception saves nothing. Truthful pay-as-bid is a "
        "lower bound, because real bidders bid up towards the expected price.",
        "A sloped demand curve keeps buying closing gas beyond the target, so a lower target barely lowers the "
        "price. With vertical demand a better forecast saves far more.",
    ])

    rows_p = []
    for pp in dm.POLICIES:
        r = ui.policy(case, design, cap, s["ict"], pp, extra)
        rows_p.append({"Policy": ui.POLICY_SHORT[pp].capitalize(), "Volume (GW)": r.volume_gw, "Cost (EUR M)": r.cost,
                       "Own need (EUR M)": r.cost_own_need, "Over-forecast (EUR M)": r.over,
                       "Extra capacity, a + b (EUR M)": r.volume_part + r.step_on_extra,
                       "Step on MW bought anyway, c (EUR M)": r.step_on_need, "Top-up draws (%)": r.topup_share * 100})
    t1 = pd.DataFrame(rows_p)
    t2 = pd.DataFrame({"Design": [lab for _, lab in DESIGN_ROWS],
                       "Cost at MVZ high (EUR M)": [float(d.loc[m, "cost_h_meur"]) for m, _ in DESIGN_ROWS],
                       "Over-forecast (EUR M)": tot, "Price share (%)": [float(d.loc[m, "price_share"]) * 100
                                                                         for m, _ in DESIGN_ROWS]})
    t3 = pd.DataFrame({"Demand curve": wt.curve, "Saving (EUR M)": wt.saving_meur})

    def unconstrained() -> None:
        st.markdown("**Unconstrained cost-minimising rule**")
        st.warning("This rule minimises expected cost with shortfalls valued at 4 h x VoLL. It deliberately stays "
                   "short of the 4-hour standard when the next MW would tip the price on every MW. It is shown for "
                   "insight, not as a policy.")
        pp = ui.csv("procurement_policies.csv")
        pp = pp[(pp.mothball == 0.3) & (pp.policy == "Two-stage optimum (T-4 then T-1)")]
        ut = pd.DataFrame({"Extra DC load (MW)": pp.extra_mw, "Case": pp.case, "Bought at T-4 (GW)": pp.q4,
                           "Expected cost (EUR M)": pp.total, "Expected shortfall (GW)": pp.unserved_gw,
                           "Shortfall chance (%)": pp.p_unserved * 100})
        st.dataframe(ut, hide_index=True, width="stretch", column_config={
            "Extra DC load (MW)": st.column_config.NumberColumn(format="%.0f"),
            "Bought at T-4 (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Expected cost (EUR M)": st.column_config.NumberColumn(format="%.0f"),
            "Expected shortfall (GW)": st.column_config.NumberColumn(format="%.2f"),
            "Shortfall chance (%)": st.column_config.NumberColumn(format="%.0f%%")})
        st.caption("10,000 draws. The closed-form newsvendor matches the simulated optimum (validation item 5).")

    ui.numbers([("Volume policies that meet the 4-hour standard (2,000 draws)", t1,
                 {"Volume (GW)": "%.2f", "Cost (EUR M)": "%.0f", "Own need (EUR M)": "%.0f",
                  "Over-forecast (EUR M)": "%.0f", "Extra capacity, a + b (EUR M)": "%.0f",
                  "Step on MW bought anyway, c (EUR M)": "%.0f", "Top-up draws (%)": "%.0f%%"}),
                ("Over-forecast cost by design (10,000 draws, 0 MW extra)", t2,
                 {"Cost at MVZ high (EUR M)": "%.0f", "Over-forecast (EUR M)": "%.0f", "Price share (%)": "%.0f%%"}),
                ("Demand-curve width sweep", t3, {"Saving (EUR M)": "%.0f"})], extra=unconstrained)
    ui.caveats([
        "Every later-year policy meets the 4-hour standard. Where a draw needs more, the policy tops up to that need.",
        "For 2029-30 (100% Y-1), a 1-year contract is non-bankable for new build (0 GW), leaving 1.64 GW unserved "
        "in Only NL unless multi-year contracts or cross-border entry (>= 2.5 GW) apply.",
        "Truthful pay-as-bid is a lower bound. Shaded bids move up to the expected clearing price capped at IPC "
        "(or own cost if exempt).",
        "The standard sloped curve's width (0.5 GW either side) and cap (1.5 times net-CONE) are working "
        "assumptions. The VoLL-sloped curve anchors at net CONE and scales widths inversely with VoLL.",
        "Explicit Y-1 cross-border entry is modelled in the 2029-30 sensitivity tab (results/dd_cross_border.csv) "
        "using Elia CRM bid benchmarks and EU Reg 2019/943 Art. 26 target gross-up.",
    ])
    ui.about()
