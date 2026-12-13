Reproducing the studies
=======================

The repository contains the scripts, configurations and results of the studies built on
Cogni-e-SpinID. Run them from a checkout of release v1.1.1, the version described in the
software paper:

.. code-block:: bash

   git clone --branch v1.1.1 https://github.com/taltechloc/Cogni-e-SpinID.git
   cd Cogni-e-SpinID
   pip install -e ".[analysis,data]"

Data and split
--------------

The studies use the 96 PVA experiments in ``data/ziabari2010_pva.csv`` and the
development/test split of the original article (76/20 rows):

.. code-block:: bash

   python scripts/fetch_esd_data.py   # optional: re-fetch release v5 and check the 96 runs
   python scripts/make_split.py       # writes data/dev.csv and data/test.csv

On ``data/dev.csv`` the :ref:`model check <model-check>` gives a cross-validated R² of
0.89.

Worked example of the paper
---------------------------

Five recipes for 250 nm PVA fibres at a fixed concentration of 10 wt%, on an instrument
with 0.5 cm, 0.5 kV and 0.05 mL/h resolution, from a 20-member ensemble trained on the 76
development runs, with a tolerance of 5 nm. From the command line:

.. code-block:: bash

   cogniespinid train --data data/dev.csv --out pva.joblib --seed 0
   cogniespinid design --model pva.joblib --target 250 --fix concentration=10 \
       --step distance=0.5 voltage=0.5 flow_rate=0.05 --objective ROBUST \
       --n-recipes 5 --tolerance 5 --restarts 5 --seed 0

The same in Python:

.. code-block:: python

   import pandas as pd
   from xgboost import XGBRegressor
   from cogniespinid import BootstrapEnsemble, design

   dev = pd.read_csv("data/dev.csv")
   X, y = dev.drop(columns="diameter"), dev["diameter"]
   model = BootstrapEnsemble(
       XGBRegressor(n_estimators=200, learning_rate=0.05, max_depth=3, subsample=0.8, n_jobs=1),
       n_members=20, seed=0,
   ).fit(X.values, y.values)

   recipes = design(
       model, target=250, bounds=X,
       fixed={"concentration": 10},
       steps={"distance": 0.5, "voltage": 0.5, "flow_rate": 0.05},
       objective="ROBUST",
       objective_params={"uncertainty_weight": 1.0, "domain_weight": 100.0},
       reference_X=X.values, n_recipes=5, tolerance=5.0, n_restarts=5, seed=0,
   )
   print(recipes.round(2).to_string(index=False))

Both print the five recipes of the paper's recipe table: predicted 251.97 nm (spread
7.75 nm) for recipes 1 to 3 and 254.42 nm (spread 8.29 nm) for recipes 4 and 5, at data
distances from 0.25 to 0.51. ``paper/extension/worked_example.py`` produces the same
table together with the single answer of the original workflow, and
``examples/quickstart.py`` is a shorter script on the same split.

Studies
-------

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - What
     - How
   * - Held-out evaluation of all seven optimisers
     - ``python paper/run_all.py`` (results in ``paper/<optimizer>/``)
   * - Optimiser hyperparameter tuning
     - ``cd paper/pso && python pso_parameter_tuning.py`` (likewise for the others)
   * - Exploratory analysis, regressor benchmark, SHAP
     - notebooks in ``paper/``
   * - Parameter-recovery study
     - ``python paper/extension/recovery_study.py && python paper/extension/analyze_recovery.py``
   * - Screening the data release for further datasets
     - ``python paper/extension/screen_datasets.py``
   * - Second polymer system (PAN, four studies)
     - ``python paper/extension/pan_study.py``
   * - Worked example and figures
     - ``python paper/extension/worked_example.py && python paper/extension/make_figures.py``

Results and corrections
-----------------------

The code as published with the original article is tagged
`v1.0.0 <https://github.com/taltechloc/Cogni-e-SpinID/tree/v1.0.0>`_.
Version 1.1.0 corrected the search bounds, the seeding and the differential-evolution
configuration, and the held-out results in ``paper/`` were regenerated with the
corrected code. These corrections change some optimiser results (for example, the MAE of
differential evolution falls from 11.1 to 2.7 nm); they are listed under *Fixed* and
*Results* for 1.1.0 in the :doc:`changelog`.
