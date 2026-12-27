"""D3. How general is the price result? Monte Carlo over the supply-curve working assumptions, and a step rule.

Monte Carlo (Table A.2 working assumptions, drawn independently per market draw):
  r_exist       share of fixed cost existing gas and DSR earn in the energy market     U(0.25, 0.75)
  r_ret         same, for units the MVZ expects to close                               U(0.00, 0.50)
  ret_available share of the 3.4 GW closing gas that a contract can keep               U(0.00, 1.00)
  rent_new      share of new-OCGT gross CONE earned in the energy market               U(0.00, 0.40)
  derate_source MVZ in-shortage contributions or Elia-style                              50 / 50
Each market draw is run on all 10,000 demand draws, both cases, stepped and sloped pricing.

Step rule. With pay-as-clear, the over-forecast cost per demand draw splits exactly into
  volume part = dq x p_i         (extra MW at the price the true need would clear)
  price part  = q_H x (p_H - p_i) (every MW bought pays the higher price)
so price share = s / (s + f), with s = (p_H - p_i) / p_i the relative price step the forecast error crosses and
f = dq / q_H the share of the bought volume that is extra (1 - f is inframarginal). On a flat part of the curve s = 0
and the over-forecast costs only its own MW. Crossing a step makes s large and the price part dominates.
We test the rule on the market draws with S = E[p_H - p_i] / E[p_i] and F = E[dq] / q_H.

Run: python -m src.price_rule
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import procurement as pr
from src import procurement_review as _rv  # noqa: F401  (caches the supply curve per Market)

RESULTS = pr.RESULTS
N_MARKETS = 300


def draw_markets(n: int = N_MARKETS, seed: int = 20261202) -> list[dict]:
    rng = np.random.default_rng(seed)
    return [dict(r_exist=float(rng.uniform(0.25, 0.75)), r_ret=float(rng.uniform(0.0, 0.5)),
                 ret_available=float(rng.uniform(0.0, 1.0)), rent_new=float(rng.uniform(0.0, 0.4)),
                 derate_source=str(rng.choice(["mvz", "elia"]))) for _ in range(n)]


def one(gaps: np.ndarray, case: str, m: pr.Market) -> dict:
    df = pr.cost_split(gaps, case, m)
    over = (df.cost_h - df.cost_i)
    dq = df.q_h - df.q_i
    S = float((df.p_h - df.p_i).mean() / df.p_i.mean())
    F = float(dq.mean() / df.q_h.iat[0])
    ps = float(df.price_part.mean() / over.mean()) if over.mean() > 1e-9 else np.nan
    return dict(cost_h=float(df.cost_h.iat[0]), over_mean=float(over.mean()), over_p10=float(over.quantile(.1)),
                over_p90=float(over.quantile(.9)), volume_part=float(df.volume_part.mean()),
                price_part=float(df.price_part.mean()), price_share=ps, S=S, F=F,
                rule=S / (S + F) if S + F > 0 else np.nan,
                share_draws_crossing=float((df.marginal_i != df.marginal_h).mean()))


def monte_carlo(gaps: np.ndarray) -> pd.DataFrame:
    rows = []
    for i, kw in enumerate(draw_markets()):
        for design in ("clear", "sloped"):
            m = pr.Market(pricing=design, **kw)
            for case in pr.CASES:
                rows.append(dict(market=i, design=design, case=case, **kw, **one(gaps, case, m)))
    return pd.DataFrame(rows)


def summary(mc: pd.DataFrame) -> pd.DataFrame:
    g = mc.groupby(["case", "design"])
    q = lambda c, p: g[c].quantile(p)
    out = pd.DataFrame({"cost_h_p10": q("cost_h", .1), "cost_h_p50": q("cost_h", .5), "cost_h_p90": q("cost_h", .9),
                        "over_p10": q("over_mean", .1), "over_p50": q("over_mean", .5), "over_p90": q("over_mean", .9),
                        "price_share_p10": q("price_share", .1), "price_share_p50": q("price_share", .5),
                        "price_share_p90": q("price_share", .9),
                        "share_markets_price_share_above_half": g.price_share.apply(lambda x: float((x > .5).mean())),
                        "rule_mae": g.apply(lambda d: float((d.rule - d.price_share).abs().mean())),
                        "rule_max_err": g.apply(lambda d: float((d.rule - d.price_share).abs().max()))})
    return out.reset_index()


def figure(mc: pd.DataFrame, path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s = np.linspace(0, 1.2, 200)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for f, ls in ((0.02, ":"), (0.05, "--"), (0.10, "-"), (0.25, "-.")):
        ax.plot(s, s / (s + f), color="#555555", ls=ls, lw=1.2, label=f"rule, extra MW = {f:.0%} of volume")
    for (case, design), d in mc.groupby(["case", "design"]):
        ax.scatter(d.S, d.price_share, s=9, alpha=.55,
                   color={"coordinated": "#2a78b5", "only NL": "#d1612a"}[case],
                   marker={"clear": "o", "sloped": "^"}[design], label=f"{case}, {'stepped' if design == 'clear' else 'sloped'}")
    ax.set_xlabel("Relative price step crossed by the forecast error, s = (p_H - p_i) / p_i")
    ax.set_ylabel("Price share of the over-forecast cost")
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlim(-0.02, 1.2)
    ax.grid(alpha=.25)
    ax.legend(fontsize=7, loc="lower right", ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main() -> None:
    gaps = pr.load_gaps()
    mc = monte_carlo(gaps)
    mc.to_csv(RESULTS / "v3_price_rule_mc.csv", index=False)
    sm = summary(mc)
    sm.to_csv(RESULTS / "v3_price_rule_summary.csv", index=False)
    figure(mc, RESULTS / "figures" / "v3_price_step_rule.png")
    pd.set_option("display.width", 250)
    print(sm.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
