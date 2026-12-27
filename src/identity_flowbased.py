"""D1. The 1:1 identity under NTC and flow-based (PTDF) market coupling: a toy three-zone check.

Claim. In any hour, case A (1 MW less flat Dutch load) and case B (1 MW more perfectly firm Dutch capacity) give the
same zonal net positions, the same flows on every critical branch and the same unserved energy in every zone.

Why. Coupling constraints act only on zonal net positions p_z = g_z - (l_z - u_z) - s_z (generation, load, unserved
load, free disposal). In B the firm unit adds delta to g_NL. Map any dispatch of A to B by running the firm unit at
delta: p_NL is unchanged, so flows (PTDF x p, or the NTC exchanges) and unserved energy are unchanged. Map any
dispatch of B back to A by moving the firm unit's output to a cut in NL load, using free disposal if the unit runs
below delta. The two feasible sets of (p, u) are therefore the same, so the optimum is the same. Limits: the load must
be flat (delta in every hour that matters) and the capacity perfectly firm (delta in every hour, no outages).
Derating real capacity to its firm equivalent is a separate step, done in src.procurement.

Model per hour: minimise sum_z VoLL_z u_z + sum_units c_k g_k + eps sum_z s_z, with
  0 <= g_k <= available_k (random outages),  0 <= u_z <= l_z,  s_z >= 0,  sum_z p_z = 0,
  flow-based: -RAM <= PTDF p <= RAM,   or  NTC: p = sum of exchanges, |e_ij| <= NTC_ij.
VoLL and unit costs differ slightly across zones and units so that the optimum is unique.

Run: python -m src.identity_flowbased
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linprog

ZONES = ("NL", "BE", "DE")
PTDF = np.array([[0.6, -0.2, -0.4],     # NL-BE
                 [0.4, 0.2, -0.6],      # NL-DE
                 [-0.1, 0.5, -0.4],     # BE-DE
                 [0.3, 0.4, -0.7]])     # an internal DE branch loaded by transits
RAM = np.array([3.0, 4.0, 2.5, 3.5])    # GW
NTC = {("NL", "BE"): 2.4, ("NL", "DE"): 4.0, ("BE", "DE"): 1.5}
UNITS = {"NL": 12, "BE": 8, "DE": 30}   # units per zone, 1 GW each before outages
FOR = 0.08                              # forced outage rate per unit
VOLL = 68.887                           # kEUR/MWh, scaled; only the ordering matters


def _solve(load: np.ndarray, avail: list[np.ndarray], domain: str, firm_nl: float) -> dict:
    """One hour. Variables: g (all units, plus the NL firm unit), u (3), s (3), and for NTC the exchanges."""
    nz = len(ZONES)
    unit_zone = np.concatenate([[z] * len(a) for z, a in enumerate(avail)] + [[0]])     # last = NL firm unit
    ub_g = np.concatenate(avail + [np.array([firm_nl])])
    c_g = np.concatenate([0.010 + 0.001 * np.arange(len(a)) + 0.0003 * z for z, a in enumerate(avail)] + [[0.0]])
    ng = len(ub_g)
    pairs = list(NTC)
    ne = 2 * len(pairs) if domain == "ntc" else 0      # exchanges split into + and - parts
    n = ng + 2 * nz + ne
    c = np.concatenate([c_g, VOLL * (1 + 0.001 * np.arange(nz)), 1e-6 * (1 + np.arange(nz)), 1e-5 * (1 + np.arange(ne))])
    # net position rows: p_z = sum g_z - load_z + u_z - s_z
    P = np.zeros((nz, n))
    for k, z in enumerate(unit_zone):
        P[z, k] = 1.0
    P[np.arange(nz), ng + np.arange(nz)] = 1.0
    P[np.arange(nz), ng + nz + np.arange(nz)] = -1.0
    bounds = [(0, b) for b in ub_g] + [(0, l) for l in load] + [(0, None)] * nz
    if domain == "fb":
        A_eq, b_eq = P.sum(axis=0, keepdims=True), np.array([load.sum()])
        F = PTDF @ P
        A_ub = np.vstack([F, -F])
        b_ub = np.concatenate([RAM + PTDF @ load, RAM - PTDF @ load])
    else:
        E = np.zeros((nz, n))
        for j, (a, b) in enumerate(pairs):
            for sign, col in ((1.0, ng + 2 * nz + 2 * j), (-1.0, ng + 2 * nz + 2 * j + 1)):
                E[ZONES.index(a), col] = sign
                E[ZONES.index(b), col] = -sign
        A_eq, b_eq = P - E, load.copy()
        A_ub, b_ub = None, None
        bounds += [(0, NTC[p]) for p in pairs for _ in (0, 1)]
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    assert r.status == 0, r.message
    x = r.x
    p = P @ x - load
    flows = PTDF @ p if domain == "fb" else x[ng + 2 * nz::2] - x[ng + 2 * nz + 1::2]
    return dict(p=p, flows=flows, u=x[ng:ng + nz])


def run(n_hours: int = 2000, delta: float = 0.5, seed: int = 20261201) -> pd.DataFrame:
    """Hourly comparison of A (NL load - delta) and B (NL firm capacity + delta), both domains."""
    rng = np.random.default_rng(seed)
    rows = []
    for h in range(n_hours):
        avail = [(rng.uniform(size=UNITS[z]) > FOR).astype(float) for z in ZONES]
        load = np.array([rng.uniform(9, 14), rng.uniform(6, 10), rng.uniform(24, 32)])
        up_c = float(rng.uniform() > FOR)
        for dom in ("fb", "ntc"):
            a = _solve(load - np.array([delta, 0, 0]), avail, dom, 0.0)
            b = _solve(load, avail, dom, delta)
            c = _solve(load, avail, dom, delta * up_c)          # limit check: the same MW, not perfectly firm
            rows.append(dict(hour=h, domain=dom, eens_a=a["u"].sum(), eens_b=b["u"].sum(), eens_c_not_firm=c["u"].sum(),
                             max_abs_diff_p=float(np.abs(a["p"] - b["p"]).max()),
                             max_abs_diff_flow=float(np.abs(a["flows"] - b["flows"]).max()),
                             max_abs_diff_u=float(np.abs(a["u"] - b["u"]).max())))
    return pd.DataFrame(rows)


def main() -> None:
    from src.procurement import RESULTS
    df = run()
    s = df.groupby("domain").agg(hours=("hour", "count"), hours_with_shortage=("eens_a", lambda x: int((x > 1e-9).sum())),
                                 eens_a=("eens_a", "sum"), eens_b=("eens_b", "sum"),
                                 eens_c_not_firm=("eens_c_not_firm", "sum"),
                                 max_diff_p=("max_abs_diff_p", "max"), max_diff_flow=("max_abs_diff_flow", "max"),
                                 max_diff_u=("max_abs_diff_u", "max")).reset_index()
    s.to_csv(RESULTS / "v3_identity_flowbased.csv", index=False)
    print(s.to_string(index=False))


if __name__ == "__main__":
    main()
