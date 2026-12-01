"""
Assumption register for the screening model (screening_model.py).

Every number the model uses lives here, with its source and a status:
  SOURCED      - read from a primary or published document (cited)
  DERIVED      - computed from sourced numbers (formula given)
  CALIBRATED   - fitted inside the model to an observed outcome
  WORKING      - no public source; fixed for the base case and swept in the sensitivities

Base case is fixed. Sensitivities change one row at a time (see SWEEPS).
"""
from __future__ import annotations

RHO = 0.07  # discount rate, also the network WACC used in study_params

# ---------------------------------------------------------------- network fee (TenneT HS, 2026)
HS_KW_CONTRACTED = 65.62         # EUR/kW/yr   ACM tarievenbesluit TenneT 2026 (ACM/UIT/662819, 18-11-2025), tabel 2
HS_KWMAX_WEIGHTED_MONTH = 7.77   # EUR/kW/month same table
KWMAX_WEIGHT = 0.90              # ACM codebesluit expects weighted use ~10% below unweighted (same decision, fn 48)
TAU_FIRM = 1000 * (HS_KW_CONTRACTED + 12 * HS_KWMAX_WEIGHTED_MONTH * KWMAX_WEIGHT)   # EUR/MW/yr, DERIVED ~149.5k
EHS_TAU_FIRM = 1000 * (49.28 + 12 * 6.17 * KWMAX_WEIGHT)                             # EUR/MW/yr, ~115.9k (sensitivity)

# ---------------------------------------------------------------- reinforcement
REINF_CAPEX_EUR_MW = 1_500_000.0  # DERIVED (public-data pass 20 Nov 2026): TenneT via Ecorys (2024) ~EUR 2M/MW all-in HV;
                                  # FIEN26 p.21 TenneT onshore EHS/HS capex ~EUR 73bn / 20-40 GW peak growth, 40-60%
                                  # demand-driven -> EUR 0.7-2.2M/MW. No per-project costs published. Swept 0.75-2.5M.
REINF_LIFE_YR = 30
REINF_OM = 0.0                    # study_params bundles O&M into the 98k annuity; kept identical
A_REINF = 98_000.0 * REINF_CAPEX_EUR_MW / 1_250_000.0   # EUR/MW/yr; study_params annuity (98k at EUR 1.25M) rescaled
LEAD = 9                          # yr, SOURCED: MW-weighted relief year on the capacity map (2034-36) minus 2026 = 9.2;
                                  # data/raw/capaciteitskaart_tennet_afname_2026-11-20.csv; swept 8 / 10
MAP_SNAPSHOT = "data/raw/capaciteitskaart_tennet_afname_2026-11-20.csv"
SNAPSHOT_YEAR = 2026
PLAN_FACTOR = 1.0                 # WORKING: operator reinforces for every queued firm MW; swept 0.5
T_FLEX = 2                        # yr, restricted tiers use existing headroom (WORKING)

# ---------------------------------------------------------------- data centres
# value of an operating MW to its developer, EUR/MW/yr = (yield on cost - cost of capital) x capex
CAPEX_EUR_MW = 10_000_000.0       # DERIVED: KPMG 2026 benchmark construction $6.7-8.5M/MW; Pure DC Amsterdam
                                  # EUR 1bn / 78 MW = 12.8M/MW. 10M is the midpoint.
SPREAD = {"colo": 0.03, "cloud": 0.04, "ai": 0.05}   # WORKING spread over WACC; swept x0.5 and x1.5
MARGIN = {k: CAPEX_EUR_MW * s for k, s in SPREAD.items()}   # 300k / 400k / 500k
POWERED_LAND_PREMIUM = 2_260_000.0  # EUR/MW, JLL EMEA 2026: FLAP-D prime powered land (cross-check only)
T_HORIZON = 15
MU = 0.08                         # WORKING: yearly fall in build probability while waiting; swept 0.04 / 0.12
KAPPA = 0.02                      # WORKING: cost of a bank guarantee, % of deposit per year; swept 0.01 / 0.03
FLIP = 150_000.0                  # WORKING: value to a speculator of holding a place; swept 50k / 300k
CONCENTRATION = 2.0               # WORKING: spread of seriousness (Beta a+b); swept 1 / 4 / 8

