# Changelog

## [1.1.2] - 2026-12-13

### Changed
- README rewritten for first-time users: install from PyPI, a train-and-design example that works without a clone, optional data fetch from Electrospinning-Data.org, and links. Development setup and project layout moved to `CONTRIBUTING.md`; the data split and study scripts to the "Reproducing the studies" page, which now summarises the 1.1.0 corrections. The documentation quick start uses the same example.
- Documentation: the homepage installs from PyPI and links to the quick start and to fetching published data, with top-level navigation only. The quick start runs from a plain PyPI install, links to the required columns and units, and offers the example CSV as a download. The worked example of the paper, pinned to the release with its 5 nm tolerance, moved to "Reproducing the studies" and reproduces the paper's recipe table.

## [1.1.1] - 2026-12-13

### Fixed
- The `LICENSE` file was empty; it now contains the MIT licence text.

### Changed
- Continuous integration also runs on macOS and Windows. The installation guide notes that XGBoost needs OpenMP (`brew install libomp`) on macOS.

## [1.1.0] - 2026-12-13

### Added
- Sphinx documentation (user guide, CLI and API reference), built in CI and published at https://taltechloc.github.io/Cogni-e-SpinID/.
- `cogniespinid.design()`: multi-start inverse design that returns a ranked set of distinct recipes within a tolerance of the target, instead of a single point.
- Fixed parameters and instrument step sizes as design constraints.
- `BootstrapEnsemble` (predictive uncertainty for any scikit-learn-compatible regressor) and `RobustObjective` (squared error plus variance and distance-to-data penalties).
- `ModelBundle`: a trained model saved with its feature names, bounds, training inputs and package versions.
- Command-line interface: `cogniespinid train`, `cogniespinid design`, `cogniespinid fetch`.
- `cogniespinid.data` and `cogniespinid fetch`: download a full release or a subset (by polymer or publication DOI) of Electrospinning-Data.org through the platform's official client (optional `data` extra). Releases are chosen as `latest`, a version or a release DOI; `latest` is resolved and recorded. The CSV is saved with a source record (release, DOI, licence, filters, source publications, checksum). `training_table()` reduces it to the training columns. Training on a local CSV is unchanged and needs no network access.
- `cogniespinid.validation`: cross-validation on unseen settings (replicates kept in one fold). `cogniespinid train` runs it by default, stores the report in the model bundle and warns below R² = 0.5; `cogniespinid design` repeats the warning; `--strict` makes training fail.
- `paper/extension/screen_datasets.py`: screens the data release for datasets suitable for four-parameter design, single studies and polymers pooled across studies (concentration in wt%), including a leave-one-study-out test.
- `paper/extension/pan_study.py`: model check, parameter recovery and a worked example on polyacrylonitrile pooled from four studies.
- Dataset from electrospinning-data.org (release v5, CC BY 4.0), with `scripts/fetch_esd_data.py` (built on `cogniespinid.data`; extracts and checks the 96 Ziabari runs) and `scripts/make_split.py`; the split reproduces the original held-out set exactly.
- Parameter-recovery study and worked example (`paper/extension/`).
- pytest suite, GitHub Actions CI, ruff, `CITATION.cff`, `paper/run_all.py`.

### Changed
- Renamed to **Cogni-e-SpinID**: install `cogni-e-spinid`, import `cogniespinid`, command `cogniespinid`. Version 1.0.0 was installed from source as `eSpinID` (import name `eSpinID`).
- Installable `src/` layout with `pyproject.toml`. Study scripts, configs and results moved to `paper/`.
- All optimizers score candidates through the objective, in batches. PSO evaluation is about 8× faster.
- Bayesian optimisation and the evaluator use a single thread for their small numerical kernels. On multi-core machines this was 30–60× slower than necessary.

### Fixed
- **Search bounds:** the held-out evaluation derived search bounds from the test samples. Bounds now come from the development data (`design_space` in the evaluation configs).
- **Reproducibility:** optimizers used the global NumPy random state, and the BO Gaussian process was unseeded. Every optimizer now owns a seeded generator, and the evaluator gives each sample/replica its own seed.
- **Differential evolution:** the configured strategy name `rand/1/bin` was not recognised, so DE silently ran `current-to-best/1/bin`. Early stopping also counted individuals rather than generations, so most runs stopped after one or two generations. With both fixed, DE's held-out MAE improves from 11.1 nm to 2.7 nm.
- `SurrogateObjective` silently ignored unknown parameters (such as `regularization`); it now rejects them.
- The spaghetti plot failed on matplotlib ≥ 3.9.

### Results
- Held-out results in `paper/` were regenerated with the corrected code and the saved surrogate. The results reported in the original article were produced with an earlier surrogate fit, and they remain available at tag `v1.0.0`.

## [1.0.0]
- Code accompanying the Scientific Reports article (doi:10.1038/s41598-026-40692-3).
