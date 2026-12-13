# data.py
"""Fetch published datasets from Electrospinning-Data.org.

Training on your own CSV needs none of this and works offline. These utilities add an
optional route to published data: download a full release or a filtered subset (by
polymer or publication DOI) of a pinned dataset release, save it as CSV, and record where
it came from. Downloads go through the official client of the platform's public API
(``pip install "cogni-e-spinid[data]"``).
"""

import hashlib
import json
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

import pandas as pd

PLATFORM_URL = "https://electrospinning-data.org"
API_URL = "https://api.electrospinning-data.org/public/dataset"

#: Platform column (Runs table, fixed units) -> name used by the bundled training data.
TRAINING_COLUMNS = {
    "concentration": "concentration",            # value; unit in `concentration_unit`
    "tip_collector_distance_cm": "distance",     # cm
    "voltage_kV": "voltage",                     # kV
    "flow_rate_mL_h": "flow_rate",               # mL/h
    "fiber_diameter_nm": "diameter",             # nm, the usual target
}


def _client(client=None):
    if client is not None:
        return client
    try:
        from electrospinning_data_client import Client
    except ImportError as exc:  # pragma: no cover - exercised only without the extra
        raise ImportError(
            "Fetching from Electrospinning-Data.org needs the official client: "
            'pip install "cogni-e-spinid[data]"'
        ) from exc
    return Client()


def _client_version():
    try:
        return metadata.version("electrospinning-data-client")
    except metadata.PackageNotFoundError:
        return None


def list_releases(client=None):
    """
    Published dataset releases, newest first.

    Returns
    -------
    pandas.DataFrame
        One row per release: ``version``, ``doi``, ``records``, ``created``, ``license``.
    """
    rows = [
        {"version": v.version_identifier, "doi": v.doi, "records": v.record_count,
         "created": v.created_at, "license": v.license}
        for v in _client(client).versions()
    ]
    return pd.DataFrame(rows).sort_values("created", ascending=False, ignore_index=True)


def resolve_release(release="latest", client=None):
    """
    Return the release record (a dict as in :func:`list_releases`) for ``release``.

    ``release`` is ``"latest"`` (the newest numbered release), a version identifier such
    as ``"v5"``, or a release DOI such as ``"10.5281/zenodo.25019659"``.
    """
    releases = list_releases(client)
    if releases.empty:
        raise LookupError("the platform reports no dataset releases")
    if release == "latest":
        return releases.iloc[0].to_dict()
    key = str(release).strip().lower().removeprefix("https://doi.org/")
    match = releases[(releases["version"].str.lower() == key) | (releases["doi"].fillna("").str.lower() == key)]
    if match.empty:
        known = ", ".join(f"{r.version} ({r.doi})" for r in releases.itertuples())
        raise LookupError(f"unknown release '{release}'; available: {known}")
    return match.iloc[0].to_dict()


def fetch(out, *, release="latest", polymer=None, doi=None, client=None):
    """
    Download a release, or a filtered subset of it, and save it as CSV with its provenance.

    Parameters
    ----------
    out : str or Path
        Destination CSV. The source record is written next to it as ``<out>.source.json``.
    release : str
        ``"latest"``, a version identifier (``"v5"``) or a release DOI. ``"latest"`` is
        resolved to a numbered release before downloading, and that release is recorded,
        so the download can be repeated exactly.
    polymer : str, optional
        Keep records whose polymer name contains this text (case-insensitive, as in the
        platform API).
    doi : str, optional
        Keep records from the publication with this DOI.
    client : object, optional
        An ``electrospinning_data_client.Client``; created automatically if omitted.

    Returns
    -------
    pandas.DataFrame
        The downloaded table (the platform's Runs table: one row per run, units in the
        column names, concentration unit in ``concentration_unit``).
    """
    client = _client(client)
    rel = resolve_release(release, client)
    filters = {k: v for k, v in {"polymer": polymer, "doi": doi}.items() if v}
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    client.export_file(str(out), export_format="csv", version=rel["version"], filters=filters or None)
    df = pd.read_csv(out, encoding="utf-8-sig")
    if not filters and len(df) != rel["records"]:
        raise RuntimeError(f"downloaded {len(df)} rows, but release {rel['version']} has {rel['records']}")
    if filters and df.empty:
        raise LookupError(f"no records in release {rel['version']} match {filters}")
    source = {
        "source": PLATFORM_URL,
        "api": API_URL,
        "client": {"name": "electrospinning-data-client", "version": _client_version()},
        "release": {"version": rel["version"], "doi": rel["doi"], "records": int(rel["records"]),
                    "created": rel["created"], "license": rel["license"]},
        "requested_release": release,
        "filters": filters,
        "rows": int(len(df)),
        "publications": sorted(df["doi"].dropna().astype(str).unique().tolist()) if "doi" in df else [],
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }
    Path(f"{out}.source.json").write_text(json.dumps(source, indent=2) + "\n")
    return df


def training_table(df, columns=None, concentration_unit="wt%"):
    """
    Reduce a fetched table to the columns used for training, in the bundled data format.

    Rows whose concentration is reported in another unit, or that miss any selected value,
    are dropped; ``df.attrs["dropped"]`` records how many and why.

    Parameters
    ----------
    df : pandas.DataFrame
        Table returned by :func:`fetch` (or read from its CSV).
    columns : dict, optional
        Platform column -> output name; default :data:`TRAINING_COLUMNS`.
    concentration_unit : str or None
        Keep only rows with this concentration unit; None keeps all units.
    """
    columns = dict(columns or TRAINING_COLUMNS)
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise KeyError(f"columns not in the table: {missing}")
    table = df
    dropped = {}
    if concentration_unit and "concentration" in columns and "concentration_unit" in df.columns:
        keep = df["concentration_unit"] == concentration_unit
        dropped["other_concentration_unit"] = int((~keep).sum())
        table = table[keep]
    table = table[list(columns)].rename(columns=columns)
    complete = table.notna().all(axis=1)
    dropped["incomplete"] = int((~complete).sum())
    table = table[complete].reset_index(drop=True)
    table.attrs["dropped"] = dropped
    return table
