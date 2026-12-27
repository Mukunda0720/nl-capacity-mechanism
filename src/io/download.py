"""Download every public input into data/raw and record a SHA-256 checksum.

Run: python -m src.io.download            (skips files that already exist)
     python -m src.io.download --force    (downloads again)
     python -m src.io.download --large    (also fetches files over 1 GB, ask first)

Sources behind a bot check (elia.be, nltimes.nl) are not fetched by script.
Their numbers are taken from the public copies listed in DATA_SOURCES.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0 (research script; public data only)"}

TENNET = "https://tennet-drupal.s3.eu-central-1.amazonaws.com/default"
ERAA = "https://eepublicdownloads.blob.core.windows.net/public-cdn-container/clean-documents/sdc-documents/ERAA"
KNMI = "https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens"
CBS = "https://opendata.cbs.nl/ODataApi/odata"


@dataclass(frozen=True)
class Source:
    key: str
    url: str
    path: str          # relative to data/raw
    large: bool = False


SOURCES: list[Source] = [
    # TenneT MVZ 2026 and MLZ 2025
    Source("mvz2026_report", f"{TENNET}/2026-06/Rapport%20Monitor%20Voorzieningszekerheid%202026.pdf", "docs/mvz2026_report.pdf"),
    Source("mvz2026_datasets", f"{TENNET}/2026-06/MVZ2026-Datasets.zip", "mvz2026_datasets.zip"),
    Source("mvz2026_corrigendum", f"{TENNET}/2026-10/MVZ%202026%20corrigendum%20-%20final%20-%201.1_0.pdf", "docs/mvz2026_corrigendum.pdf"),
    Source("mvz2026_vs_eraa", f"{TENNET}/2026-10/Explanation%20of%20the%20differences%20between%20the%20MVZ%202026%20and%20ERAA%202025.pdf", "docs/mvz2026_vs_eraa2025_explanation.pdf"),
    Source("mvz2026_press", f"{TENNET}/2026-06/Persbericht%20Monitor%20Voorzieningszekerheid%202026.pdf", "docs/mvz2026_persbericht.pdf"),
    Source("mlz2025_report", f"{TENNET}/2025-05/20250515%20TenneT%20Monitor%20Leveringszekerheid%202025%20final.pdf", "docs/mlz2025_report.pdf"),
    # Government
    Source("kamerbrief_2026_06_19", "https://app.1848.nl/static/pdf/ce/e9/cee95b0393b9944f20ec263579ebe6db0f04ca17.pdf", "docs/kamerbrief_mvz_2026-06-19_mirror.pdf"),
    Source("kamervragen_ah1256869", "https://zoek.officielebekendmakingen.nl/ah-1256869.pdf", "docs/kamerbrief_mvz_2026-06-19_ah1256869.pdf"),
    Source("kamerbrief_2026_11_03", "https://www.tweedekamer.nl/downloads/document?id=2026D54980", "docs/kamerbrief_voortgang_capmech_2026-11-03_29023-753.docx"),
    Source("beslisnota_2026_10_19", "https://www.tweedekamer.nl/downloads/document?id=2026D54981", "docs/beslisnota_voortgang_capmech_2026-10-19.pdf"),
    Source("guidehouse_frontier_2026", "https://zoek.officielebekendmakingen.nl/blg-1234978.pdf", "docs/guidehouse_frontier_capmech_2026.pdf"),
    # Scenarios
    Source("nbnl_vvt_2025", "https://www.netbeheernederland.nl/sites/default/files/2026-04/netbeheer_nederland_scenarios_editie_2025_-_verkenning_vertraagde_transitie.pdf", "docs/vvt_netbeheer_2025.pdf"),
    # Data centres
    Source("nbnl_gotork_550mw", "https://www.acm.nl/system/files/documents/codewijzigingsvoorstel-uitbreiding-gotork-transmissiesysteembeheerder.pdf", "docs/nbnl_gotork_BR-2026-2283.pdf"),
    Source("ember_grids_dc_2025", "https://ember-energy.org/app/uploads/2025/06/Grids-for-data-centres-in-Europe.pdf", "docs/ember_grids_for_data_centres_2025.pdf"),
    Source("cbs_dc_news_2026_47", "https://www.cbs.nl/en-gb/news/2026/47/data-centres-consume-5-percent-of-the-netherlands-electricity", "web/cbs_datacentres_2026-47.html"),
    Source("dc_queue_15gw_secondary", "https://www.gadgetreview.com/?p=420565", "web/gadgetreview_420565.html"),
    Source("gb_pte_ecr_2026", "https://assets.publishing.service.gov.uk/media/6a5e1a5013cf36b2315a5e6e/panel-of-technical-experts-report-on-the-NESO-electricity-capacity-report-2026.pdf", "docs/gb_pte_report_ecr_2026.pdf"),
    # Household tariffs
    Source("berenschot_tdt_2026", "https://www.tweedekamer.nl/downloads/document?id=2026D43639", "docs/berenschot_tdt_households_2026.pdf"),
    Source("kabinetsreactie_tdt_2026", "https://www.eerstekamer.nl/brief_in/20260915/kabinetsreactie_ontwikkeling/f=/vn0za1ufw3uv.pdf", "docs/kabinetsreactie_tdt_2026-09-15.pdf"),
    Source("acm_tdt_windows_2026_07", "https://www.acm.nl/system/files/documents/wijzigingsopdracht-voorstel-volume-en-tijdsafhankelijke-tarieven-voor-kleine-aansluitingen_0.pdf", "docs/acm_tdt_small_wijzigingsopdracht.pdf"),
    Source("nbnl_tdt_bijlage5", "https://www.acm.nl/system/files/documents/nazending-bijlage-5-codewijzigingsvoorstel-volume-en-tijdsafhankelijke-transporttarieven-voor-kleinverbruikers.pdf", "docs/acm_tdt_small_nazending_bijlage5.pdf"),
    # Belgian CRM (public copies; elia.be itself blocks scripts)
    Source("elia_crm_slides_2025_11", "https://cdn.nimbu.io/s/uo3nd3c/assets/1763022845980/3_elia_crm.pdf", "docs/elia_crm_cogen_slides_2025-11.pdf"),
    Source("flexcity_crm_2026_05", "https://cdn.nimbu.io/s/uo3nd3c/assets/1779350442478/20260521-crm-flexcity-cogen-vlaanderen.pdf", "docs/flexcity_crm_cogen_2026-05.pdf"),
    # ERAA 2025
    Source("eraa2025_note", f"{ERAA}/ERAA_2025_ExplanatoryNoteOnDataRelease.pdf", "docs/eraa2025_explanatory_note_data.pdf"),
    Source("acer_eraa2025_annex_ib", "https://www.acer.europa.eu/sites/default/files/documents/Individual%20Decisions_annex/ACER-Decision-06-2026-ERAA-2025-Annex-Ib-Input-data-assumptions.pdf", "docs/acer_eraa2025_annex_ib_inputs.pdf"),
    Source("eraa2025_common", f"{ERAA}/ERAA_2025_CommonData.zip", "eraa2025/ERAA_2025_CommonData.zip"),
    Source("eraa2025_other", f"{ERAA}/ERAA_2025_OtherData.zip", "eraa2025/ERAA_2025_OtherData.zip"),
    Source("eraa2025_econ", f"{ERAA}/ERAA_2025_EconomicTechnicalInvestmentParameters.zip", "eraa2025/ERAA_2025_EconomicTechnicalInvestmentParameters.zip"),
    Source("eraa2025_dashboard", f"{ERAA}/ERAA_2025_Dashboard_RawData.zip", "eraa2025/ERAA_2025_Dashboard_RawData.zip"),
    Source("eraa2025_ntc", f"{ERAA}/ERAA_2025_NTCs.zip", "eraa2025/ERAA_2025_NTCs.zip"),
    Source("eraa2025_demand", f"{ERAA}/ERAA_2025_DemandData.zip", "eraa2025/ERAA_2025_DemandData.zip"),
    Source("eraa2025_pecd_res", f"{ERAA}/ERAA_2025_PECDRES.zip", "eraa2025/ERAA_2025_PECDRES.zip", large=True),
    # Weather and profiles
    Source("knmi_260_2011_2020", f"{KNMI}/uurgeg_260_2011-2020.zip", "knmi/uurgeg_260_2011-2020.zip"),
    Source("knmi_260_2021_2030", f"{KNMI}/uurgeg_260_2021-2030.zip", "knmi/uurgeg_260_2021-2030.zip"),
    Source("mffbas_profiles_2026", "https://energiedatawijzer.nl/app/uploads/Documenten/Profielen/Profielen/Profielen-elektriciteit-2026-v1.01.zip", "profiles/Profielen-elektriciteit-2026-v1.01.zip"),
    Source("mffbas_profiles_2025", "https://energiedatawijzer.nl/app/uploads/Documenten/Profielen/Profielen/Profielen-elektriciteit-2025-v1.00-incl.-verslag.zip", "profiles/Profielen-elektriciteit-2025-v1.00-incl.-verslag.zip"),
    # CBS StatLine
    Source("cbs_86290NED_households",
           f"{CBS}/86290NED/TypedDataSet?$filter=startswith(RegioS,'NL01')%20and%20LeeftijdReferentiepersoon%20eq%20'10000'"
           "%20and%20Huishoudenssamenstelling%20eq%20'T001139'%20and%20Kindertal%20eq%20'T001501'",
           "cbs/cbs_86290NED_NL_total.json"),
    Source("cbs_83989NED_electricity",
           f"{CBS}/83989NED/TypedDataSet?$filter=startswith(Energiedragers,'E006607')%20and%20(Perioden%20eq%20'2024JJ00'%20or%20Perioden%20eq%20'2025JJ00')"
           "&$select=Sectoren,Perioden,FinaalEnergieverbruik_19,EigenVerbruik_17,VerliezenBijDistributie_18,TotaalVerbruik_7",
           "cbs/cbs_83989NED_electricity_2024_2025.json"),
]


def sha256(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(src: Source, force: bool = False) -> Path:
    """Download one source unless it already exists."""
    out = RAW / src.path
    if out.exists() and not force:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(src.url, headers=UA, stream=True, timeout=600) as r:
        r.raise_for_status()
        with out.open("wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--large", action="store_true", help="include files over 1 GB")
    args = ap.parse_args()
    sums = {}
    for s in SOURCES:
        if s.large and not args.large:
            print(f"skip (large, use --large): {s.key}")
            continue
        try:
            p = fetch(s, args.force)
            sums[s.key] = {"path": s.path, "url": s.url, "bytes": p.stat().st_size, "sha256": sha256(p)}
            print(f"ok   {s.key:28s} {p.stat().st_size/1e6:8.1f} MB")
        except Exception as e:  # keep going, report at the end
            print(f"FAIL {s.key}: {e}")
    (RAW / "checksums.json").write_text(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()