# ---------------------------------------------------------------- Dutch queue facts (step 1-2 research, 20 Nov 2026)
# Netbeheer Nederland, Stand van de Uitvoering halfjaar 2026 (5 Oct 2026), p.17: TenneT demand (afname) queue,
# unique requests / GW at year end. "vooral industriele grootverbruikers, batterijprojecten en datacenters".
TENNET_AFNAME_QUEUE = {2022: (107, 26.4), 2023: (237, 57.8), 2024: (279, 65.8), 2025: (210, 35.0), 2026.5: (205, 34.2)}
DSO_AFNAME_QUEUE_GW_2026H1 = 9.986          # same report p.15 (15,498 requests)
# NOS / Nieuwsuur, 15 Oct 2026, figures from the grid operators: data centres ~one third of requested capacity, ~15 GW
DC_QUEUE_GW_NL = 15.0
DC_SHARE = DC_QUEUE_GW_NL / (TENNET_AFNAME_QUEUE[2026.5][1] + DSO_AFNAME_QUEUE_GW_2026H1)   # 0.339, DERIVED
# TenneT queue clean-up 2025. Arithmetic (all GW of demand / afname requests at TenneT):
#   queue on 1 Sep 2025 (before the clean-up): 212 requests, 38.0 GW. Netbeheer Nederland, Stand van de Uitvoering
#     September 2025, p.4 and p.11 (peildatum 1 September 2025).
#   removed in November 2025: 143 non-viable requests, 37 GW afname. TenneT, as reported by Solar Magazine
#     (7 Nov 2025). No primary TenneT text found.
#   left at end-2025: 210 requests, 35.0 GW. Netbeheer Nederland, Stand van de Uitvoering halfjaar 2026, p.17.
#   exit share = removed / (removed + left) = 37 / (37 + 35) = 0.514.
#   38.0 - 37 is not 35.0, so the 37 GW also covered requests outside the 1 September count (or requests that
#   entered after it). The share therefore uses removed + left as its base, not the 1 September queue.
NL_CLEANUP_REMOVED_GW = 37.0
NL_CLEANUP_REMAINING_GW = TENNET_AFNAME_QUEUE[2025][1]          # 35.0, end-2025
NL_QUEUE_SEP_2025_GW = 38.0                                       # before the clean-up (cross-check only)
NL_EXIT_SHARE = NL_CLEANUP_REMOVED_GW / (NL_CLEANUP_REMOVED_GW + NL_CLEANUP_REMAINING_GW)   # 0.514, SOURCED
NL_EXIT_SHARE_V2 = 37.0 / (37.0 + 38.0)                           # 0.493, v2 base (38 GW read as left), swept
NL_EXIT_SHARE_ALT = NL_CLEANUP_REMOVED_GW / TENNET_AFNAME_QUEUE[2024][1]                      # 0.562 (end-2024 base)
P_STAR = 0.25                     # WORKING: build chance below which a request has no "realistic economic chance";
                                  # swept 0.15 / 0.35. Same cut as SPECULATIVE_P.
# Regional queue flow H1 2026 (same report p.15): 15,154 at start, 613 left for other reasons (cancellations)
DSO_CANCEL_HAZARD = 1 - (1 - 613 / 15_154) ** 2   # 7.9%/yr, cross-check for MU (counts of small firms, not DCs)

# queue pool: data centres' share of the national demand queue applied to TenneT's demand queue
QUEUE_TOTAL_MW = 1000 * DC_SHARE * TENNET_AFNAME_QUEUE[2026.5][1]   # ~11.6 GW, DERIVED; swept 10.3 (old) / 15.0 GW
OLD_POOL_MW = 10_300.0            # earlier pool (2.4 + 7.9 GW stage split in study_params; no source for the split)
SITE_MIX = {"colo": 0.25, "cloud": 0.35, "ai": 0.40}   # WORKING
QUEUE_MW = {k: QUEUE_TOTAL_MW * v for k, v in SITE_MIX.items()}

# headroom available to restricted tiers before reinforcement
H_FIRM = 0.0
# TenneT TDTR round April 2025 (afname, >=85% availability, i.e. <=~1,314 h curtailed), 110/150 kV, MW, rounded.
# SOURCED: TenneT press release 7 Apr 2025, image saved as data/raw/public_headroom/tennet_tdtr_resultaat_2025.jpg.
# Enschede sits inside Overijssel (900 MW), whose split is not published -> 0 here (Overijssel is not demand-congested).
TDTR_2025_MW = {"Noord-Holland": 400, "Noordelijk Zuid-Holland": 600, "Flevopolder, Utrecht en Gelderland": 100,
                "Zeeland": 700, "Noord-Brabant": 300, "Limburg": 300, "Enschede": 0}
TDTR_2025_TOTAL_MW = 9_100        # all regions + 4,000 MW at 220/380 kV
TDTR_2025_BATTERY_MW = 6_000      # SOURCED (press, Nov 2025): ~6 GW of the 9.1 GW went to batteries; pool now fully allocated
BATTERY_TAKE = TDTR_2025_BATTERY_MW / TDTR_2025_TOTAL_MW     # 0.66
# NL load-duration curve (Energy-Charts / ENTSO-E, 15-min, 2025; data/raw/public_headroom): headroom at the 438th /
# 1,314th highest hour as a share of peak = 11.1% / 19.9% (2023: 16.4 / 23.8). DERIVED; recomputed 20 Nov 2026.
LDC_438, LDC_1314 = 0.111, 0.199
H_1314 = float(sum(TDTR_2025_MW.values()))  # 2,400 MW: one TDTR-sized round in the 7 congested areas (was 4,354 WORKING)
H_438 = H_1314 * LDC_438 / LDC_1314         # ~1,339 MW: same area, curtailment limited to 438 h (DERIVED)

