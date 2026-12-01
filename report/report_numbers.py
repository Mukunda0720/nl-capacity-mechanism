"""Print the dashboard-default numbers the report quotes (sloped demand curve, 2,000 draws, as on the dashboard).

Run: python report/report_numbers.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dashboard_model as dm  # noqa: E402

pd.set_option("display.width", 220)
DESIGN = {"sloped": "Pay-as-clear, sloped demand (default)", "clear": "Pay-as-clear, stepped supply",
          "bid": [k for k, v in dm.DESIGNS.items() if v == "bid"][0]}
dc0 = dm.dc_twh(0)
rows = []
for case in ("coordinated", "only NL"):
    for d, design in DESIGN.items():
        for cap in dm.CAPS:
            for pol in dm.POLICIES:
                e = dm.policy_eval(case, pol, 0.0, 0.0, design, cap)
                rows.append(dict(case=case, design=d, cap=cap, policy=pol[:12], **e,
                                 hh_r3=dm.eur_household(e["cost"], "R3", dc0),
                                 hh_r2=dm.eur_household(e["cost"], "R2 combined", dc0),
                                 ph_r3=dm.eur_household(e["over"], "R3", dc0),
                                 ph_r2=dm.eur_household(e["over"], "R2 combined", dc0),
                                 pp_r3=dm.eur_household(e["price_part"], "R3", dc0)))
df = pd.DataFrame(rows)
print(df.drop(columns=["topup_share", "topup_needs_new_build"]).round(2).to_string())

print("\nshares", {r: {k: round(v, 4) for k, v in dm.shares(r, dc0).items()} for r in ("R3", "R2 combined", "R0 per kWh")})
base = df[(df.case == "coordinated") & (df.design == "sloped") & (df.cap == "No cap") & (df.policy.str.startswith("Buy"))]
for case in ("coordinated", "only NL"):
    c = float(df[(df.case == case) & (df.design == "sloped") & (df.cap == "No cap") & (df.policy.str.startswith("Buy"))].cost.iloc[0])
    print(f"\narchetypes {case} cost {c:.1f}")
    print(pd.DataFrame({r: {a: dm.eur_archetype(c, r, dc0, a) for a in dm.archetypes()}
                        for r in ("R3", "R2 combined", "R0 per kWh", "R2 NL single node")}).round(2).to_string())
print("\nMVZ-low saving (EUR M):", {(c, d): round(dm.mvz_low_saving(c, DESIGN[d], "No cap"), 1)
                                     for c in ("coordinated", "only NL") for d in ("sloped", "clear")})
pc = dm.over_forecast_curve("coordinated", dm.POLICIES[0], 0.0, DESIGN["sloped"], "No cap")
print(pc[["extra_mw", "cost", "over", "price_part"]].round(1).to_string())
