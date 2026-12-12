# Data

`ziabari2010_pva.csv` holds the 96 PVA electrospinning experiments of Ziabari et al. (2010). It is the model-ready table with columns `concentration` (wt%), `distance` (cm), `voltage` (kV), `flow_rate` (mL/h) and `diameter` (nm, target). `ziabari2010_pva_full.csv` holds the same records with every available metadata column, including `fiber_diameter_sd_nm`.

Both files are extracted from the open electrospinning-data.org database, release v5 (doi:10.5281/zenodo.25019659), licensed under CC BY 4.0. `esd_download_metadata.json` records the release, the download time and the file checksums.

To regenerate them, run this from the repository root (needs the `data` extra, `pip install -e ".[data]"`):

```bash
python scripts/fetch_esd_data.py --out data
```

The script fetches release v5 with `cogniespinid.data.fetch`, then extracts and checks the 96 Ziabari runs. To fetch other published data, use `cogniespinid fetch`.

The full release (`esd_<version>_full.csv`) and its source record (`esd_<version>_full.csv.source.json`) are downloaded alongside but not tracked.

## Attribution

- Ziabari, M., Mottaghitalab, V. & Haghi, A. K. A new approach for optimization of electrospun nanofiber formation process. *Korean J. Chem. Eng.* 27(1), 340–354 (2010). https://doi.org/10.1007/s11814-009-0309-1
- electrospinning-data.org, Open Electrospinning Data Platform, dataset release v5. https://doi.org/10.5281/zenodo.25019659
