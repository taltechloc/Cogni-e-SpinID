"""PVA reproduction data: fetch an Electrospinning-Data.org release and extract the Ziabari et al. (2010) subset.

The general download (any release, optionally filtered) is `cogniespinid fetch` /
`cogniespinid.data.fetch`; this script only adds the study-specific extraction and checks
used to reproduce the PVA results. It needs the data extra: pip install -e ".[data]".

Usage:
    python scripts/fetch_esd_data.py [--out data] [--release v5]

Outputs (in --out):
    esd_<version>_full.csv              full platform release (Runs table), as downloaded
    esd_<version>_full.csv.source.json  source record: release, DOI, licence, retrieval time, checksum
    ziabari2010_pva_full.csv            the 96 Ziabari records, all non-empty columns
    ziabari2010_pva.csv                 model-ready table: concentration, distance, voltage, flow_rate, diameter
    esd_download_metadata.json          release, DOI, licence, download time, SHA-256 checksums

Source: Ziabari, Mottaghitalab & Haghi, Korean J. Chem. Eng. 27(1), 340-354 (2010),
doi:10.1007/s11814-009-0309-1. Dataset licence: CC BY 4.0 (electrospinning-data.org).
"""

import argparse
import hashlib
import json
from pathlib import Path

from cogniespinid.data import fetch, resolve_release, training_table

ZIABARI_DOI = "10.1007/s11814-009-0309-1"
EXPECTED_ROWS = 96
RELEASE = "v5"  # release used in the published analyses


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="data", type=Path)
    ap.add_argument("--release", default=RELEASE, help=f"'latest', a version or a release DOI (default: {RELEASE})")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    tag = resolve_release(args.release)["version"]
    full_path = args.out / f"esd_{tag}_full.csv"
    df = fetch(full_path, release=tag)
    source = json.loads(Path(f"{full_path}.source.json").read_text())
    rel = source["release"]
    print(f"Release {rel['version']}, {len(df)} records, DOI {rel['doi']}")

    z = df[df["doi"].astype(str).str.strip().str.lower() == ZIABARI_DOI].dropna(axis=1, how="all")
    if len(z) != EXPECTED_ROWS:
        raise SystemExit(f"Expected {EXPECTED_ROWS} Ziabari records, found {len(z)}")
    units = z["concentration_unit"].unique().tolist()
    if units != ["wt%"]:
        raise SystemExit(f"Unexpected concentration units: {units}")

    z_full_path = args.out / "ziabari2010_pva_full.csv"
    z.to_csv(z_full_path, index=False)

    model = training_table(z)
    if len(model) != EXPECTED_ROWS:
        raise SystemExit(f"Missing values in model columns: {model.attrs['dropped']}")
    model_path = args.out / "ziabari2010_pva.csv"
    model.to_csv(model_path, index=False)

    meta = {
        "source": source["source"],
        "version": rel["version"],
        "version_created": rel["created"],
        "dataset_doi": rel["doi"],
        "license": rel["license"],
        "record_count": rel["records"],
        "downloaded_utc": source["retrieved_utc"],
        "filter": {"doi": ZIABARI_DOI, "rows": len(z)},
        "sha256": {p.name: sha256(p) for p in (full_path, z_full_path, model_path)},
    }
    (args.out / "esd_download_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Wrote {full_path.name}, {z_full_path.name} ({len(z)} rows), {model_path.name}")


if __name__ == "__main__":
    main()
