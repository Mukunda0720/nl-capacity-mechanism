"""Page 5. How it works, in one picture."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import ui


def render() -> None:
    ui.headline("How it works, in one picture")
    st.markdown(f"Full method, results and sources: [study report (PDF)]({ui.REPO_URL}/blob/main/report/report.pdf).")
    ui.chain([
        ("Queue and CBS", "Inputs", "TenneT and Netbeheer queue, CBS 5.7 TWh in 2025"),
        ("Data-centre draws", "10,000", "Build chances, lead times, utilisation"),
        ("Gap to MVZ", "GW", "Each draw against MVZ 2026 high"),
        ("Identity", "1 for 1", "1 MW less flat load, 1 MW less firm capacity"),
        ("TenneT volumes", "0.4 or 3.7 GW", "MVZ 2026 table 4-4"),
        ("Supply curve and price", "kEUR/MW/yr", "MVZ fleet, Elia CRM costs, ERAA CONE"),
        ("Total cost", "EUR M", "Pay-as-clear, pay-as-bid, caps"),
        ("Allocation rule", "Shares", "ERAA weather, MFFBAS, ElaadNL, ACM windows"),
        ("Cost allocation", "EUR M & % shares", "Sector pools & tariff distortion across R0–R3"),
    ], cls="flow")
    st.markdown("#### Caveats")
    st.markdown("\n".join(f"- {c}" for c in [
        "Volumes come from TenneT's published runs plus the identity, not from this study's adequacy model.",
        "The single node is used only for the timing of scarcity. It overstates Dutch sensitivity to the margin "
        "about sevenfold.",
        "TenneT corrected the MVZ 2026 on 9 October 2026. The 2035 only-NL run and the 2028 and 2035 shortage "
        "contributions predate it, so 2035 is left out. The 2030 runs used here are unchanged.",
        "With these inputs the cost-based reliability standard comes out near 1 hour, not 4.",
        "Truthful pay-as-bid is a lower bound. Shaded bids move towards the expected clearing price capped at IPC "
        "(or own cost if exempt).",
        "Symmetric 30% mothballing and 1-year Y-1 new-build non-bankability (0 GW new build in 12 months) are "
        "applied in the 2029-30 primary runs, with 0% mothballing and 15-year multi-year backstop as sensitivities.",
        "There is no public split between data centres and ICT in the MVZ category.",
        "Explicit Y-1 cross-border entry (Nov 18 shift, Art. 26 gross-up) and CISAF fn. 6 Y-4/Y-1 reservation "
        "(25% Y-1 at MEC = 2.22 GW) are modelled in results/dd_cross_border.csv and results/v3_cisaf_xb.csv.",
    ]))

    with st.expander("Assumption register"):
        a = ui.csv("dc_demand_assumptions.csv")
        a.columns = [c.replace("_", " ").capitalize() for c in a.columns]
        st.dataframe(a, hide_index=True, width="stretch")
        extra = pd.DataFrame([
            ("Symmetric mothballing on closing gas", "30% unavailable (2.00 GW derated)", "Working", "0% sensitivity (2.86 GW)"),
            ("Y-1 new-build bankability (2029-30)", "0 GW on 1-year Y-1 contract", "Working", "Unlimited under 15-yr backstop at net CONE"),
            ("Sloped demand curve width", "0.5 GW either side of the target", "Working", "0.25 to 1 GW"),
            ("VoLL-sloped demand curve width (d_c)", "0.81 GW at VoLL = 68.9 kEUR/MWh", "Derived", "1.87 GW at VoLL = 30.0 kEUR/MWh"),
            ("Sloped demand curve cap", "1.5 times net-CONE (90.3 kEUR/MW/yr)", "Working", "Guidehouse: 1.25 to 1.5"),
            ("Intermediate price cap (IPC)", "30 kEUR/MW/yr (2029-30), cost-based exemption", "Working", "25 kEUR/MW/yr sensitivity"),
            ("Cross-border Y-1 entry (MEC)", "0 to 3.7 GW derated, Art. 26 gross-up", "Sourced", "MVZ 2026 net import 3.7 GW, Elia bids 14.01 to 25.39"),
            ("CISAF fn. 6 Y-4/Y-1 reservation", "25% Y-1 at MEC = 2.22 GW (coordinated)", "Sourced", "C/2025/3602 fn. 6, TenneT 18 Nov 2026"),
            ("RO inframarginal scarcity spikes", "6.8 h @ 1,500 EUR/MWh + 4.0 h @ 5,000", "Working", "K = 300, 500, 1000 EUR/MWh, 0 h lower bound"),
            ("DSR ERAA shedding split", "0.85 shedding derating (0.68 GW)", "Working", "MVZ blended 0.4305 (0.34 GW)"),
            ("Share of 'Datacenters & ICT' growth that is ICT", "0%", "Working", "0% and 25%"),
            ("Net-CONE", "60.2 kEUR/MW/yr", "Derived", "ERAA 2025 CONE"),
            ("VoLL", "68,887 EUR/MWh", "Sourced", "ACM 2022 (30,000 EUR/MWh reset sensitivity)"),
        ], columns=["Input", "Base value", "Status", "Range or source"])
        st.dataframe(extra, hide_index=True, width="stretch")
    with st.expander("Validation"):
        st.dataframe(pd.DataFrame([
            (1, "Data-centre demand 2025 reproduces CBS 5,664 GWh", "Pass"),
            (2, "Adequacy model reproduces MVZ 2026 LOLE", "High passes, low fails. Explained: the single node is "
                                                           "about seven times too sensitive"),
            (3, "Added capacity 2030 near the 400 MW", "Explained: 400 MW is the coordinated run, only NL is 3.7 GW"),
            (4, "Total cost near EUR 300 to 600 M", "Coordinated passes (EUR 224 to 514 M). Only NL reaches EUR 1,481 M "
                                                    "clear + EUR 452 M shortfall under 1-yr Y-1 (1.64 GW unserved)"),
            (5, "LOLE monotone, newsvendor closed form equals simulation", "Pass"),
            (6, "Allocation sums to 100% under every rule", "Pass"),
            (7, "Fixed seeds, pinned environment, one-command pipeline", "Pass, with manual downloads"),
        ], columns=["#", "Check", "Result"]), hide_index=True, width="stretch")
    with st.expander("Download all results"):
        st.download_button("Download all result CSVs (zip)", ui.results_zip(), file_name="results.zip",
                           mime="application/zip")
        st.caption("Derived results of this study. See DATA_SOURCES.md for each input's source and licence.")

    st.markdown("#### Sources")
    st.markdown("\n".join(f"- {s}" for s in [
        "TenneT, Monitor Voorzieningszekerheid 2026 (MVZ 2026), October 2026 corrigendum, HLD (July 2026) and Sounding Board (18 Nov 2026)",
        "ENTSO-E, ERAA 2025 (demand, weather, capacities, CONE)",
        "Elia, CRM auction reports and explanatory note DY2029 Y-4",
        "European Commission, CISAF C/2025/3602 Annex I (criterion 10, fn. 6) and EU Reg 2019/943 (Art. 22 and Art. 26)",
        "Guidehouse and Frontier Economics, capacity mechanism study for the Netherlands (January 2026)",
        "ACM, VoLL 68,887 EUR/MWh and the small-user tariff windows (July 2026)",
        "CBS StatLine (households, electricity use, data centres)",
        "MFFBAS standard profiles 2026, ElaadNL Charging Profiles Generator",
    ]))
    st.caption(f"Full list with links and licences: DATA_SOURCES.md in the [repository]({ui.REPO_URL}).")
    ui.about()
