"""D4 with plant-level ownership (Checkpoint 2, change 4).

The pro-rata test in src.t1_market_power used owner shares from the 2020 OPSD snapshot. Ownership has changed since
(RWE bought Magnum from Vattenfall in 2022, EP Netherlands bought Sloe, Rijnmond and MaasStroom). Here each Dutch gas
plant is listed with its current owner and the public source for that owner. Status 'confirmed' means the owner and
the capacity are stated on the owner's own website or press release. 'uncertain' means we only found a third-party
listing, or the plant's current operating state is not clear. Results are given with and without the uncertain plants.

Which plants are left uncontracted at T-4 depends on their bids, which are not public. Pay-as-clear accepts the
cheapest first, so the T-1 supply is the dearest part of the gas stack. We draw 2,000 random merit orders of the plants
(each plant one block, so lumpiness counts) and, for each draw of the data-centre model, read off how much of the
uncontracted MW each owner holds. Plant MW are scaled so the list adds up to the model's derated gas stack.
Bounds: 'pro-rata' (every owner holds its fleet share of the uncontracted MW) and 'largest owner on top'.

Run: python -m src.t1_ownership
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import procurement as pr
from src import procurement_review as rv

RESULTS = pr.RESULTS
RWE = "https://benelux.rwe.com/en/our-energy/gas"
# (plant, owner, MW installed, status, source)
PLANTS = [
    ("Claus C, Maasbracht", "RWE", 1304, "confirmed", "https://benelux.rwe.com/en/locations-and-projects/claus-power-plant/ (MW: Global Energy Monitor)"),
    ("Magnum, Eemshaven", "RWE", 1410, "confirmed", "https://www.rwe.com/en/press/rwe-ag/2022-06-02-rwe-acquires-1-4-gigawatt-power-plant-from-vattenfall/"),
    ("Moerdijk 1 and 2", "RWE", 774, "uncertain", RWE + " (MW: OPSD 2020, 348 + 426)"),
    ("Swentibold, Geleen", "RWE", 230, "confirmed", "https://benelux.rwe.com/en/locations-and-projects/swentibold-power-plant/"),
    ("Hemweg 9, Amsterdam", "Vattenfall", 440, "confirmed", "https://powerplants.vattenfall.com/hemweg-9"),
    ("Diemen 33 and 34", "Vattenfall", 684, "confirmed", "https://powerplants.vattenfall.com/diemen"),
    ("Velsen", "Vattenfall", 725, "confirmed", "https://powerplants.vattenfall.com/velsen"),
    ("Maxima, Lelystad", "Engie", 880, "uncertain", "https://www.gem.wiki/Maxima_power_station"),
    ("Eemscentrale EC3 to EC7", "Engie", 1798, "uncertain", "OPSD 2020 (5 units). Units mothballed since 2017 not confirmed"),
    ("Eemscentrale EC20", "Engie", 131, "uncertain", "https://www.gem.wiki/EEM_power_station"),
    ("Sloe, Vlissingen", "EP Netherlands", 870, "confirmed", "https://www.eppowereurope.cz/en/companies/ep-netherlands/"),
    ("Rijnmond, Rotterdam", "EP Netherlands", 800, "confirmed", "https://www.eppowereurope.cz/en/companies/ep-netherlands/"),
    ("MaasStroom, Rotterdam", "EP Netherlands", 426, "confirmed", "https://www.eppowereurope.cz/en/companies/ep-netherlands/"),
    ("Enecogen, Europoort (50/50 EP and Eneco)", "EP Netherlands", 910, "confirmed", "https://www.eneco.nl/en/about-us/what-we-do/sustainable-resources/other-projects/enecogen/"),
    ("Lage Weide and Merwedekanaal, Utrecht", "Eneco", 492, "uncertain", "https://openinframap.org/stats/area/Netherlands/plants?source=gas"),
    ("Leiden", "Uniper", 85, "confirmed", "https://www.uniper.energy/energy-sources-view-map"),
    ("Rotterdam Capelle", "Uniper", 264, "confirmed", "https://www.uniper.energy/energy-sources-view-map"),
    ("The Hague", "Uniper", 107, "confirmed", "https://www.uniper.energy/energy-sources-view-map"),
    ("Maasvlakte Leftbank", "Uniper", 70, "confirmed", "https://www.uniper.energy/energy-sources-view-map"),
    ("Elsta, Hoek", "Elsta (AES, Dow)", 460, "uncertain", "https://gem.wiki/Elsta_power_station"),
    ("Delesto, Farmsum", "Delesto (Nouryon)", 530, "uncertain", "https://openinframap.org/stats/area/Netherlands/plants?source=gas"),
    ("Small CHP units (Essent list, 2020)", "Other", 251, "uncertain", "OPSD 2020: Erica, Klazienaveen, Hengelo, Bergen op Zoom, Den Bosch"),
    ("Bergum CB10 and CB20", "Other", 144, "uncertain", "OPSD 2020, owner and status not confirmed"),
    ("Almere and Purmerend CHP", "Other", 184, "uncertain", "OPSD 2020, owner and status not confirmed"),
]


def plant_table(include_uncertain) -> pd.DataFrame:
    """include_uncertain: True (all plants), False (confirmed only) or 'no Engie' (all plants except the uncertain
    Engie units, so the range for Engie runs from all its listed plants to none)."""
    df = pd.DataFrame(PLANTS, columns=["plant", "owner", "mw", "status", "source"])
    if include_uncertain == "no Engie":
        return df[~((df.owner == "Engie") & (df.status == "uncertain"))].reset_index(drop=True)
    return df if include_uncertain else df[df.status == "confirmed"].reset_index(drop=True)


def owner_shares(include_uncertain, jv_split: bool = False) -> pd.Series:
    df = plant_table(include_uncertain).copy()
    if jv_split:   # Enecogen split 50/50 between EP Netherlands and Eneco
        i = df.index[df.plant.str.startswith("Enecogen")][0]
        half = df.loc[i].copy(); half["owner"], half["mw"] = "Eneco", half["mw"] / 2
        df.loc[i, "mw"] /= 2
        df = pd.concat([df, half.to_frame().T], ignore_index=True)
    s = df.groupby("owner").mw.sum().astype(float).sort_values(ascending=False)
    return s / s.sum()


def _depth_holdings(order_mw: np.ndarray, order_owner: np.ndarray, owners: list[str], depth: np.ndarray) -> np.ndarray:
    """MW each owner holds in the top `depth` GW of a stack listed dearest first. Returns (n_owners, n_depth)."""
    edges = np.r_[0.0, np.cumsum(order_mw)]
    out = np.zeros((len(owners), len(depth)))
    for j, o in enumerate(owners):
        own = np.where(order_owner == o, order_mw, 0.0)
        cum = np.r_[0.0, np.cumsum(own)]
        out[j] = np.interp(np.minimum(depth, edges[-1]), edges, cum)
    return out


def run(case: str, design: str, mothball: float, gaps: np.ndarray, include_uncertain, n_perm: int = 2000,
        seed: int = 20261202) -> dict:
    m = pr.Market(pricing=design)
    v = pr.target_volume(gaps, case, m)
    _, dec = rv.policies(case, gaps, m, mothball)
    r = rv.two_stage(dec["t4_target_opt"], v, m, True, mothball)
    s = pr.supply_curve(m)
    cum_end = float(s.cum_gw.iat[-1])
    gas_gw = float(s[s.block.str.startswith("Gas") | (s.block == "Retiring gas kept")].gw.sum())
    depth = np.maximum(cum_end - r["q4"], 0.0)          # uncontracted GW, before mothballing
    A = depth * (1 - mothball)
    y = r["y"]
    need = y > 1e-9
    pt = plant_table(include_uncertain)
    mw = pt.mw.to_numpy(float) / pt.mw.sum() * gas_gw      # GW derated, scaled to the model's gas stack
    own = pt.owner.to_numpy()
    owners = sorted(set(own))
    rng = np.random.default_rng(seed)
    dn = depth[need]
    piv_share, rsi_p10, sav = [], [], []
    p1 = np.where(y > 0, r["t1_cost"] / np.maximum(y, 1e-9), 0)
    loss = np.maximum(pr.net_cone(m) - p1, 0) * y          # extra cost if a pivotal draw clears at the T-1 cap
    for _ in range(n_perm):
        o = rng.permutation(len(mw))
        h = _depth_holdings(mw[o], own[o], owners, dn) * (1 - mothball)
        top = h.max(axis=0)
        a = A[need]
        piv = (a - top) < y[need] - 1e-9
        piv_share.append(piv.sum() / len(y))
        rsi_p10.append(np.percentile((a - top) / y[need], 10))
        sav.append(dec["saving"] - (loss[need] * piv).sum() / len(y))
    piv_share, rsi_p10, sav = np.array(piv_share), np.array(rsi_p10), np.array(sav)
    sh = owner_shares(include_uncertain)
    top_share = float(sh.iloc[0])
    # bounds
    a_pro = top_share * A
    a_worst = np.minimum(top_share * gas_gw * (1 - mothball), A)
    out = dict(case=case, design=design, mothball=mothball, include_uncertain=include_uncertain,
               plants=len(pt), largest_owner=sh.index[0], largest_owner_share=top_share,
               share_draws_t1_used=float(need.mean()), mean_t1_gw=float(y.mean()), mean_t1_supply_gw=float(A.mean()),
               pivotal_share_random_mean=float(piv_share.mean()), pivotal_share_random_p10=float(np.percentile(piv_share, 10)),
               pivotal_share_random_p90=float(np.percentile(piv_share, 90)),
               saving_random_mean=float(sav.mean()), saving_random_p10=float(np.percentile(sav, 10)),
               rsi_p10_random_median=float(np.median(rsi_p10)) if need.any() else np.nan)
    for lab, a in (("pro_rata", a_pro), ("worst", a_worst)):
        piv = need & (A - a < y - 1e-9)
        out[f"pivotal_share_{lab}"] = float(piv.mean())
        extra = np.where(piv, y * np.maximum(pr.net_cone(m) - p1, 0), 0)
        out[f"saving_pivotal_at_cap_{lab}"] = float(dec["saving"] - extra.mean())
    out["saving_cost_bids"] = dec["saving"]
    return out


def main() -> None:
    pd.set_option("display.width", 250)
    gaps = pr.load_gaps()
    pd.DataFrame(PLANTS, columns=["plant", "owner", "mw", "status", "source"]).to_csv(
        RESULTS / "v3_gas_plants_ownership.csv", index=False)
    sh = pd.DataFrame({"all plants": owner_shares(True), "confirmed only": owner_shares(False),
                       "uncertain Engie plants removed": owner_shares("no Engie"),
                       "all, Enecogen split": owner_shares(True, jv_split=True)})
    sh.to_csv(RESULTS / "v3_gas_owner_shares_plant.csv")
    print(sh.round(3).to_string())
    rows = [run(c, d, mb, gaps, inc) for c in pr.CASES for d in ("clear", "sloped") for mb in (0.0, pr.MOTHBALL, 0.6)
            for inc in (True, "no Engie", False)]
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "v3_t1_market_power_plant.csv", index=False)
    print(df.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
