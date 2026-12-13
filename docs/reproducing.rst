Reproducing the studies
=======================

The repository contains the scripts, configurations and results of the studies built on
Cogni-e-SpinID. Run them from a clone:

.. code-block:: bash

   git clone https://github.com/taltechloc/Cogni-e-SpinID.git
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
0.89. ``examples/quickstart.py`` runs the quick start on this split.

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