# ---------------------------------------------------------------- calibration target (AEP Ohio)
AEP_REQUESTED_MW, AEP_SIGNED_MW = 13_022.7, 5_642.0      # SOURCED: AEP Ohio release 13 Feb 2026
AEP_EXIT_SHARE = 1 - AEP_SIGNED_MW / AEP_REQUESTED_MW     # 0.567
AEP_MIN_SHARE = 0.85                                      # SOURCED: Schedule DCT 85% minimum billing demand
AEP_TERM_YR = 8                                           # SOURCED: initial term = ramp + 8 yr (12 yr swept)
AEP_CONNECT_YR = 3

# ---------------------------------------------------------------- other commitment rules (cross-country test, 20 Nov 2026)
# exit share = MW that left / MW before. Commitment in EUR/MW at 0.87 EUR/USD. All mixed cases; none as clean as AEP.
USD_EUR = 0.87
FOREIGN_CASES = [
    # name, commitment EUR/MW forfeitable, exit share observed, note
    ("UK NESO Gate 2 (2025)", 0.0, 0.0, "readiness only, no money; ~96-97 GW -> 99 GW demand (DERIVED, two sources)"),
    ("ERCOT Batch Zero (Sep 2026)", 50_000 * USD_EUR, 0.61, "$50k/MW security + study maturity; 496.5 -> 194.3 GW; provisional"),
    ("Exelon TSAs (2026)", None, 0.40, "collateral = 10 yr transmission revenue; 18 -> 11 GW 'high-probability' pipeline"),
    ("AEP Ohio (2025)", None, AEP_EXIT_SHARE, "85% minimum take, ramp + 8 yr; 13,023 -> 5,642 MW"),
]


def aep_commitment(tau: float, years: int = AEP_TERM_YR) -> float:
    """PV of the minimum charges an AEP signer owes even if never energized, in Dutch fee terms."""
    return AEP_MIN_SHARE * tau * sum((1 + RHO) ** -t for t in range(1, years + 1))


# ---------------------------------------------------------------- households
N_HH = 8_400_000                  # study_params NL_HOUSEHOLDS
# household share of a change in TenneT HS cost (DERIVED, public-data pass 20 Nov 2026):
#   HS revenue ~EUR 2.30bn (ACM TenneT tariff proposal 2027: 17.46 GW x 65.62 + 148.6M kW-month x 7.77);
#   HS-direct users ~EUR 0.42bn (FIEN26 p.47) -> 82% cascades to regional operators;
#   small users pay 58-63% of regional cost (FIEN26 p.47; IBO 2025 p.73/87); households ~75% of small users (GUESS)
HH_SHARE = 0.82 * 0.63 * 0.75     # 0.387; swept 0.28 / 0.54 (0.54 = IBO's all-small-user figure)
VAT = 0.21                        # bills are quoted incl. 21% VAT
HH_BILL_2026 = 478.04             # SOURCED: Liander electricity network bill 2026, <=3x25A, incl. VAT (keuze.nl)
HH_RISE_2027 = 104.0              # SOURCED: Liander electricity +EUR 104/yr in 2027 (keuze.nl, ACM proposals 7 Oct 2026)

# ---------------------------------------------------------------- menu catalogue
DISCOUNTS = [0.0, 0.25, 0.45, 0.65]   # discounts only: what today's tariff code allows; 65% = ACM cap
DISCOUNTS_WITH_PREMIUMS = [-1.0, -0.5] + DISCOUNTS   # sensitivity: early slot priced above the standard fee
DEPOSITS = [0.0, 250_000.0, 500_000.0, 750_000.0, 1_000_000.0, 1_500_000.0]
STATUS_QUO_TDTR_DISCOUNT = 0.45   # WORKING proxy for today's time-bound transport right discount
MAX_TIERS = 3
GAMMA = 1.0                       # forfeited deposits go back into the tariff base
SPECULATIVE_P = 0.25
N_BINS = 20

