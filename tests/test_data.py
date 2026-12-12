"""Tests for the Electrospinning-Data.org fetch utilities, with a stand-in for the platform client."""

import json
from types import SimpleNamespace

import pandas as pd
import pytest

from cogniespinid.data import fetch, list_releases, resolve_release, training_table

RUNS = pd.DataFrame({
    "record_id": [1, 2, 3, 4],
    "doi": ["10.1/a", "10.1/a", "10.1/b", "10.1/b"],
    "polymers": ["PVA", "PVA", "PAN", "PAN"],
    "concentration": [8.0, 10.0, 12.0, 0.1],
    "concentration_unit": ["wt%", "wt%", "wt%", "g/mL"],
    "tip_collector_distance_cm": [10.0, 15.0, 20.0, 15.0],
    "voltage_kV": [15.0, 20.0, None, 18.0],
    "flow_rate_mL_h": [0.2, 0.3, 0.4, 1.0],
    "fiber_diameter_nm": [230.0, 260.0, 300.0, 400.0],
})


class FakeClient:
    def __init__(self):
        self.calls = []

    def versions(self):
        return [
            SimpleNamespace(version_identifier="v1", doi="10.5281/zenodo.1", record_count=2,
                            created_at="2025-01-01T00:00:00", license="CC BY 4.0"),
            SimpleNamespace(version_identifier="v2", doi="10.5281/zenodo.2", record_count=4,
                            created_at="2026-01-01T00:00:00", license="CC BY 4.0"),
        ]

    def export_file(self, output_path, export_format, version, filters):
        self.calls.append({"format": export_format, "version": version, "filters": filters})
        df = RUNS
        for key, col in (("doi", "doi"), ("polymer", "polymers")):
            if filters and key in filters:
                df = df[df[col].str.lower().str.contains(filters[key].lower(), regex=False)]
        df.to_csv(output_path, index=False, encoding="utf-8-sig")


def test_releases_newest_first_and_resolution():
    c = FakeClient()
    assert list(list_releases(c)["version"]) == ["v2", "v1"]
    assert resolve_release("latest", c)["version"] == "v2"
    assert resolve_release("V1", c)["version"] == "v1"
    assert resolve_release("https://doi.org/10.5281/zenodo.1", c)["version"] == "v1"
    with pytest.raises(LookupError, match="unknown release"):
        resolve_release("v9", c)


def test_fetch_full_release_pins_latest_and_records_source(tmp_path):
    c = FakeClient()
    out = tmp_path / "full.csv"
    df = fetch(out, client=c)
    assert len(df) == 4
    assert c.calls == [{"format": "csv", "version": "v2", "filters": None}]  # "latest" resolved before download
    src = json.loads((tmp_path / "full.csv.source.json").read_text())
    assert src["release"]["version"] == "v2" and src["release"]["doi"] == "10.5281/zenodo.2"
    assert src["requested_release"] == "latest" and src["filters"] == {} and src["rows"] == 4
    assert src["publications"] == ["10.1/a", "10.1/b"] and len(src["sha256"]) == 64


def test_fetch_filtered_by_doi_and_polymer(tmp_path):
    c = FakeClient()
    df = fetch(tmp_path / "a.csv", release="10.5281/zenodo.2", doi="10.1/a", polymer="pva", client=c)
    assert list(df["record_id"]) == [1, 2]
    assert c.calls[-1]["filters"] == {"polymer": "pva", "doi": "10.1/a"}
    src = json.loads((tmp_path / "a.csv.source.json").read_text())
    assert src["filters"] == {"polymer": "pva", "doi": "10.1/a"} and src["release"]["version"] == "v2"


def test_fetch_rejects_empty_subset_and_short_release(tmp_path):
    with pytest.raises(LookupError, match="no records"):
        fetch(tmp_path / "x.csv", doi="10.9/none", client=FakeClient())
    with pytest.raises(RuntimeError, match="has 2"):
        fetch(tmp_path / "y.csv", release="v1", client=FakeClient())  # fake returns 4 rows for a 2-row release


def test_training_table_keeps_complete_wt_percent_rows():
    table = training_table(RUNS)
    assert list(table.columns) == ["concentration", "distance", "voltage", "flow_rate", "diameter"]
    assert len(table) == 2
    assert table.attrs["dropped"] == {"other_concentration_unit": 1, "incomplete": 1}
    with pytest.raises(KeyError):
        training_table(RUNS.drop(columns=["voltage_kV"]))
