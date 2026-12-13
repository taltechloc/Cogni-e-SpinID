Quick start
===========

This example trains a model on a local CSV file and designs recipes for 250 nm
poly(vinyl alcohol) (PVA) fibres. It needs nothing but the package:

.. code-block:: bash

   pip install cogni-e-spinid

Get the data
------------

Training data is a CSV file with one row per experiment: one column per process
parameter and the measured diameter in a ``diameter`` column. See
:ref:`required columns and units <data-format>`.

To try it immediately, download the example dataset, the 96 PVA experiments of
Ziabari et al. (2010) from Electrospinning-Data.org (release v5, CC BY 4.0):
:download:`ziabari2010_pva.csv <../data/ziabari2010_pva.csv>`. Save it in your working
folder, or fetch it from the command line:

.. code-block:: bash

   curl -LO https://raw.githubusercontent.com/taltechloc/Cogni-e-SpinID/v1.1.1/data/ziabari2010_pva.csv

To use your own experiments, replace ``ziabari2010_pva.csv`` with your file. To train on
published data instead, see :doc:`data_utilities`.

Command line
------------

.. code-block:: bash

   cogniespinid train --data ziabari2010_pva.csv --out pva.joblib
   cogniespinid design --model pva.joblib --target 250 \
       --fix concentration=10 --step distance=0.5 voltage=0.5 flow_rate=0.05 \
       --objective ROBUST --n-recipes 5 --out recipes.csv

``train`` fits a bootstrap ensemble of 20 XGBoost models and saves it, with its feature
names, search bounds and training inputs, as a :class:`~cogniespinid.bundle.ModelBundle`.
Before saving, it runs the :ref:`model check <model-check>`; on these 96 runs the
cross-validated R² is 0.92.

``design`` holds the concentration at 10 wt%, snaps distance, voltage and flow rate to
the resolution of the instrument, and prints five distinct recipes.

Python
------

.. code-block:: python

   import pandas as pd
   from xgboost import XGBRegressor
   from cogniespinid import BootstrapEnsemble, design

   data = pd.read_csv("ziabari2010_pva.csv")
   X, y = data.drop(columns="diameter"), data["diameter"]
   model = BootstrapEnsemble(
       XGBRegressor(n_estimators=200, learning_rate=0.05, max_depth=3, subsample=0.8),
       n_members=20,
   ).fit(X.values, y.values)

   recipes = design(
       model, target=250, bounds=X,
       fixed={"concentration": 10},
       steps={"distance": 0.5, "voltage": 0.5, "flow_rate": 0.05},
       objective="ROBUST",
       objective_params={"uncertainty_weight": 1.0, "domain_weight": 100.0},
       reference_X=X.values, n_recipes=5,
   )
   print(recipes)

Reading the result
------------------

Each row of the returned :class:`pandas.DataFrame` is one recipe, best first:

=================  ==================================================================
Column             Meaning
=================  ==================================================================
parameters         one column per process parameter, in model input order
``predicted``      predicted output (ensemble mean)
``abs_error``      ``|predicted - target|``
``predicted_std``  bootstrap-ensemble spread (NaN for a single model)
``data_distance``  distance to the nearest training point, each parameter scaled to
                   [0, 1] over the search bounds (NaN without reference data)
=================  ==================================================================

``recipes.attrs`` holds the target, the tolerance used, and the number of candidates
evaluated and within tolerance.

Next steps
----------

- :doc:`concepts`: what the objectives, the model check and the recipe columns mean.
- :doc:`data_utilities`: fetch published experiments from Electrospinning-Data.org.
- :doc:`reproducing`: the worked example of the paper, pinned to its release.