REGISTER = [
    ("Firm HS network fee", f"EUR {TAU_FIRM:,.0f}/MW/yr", "DERIVED", "ACM TenneT tariffs 2026: 65.62 EUR/kW/yr + 12 x 7.77 EUR/kW/month x 0.90 weight"),
    ("Household electricity network bill", f"EUR {HH_BILL_2026}/yr incl. VAT", "SOURCED", "Liander 2026, <=3x25A (keuze.nl / Pure Energie)"),
    ("One year's bill rise", f"EUR {HH_RISE_2027}/yr", "SOURCED", "Liander 2027 electricity, ACM proposals 7 Oct 2026 (keuze.nl)"),
    ("Queue pool", f"{QUEUE_TOTAL_MW:,.0f} MW", "DERIVED", "DC share of NL demand queue (15 / 44.2 GW, Nieuwsuur Oct 2026; Netbeheer NL H1 2026) x TenneT 34.2 GW; swept 10.3 / 15 GW"),
    ("Calibration target (NL)", f"{NL_EXIT_SHARE:.3f} of demand MW not realistic", "SOURCED", "37 GW removed (Nov 2025, TenneT as reported by Solar Magazine 7 Nov 2025) / (37 + 35.0 GW left at end-2025, Netbeheer NL Stand van de Uitvoering H1 2026 p.17) = 0.514. Queue on 1 Sep 2025 was 38.0 GW (Netbeheer NL Sep 2025). Swept 0.493 (v2) / 0.562 (end-2024 base)"),
    ("Realistic-chance cut", f"build chance < {P_STAR}", "WORKING", "maps the clean-up to the model; swept 0.15 / 0.35"),
    ("AEP exit share (holdout test)", f"{AEP_EXIT_SHARE:.3f}", "SOURCED", "AEP Ohio: 13,022.7 MW studied -> 5,642 MW signed; now predicted, not fitted"),
    ("AEP commitment", "85% min charges x 8 yr, binding if never energized", "SOURCED", "AEP Ohio Schedule DCT sheets 223-1..8"),
    ("Flexibility cost by site kind", "Layer 2 output", "DERIVED", "rq2_stochastic_cvar_contracts.csv, 400h generator permit"),
    ("Data-centre capex", "EUR 10M/MW", "DERIVED", "KPMG 2026 ($6.7-8.5M construction); Pure DC Amsterdam EUR 12.8M/MW"),
    ("Margin spread over WACC", "3 / 4 / 5 % (colo / cloud / AI)", "WORKING", "swept x0.5, x1.5; cross-checked vs JLL powered-land EUR 2.26M/MW"),
    ("Reinforcement cost", f"EUR {REINF_CAPEX_EUR_MW/1e6:.2f}M/MW ({A_REINF/1e3:.0f}k/yr)", "DERIVED", "TenneT via Ecorys 2024 ~EUR 2M/MW all-in HV; FIEN26 p.21 TenneT onshore capex / peak growth, demand-driven part EUR 0.7-2.2M/MW; swept 0.75 / 2.5M"),
    ("Reinforcement lead time", f"{LEAD} yr", "SOURCED", "capacity map relief years 2034-36, MW-weighted, 20 Nov 2026; swept 8 / 10"),
    ("Planning rule", "reinforce for 100% of queued firm MW", "WORKING", "swept 50%"),
    ("Build-probability decay while waiting", f"{MU:.0%}/yr", "WORKING", f"Dutch cross-check: regional queue cancellations {DSO_CANCEL_HAZARD:.1%}/yr (H1 2026); swept 4% / 12%"),
    ("Deposit carry cost", f"{KAPPA:.0%}/yr", "WORKING", "bank guarantee fee; swept 1% / 3%"),
    ("Speculator flip value", f"EUR {FLIP:,.0f}/MW", "WORKING", "swept 50k / 300k"),
    ("Seriousness spread (Beta a+b)", f"{CONCENTRATION}", "WORKING", "not identified by one reform; swept 1 / 4 / 8"),
    ("Seriousness mean", "fitted", "CALIBRATED", "Beta CDF at the realistic-chance cut = Dutch clean-up share; AEP kept as holdout"),
    ("Site mix colo/cloud/AI", "25 / 35 / 40 %", "WORKING", "swept via margins"),
    ("Restricted headroom (<=438h / <=1314h)", f"{H_438:,.0f} / {H_1314:,.0f} MW", "SOURCED / DERIVED", "<=1314h: TenneT TDTR round Apr 2025 in the 7 congested areas (2.4 GW); <=438h: x NL load-duration ratio 11.1/19.9% (ENTSO-E 2025); swept x0.5 / x1.5"),
    ("Battery share of restricted headroom", f"{BATTERY_TAKE:.0%}", "SOURCED (press)", "~6 of 9.1 GW TDTR 2025 went to batteries; scenario: data centres get only the rest; swept 0-100%"),
    ("Household share of network cost change", f"{HH_SHARE:.0%} (+21% VAT)", "DERIVED", "0.82 (HS cost cascaded to DSOs: ACM 2027 proposal, FIEN26 p.47) x 0.63 (small users, IBO) x 0.75 (households in small users, GUESS); swept 28% / 54%"),
]
