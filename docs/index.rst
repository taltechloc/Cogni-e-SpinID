Cogni-e-SpinID
==============

**Cogni-e-SpinID** (Cogni-e-Spin **I**\ nverse **D**\ esign) answers the question
*"which electrospinning settings give me fibres of a given diameter?"*. It trains a
surrogate model on electrospinning experiments and searches the process space for
settings whose predicted diameter matches the target.

Several different settings usually give the same diameter: the process is
*equifinal*. Cogni-e-SpinID therefore returns a **ranked set of distinct recipes**,
not a single point. Each recipe comes with its predicted diameter, the
bootstrap-ensemble spread of that prediction and its distance from the training data.
Laboratory constraints such as a fixed concentration or the resolution of the power
supply are respected.

.. code-block:: bash

   pip install cogni-e-spinid

Get started
-----------

- :doc:`quickstart`: train on a CSV of your experiments and generate your first recipes,
  with a ready-to-download example dataset.
- :doc:`Fetch published data <data_utilities>`: download experiments from
  Electrospinning-Data.org, pinned to a release, and train on them.

Features
--------

- **Recipe sets:** multi-start search that returns distinct recipes within a tolerance
  of the target.
- **Uncertainty-aware design:** each recipe reports its bootstrap-ensemble spread; the
  ``ROBUST`` objective penalises recipes with a large spread and recipes far from the data.
- **Laboratory constraints:** fixed parameters and instrument resolution.
- **Model check:** cross-validation on unseen settings before design, with a warning
  when the surrogate is too weak to trust.
- **Seven optimisers** behind one interface: PSO, DE, GA, SA, BO, random and grid search.
- **Data utilities:** train offline on your own CSV, or fetch a pinned release or subset
  of Electrospinning-Data.org with a record of its source.
- **Interfaces:** Python API, command-line tool and JSON-configurable pipelines.
- **Evaluation tools:** held-out evaluation, hyperparameter tuning and a
  parameter-recovery benchmark.

.. toctree::
   :maxdepth: 1
   :caption: User guide

   installation
   quickstart
   concepts
   data
   data_utilities
   cli
   optimizers

.. toctree::
   :maxdepth: 1
   :caption: Reference

   api
   extending
   reproducing
   citing
   changelog
