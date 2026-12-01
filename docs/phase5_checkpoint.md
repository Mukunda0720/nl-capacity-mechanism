# Phase 5 checkpoint: dashboard, README, deployment prep

Date: 1 December 2026. Tests: 40 pass. Dashboard runs locally with `streamlit run app/streamlit_app.py`.
Screenshots of each tab are in `docs/screenshots/`.

## Decisions applied

- Coordinated case is primary. Only NL is shown as the upper bound.
- Pay-as-clear with the sloped demand curve is the default. Stepped supply, pay-as-bid and the existing-unit cap are
  switchable.
- Households pay under R3 tariff windows, large users under R2 combined. R2 combined is shown next to it. The gap is
  5.6 points of cost (26.9% against 32.5%), and it moves almost entirely to other small users.
- Volume policies "Buy for MVZ high" and "MVZ high system, MVZ low data-centre path" are shown side by side. Both
  meet the 4-hour standard by construction (top-up to each draw's need). The unconstrained cost-minimising rule
  appears only in the procurement tab, with a warning.
- Connections have no central value. The phantom cost is shown for 0 to 1,000 MW of extra load, with X and its range.

## The two checks

- **Data centres versus ICT.** I found no public split of the Netbeheer Nederland "Datacenters & ICT" category in
  the scenario report or its data. X is shown as a range: P50 about 160 MW (25% ICT) to 490 MW (0% ICT).
- **Bootstrap.** Over 10,000 resamples of the 36 weather years, the home battery beats smart EV charging in
  99.98% of resamples under R2 combined (25 of 36 single years). Under the NL single node it is 0%. This is shown
  in the who-pays tab.

## One result that needs your view

Under the default sloped demand curve, sizing on the MVZ low data-centre path cuts the coordinated cost only from
EUR 540 M to 522 M. The 532 M to 343 M cut holds only with vertical demand (stepped supply). The sloped curve keeps
buying closing gas, bid at 34.8 kEUR/MW, beyond the target, so a lower target barely changes the price. The
dashboard shows both and says so in the caveat under finding 2. If you prefer finding 2 to lead with the sloped
figure, that is a one-line change.

## Other changes

- The app moved to `app/streamlit_app.py`, as the study layout asks. Charts are now Plotly with units on every axis
  and a source caption under each.
- `src/procurement.py` falls back to the saved supply curve when the MVZ extracts are missing, so the dashboard runs
  from a fresh clone. The fallback matches the full curve exactly.
- `DATA_SOURCES.md` has a new "Rebuild the data" section with the licence decision per dataset.

## Licences and deployment

Not committed: raw downloads, `data/raw/web/`, copied article text, the MVZ and Elia extracts (no clear reuse
licence), ElaadNL exports and the reused headroom files. Committed: code, `results/`, CBS extracts (CC BY 4.0) and
the ACM tariff windows.

**Caveat on git history.** The MVZ, Elia, ElaadNL and reused files are untracked now, but they are still in earlier
commits (4260604 to b1ad725). A public repo should start from clean history, for example one fresh commit of the
current tree. Nothing has been pushed. Creating the public GitHub repo and the Streamlit Community Cloud app waits
for your go-ahead.
