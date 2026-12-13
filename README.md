# Cogni-e-SpinID: inverse design of electrospinning process parameters

[![CI](https://github.com/taltechloc/Cogni-e-SpinID/actions/workflows/ci.yml/badge.svg)](https://github.com/taltechloc/Cogni-e-SpinID/actions/workflows/ci.yml)
[![Docs](https://github.com/taltechloc/Cogni-e-SpinID/actions/workflows/docs.yml/badge.svg)](https://taltechloc.github.io/Cogni-e-SpinID/)
[![PyPI](https://img.shields.io/pypi/v/cogni-e-spinid.svg)](https://pypi.org/project/cogni-e-spinid/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/taltechloc/Cogni-e-SpinID/blob/main/LICENSE)

**Cogni-e-SpinID** (Cogni-e-Spin **I**nverse **D**esign) answers the question *"which process settings give me fibres of a given diameter?"*. It trains a surrogate model on your electrospinning experiments and searches the process space for settings whose predicted diameter matches the target.

Several different settings usually give the same diameter, so Cogni-e-SpinID returns a **ranked set of distinct recipes**, not a single point. Each recipe comes with its predicted diameter, the bootstrap-ensemble spread of that prediction and its distance from the training data. You can fix a parameter (for example, a solution that is already prepared) and set instrument resolution (for example, 0.5 kV steps).

## Install

```bash
pip install cogni-e-spinid
```

Python 3.10 or newer. The import name and the command are both `cogniespinid`. On macOS, XGBoost also needs OpenMP: `brew install libomp`.

## Your first recipe

Training data is a CSV file with one row per experiment: the process parameters as columns and the measured output as a `diameter` column. Any parameter columns work; the example uses `concentration` (wt%), `distance` (cm), `voltage` (kV) and `flow_rate` (mL/h). To try it without your own data, download the 96 PVA experiments of Ziabari et al. (2010) included in the repository:

```bash
curl -LO https://raw.githubusercontent.com/taltechloc/Cogni-e-SpinID/v1.1.1/data/ziabari2010_pva.csv
```

Train a model, then ask for five recipes for 250 nm fibres at a fixed concentration of 10 wt%, on an instrument with 0.5 cm, 0.5 kV and 0.05 mL/h resolution:

```bash
cogniespinid train --data ziabari2010_pva.csv --out pva.joblib
cogniespinid design --model pva.joblib --target 250 --fix concentration=10 \
    --step distance=0.5 voltage=0.5 flow_rate=0.05 --objective ROBUST --out recipes.csv
```

`train` fits a bootstrap ensemble of 20 XGBoost models and first checks whether it can predict settings it has not seen (5-fold cross-validation; R² = 0.92 on this data). Below R² = 0.5 it warns that recipes are not trustworthy. `design` prints the recipes, best first, and saves them to `recipes.csv`:

| Column | Meaning |
|---|---|
| parameter columns | the recipe |
| `predicted` | predicted diameter (ensemble mean) |
| `abs_error` | distance of the prediction from the target |
| `predicted_std` | bootstrap-ensemble spread of the prediction |
| `data_distance` | distance to the nearest training experiment (0 = an experiment already run) |

The `ROBUST` objective prefers recipes on which the ensemble agrees and that lie close to your data. The same in Python:

```python
import pandas as pd
from xgboost import XGBRegressor
from cogniespinid import BootstrapEnsemble, design

data = pd.read_csv("ziabari2010_pva.csv")
X, y = data.drop(columns="diameter"), data["diameter"]
model = BootstrapEnsemble(XGBRegressor(n_estimators=200, learning_rate=0.05, max_depth=3, subsample=0.8),
                          n_members=20).fit(X.values, y.values)

recipes = design(model, target=250, bounds=X, fixed={"concentration": 10},
                 steps={"distance": 0.5, "voltage": 0.5, "flow_rate": 0.05},
                 objective="ROBUST", reference_X=X.values, n_recipes=5)
print(recipes.to_string())
```

## Optional: train on published data

With the `data` extra, `cogniespinid fetch` downloads experiments from [Electrospinning-Data.org](https://electrospinning-data.org), pinned to a release, and saves a record of the release, DOI and licence next to the CSV:

```bash
pip install "cogni-e-spinid[data]"
cogniespinid fetch --list                                   # published releases
cogniespinid fetch --release v5 --doi 10.1007/s11814-009-0309-1 \
    --out ziabari2010.csv --training-table ziabari2010_train.csv
cogniespinid train --data ziabari2010_train.csv --out ziabari.joblib
```

`--doi` selects the runs of one publication and `--polymer PAN` those of one polymer. `--training-table` keeps the four process parameters and the diameter, in the units shown above. See [Data utilities](https://taltechloc.github.io/Cogni-e-SpinID/data_utilities.html) for all options and how to cite fetched data.

## Learn more

- [Documentation](https://taltechloc.github.io/Cogni-e-SpinID/): [quick start](https://taltechloc.github.io/Cogni-e-SpinID/quickstart.html), [concepts](https://taltechloc.github.io/Cogni-e-SpinID/concepts.html), [command line](https://taltechloc.github.io/Cogni-e-SpinID/cli.html) and [optimisers](https://taltechloc.github.io/Cogni-e-SpinID/optimizers.html)
- [API reference](https://taltechloc.github.io/Cogni-e-SpinID/api.html)
- [Reproducing the studies](https://taltechloc.github.io/Cogni-e-SpinID/reproducing.html) of the paper, and the [changelog](https://github.com/taltechloc/Cogni-e-SpinID/blob/main/CHANGELOG.md)
- [Contributing](https://github.com/taltechloc/Cogni-e-SpinID/blob/main/CONTRIBUTING.md): development install, project layout and tests

## Data and attribution

The example data are the 96 PVA experiments of Ziabari et al. (2010), *Korean J. Chem. Eng.* 27, 340–354, [doi:10.1007/s11814-009-0309-1](https://doi.org/10.1007/s11814-009-0309-1), extracted from the open [Electrospinning-Data.org](https://electrospinning-data.org) database (release v5, [doi:10.5281/zenodo.25019659](https://doi.org/10.5281/zenodo.25019659), CC BY 4.0). See [`data/README.md`](https://github.com/taltechloc/Cogni-e-SpinID/blob/main/data/README.md).

## Citation

If you use Cogni-e-SpinID, please cite:

Mahdian, M., Ender, F. & Pardy, T. A surrogate-based inverse design framework for targeted diameter control of electrospun nanofibers. *Scientific Reports* 16, 11034 (2026). https://doi.org/10.1038/s41598-026-40692-3

Machine-readable metadata are in [`CITATION.cff`](https://github.com/taltechloc/Cogni-e-SpinID/blob/main/CITATION.cff); see also [Citing](https://taltechloc.github.io/Cogni-e-SpinID/citing.html).

## Authors and funding

Mehrab Mahdian, Ferenc Ender and Tamas Pardy. Funded by the Estonian Research Council (grant PSG897). MIT licence.
