Data utilities
==============

Cogni-e-SpinID trains on a CSV table. The table can come from your own laboratory
notebook, or from published experiments on
`Electrospinning-Data.org <https://electrospinning-data.org>`_, an open database of
electrospinning runs with numbered, DOI-bearing releases. Both routes end in the same
``cogniespinid train`` command.

Training on your own data
-------------------------

This is the standard workflow. It needs no network access and no extra packages. Put one
experiment per row, one column per process parameter and one column for the measured
output (see :doc:`data`), then train and design:

.. code-block:: bash

   cogniespinid train  --data my_experiments.csv --out my_model.joblib
   cogniespinid design --model my_model.joblib --target 250 --fix concentration=10

``train`` reports the cross-validated accuracy of the model on unseen settings before
you use it (see :ref:`model-check`).

Fetching published data
-----------------------

``cogniespinid fetch`` and :func:`cogniespinid.data.fetch` download a full release, or
a subset of it, through the official client of the platform's
`public API <https://docs.electrospinning-data.org/docs/api/api-guide/>`_. Install
the optional dependency first:

.. code-block:: bash

   pip install "cogni-e-spinid[data] @ git+https://github.com/taltechloc/Cogni-e-SpinID.git"

List the published releases:

.. code-block:: console

   $ cogniespinid fetch --list
   version                     doi  records             created   license
        v5 10.5281/zenodo.25019659     1081 2026-12-09T17:29:14 CC BY 4.0
        v4 10.5281/zenodo.24978261     1081 2026-12-08T12:45:19 CC BY 4.0
        ...

Choose the data with these options:

=====================  ==============================================================
Option                 Meaning
=====================  ==============================================================
``--release``          ``latest`` (default), a version such as ``v5``, or a release
                       DOI such as ``10.5281/zenodo.25019659``
``--polymer``          keep records whose polymer name contains this text
                       (case-insensitive)
``--doi``              keep records from the publication with this DOI
``--out``              output CSV (the platform's Runs table, unchanged)
``--training-table``   also write the five columns used for training (see below)
=====================  ==============================================================

``latest`` is resolved to a numbered release before downloading, and that release is the
one recorded, so every fetch can be repeated exactly. For published work, pin the release.

Example: one paper from a pinned release
----------------------------------------

The PVA experiments of Ziabari et al. (2010) are on the platform. To fetch them from
release v5 and look at the table:

.. code-block:: python

   from cogniespinid.data import fetch, training_table

   df = fetch("ziabari2010.csv", release="v5", doi="10.1007/s11814-009-0309-1")
   df.shape                                  # (96, 120)
   df["publication_title"].iloc[0]           # 'A new approach for optimization of electrospun ...'
   df["concentration_unit"].unique()         # ['wt%']
   [c for c in df.columns if c.endswith(("_cm", "_kV", "_mL_h", "_nm"))]
   # [..., 'voltage_kV', 'flow_rate_mL_h', ..., 'tip_collector_distance_cm',
   #  'fiber_diameter_nm', 'fiber_diameter_sd_nm', ...]

The table has one row per run, and units are part of the column names: ``voltage_kV`` is
always in kV, ``flow_rate_mL_h`` in mL/h, ``tip_collector_distance_cm`` in cm and
``fiber_diameter_nm`` in nm, converted by the platform where the source used another
unit. Empty cells mean "not reported". Concentration keeps the unit of the source in
``concentration_unit``, because wt% and mg/mL cannot be converted without the solution
density. The platform's
`description of the dataset files <https://docs.electrospinning-data.org/docs/dataset-files/>`_
lists every column.

:func:`~cogniespinid.data.training_table` keeps the four process parameters and the
diameter, drops runs whose concentration is not in wt% or that miss a value, and
renames the columns to the format of :doc:`data`:

.. code-block:: python

   train = training_table(df)
   train.attrs["dropped"]                    # {'other_concentration_unit': 0, 'incomplete': 0}
   train.to_csv("ziabari2010_train.csv", index=False)

The fetched table then goes through the same command as your own data:

.. code-block:: console

   $ cogniespinid train --data ziabari2010_train.csv --out ziabari_model.joblib
   Trained bootstrap ensemble of 20 XGBoost models on 96 rows; saved to ziabari_model.joblib
   Cross-validated on unseen settings (5-fold, 96 distinct settings in 96 rows): R² = 0.921, ...

The command line does the fetch and the reduction in one step:

.. code-block:: bash

   cogniespinid fetch --release v5 --doi 10.1007/s11814-009-0309-1 \
       --out ziabari2010.csv --training-table ziabari2010_train.csv

To fetch every polyacrylonitrile run of the latest release instead, use
``--polymer PAN``. Subsets pooled from many studies usually need more care than one
systematic study; run the model check before trusting them.

Where the data came from
------------------------

Every fetch writes a source record next to the CSV, ``<out>.source.json``:

.. code-block:: json

   {
     "source": "https://electrospinning-data.org",
     "api": "https://api.electrospinning-data.org/public/dataset",
     "client": {"name": "electrospinning-data-client", "version": "0.2.0"},
     "release": {"version": "v5", "doi": "10.5281/zenodo.25019659", "records": 1081,
                 "created": "2026-12-09T17:29:14", "license": "CC BY 4.0"},
     "requested_release": "v5",
     "filters": {"doi": "10.1007/s11814-009-0309-1"},
     "rows": 96,
     "publications": ["10.1007/s11814-009-0309-1"],
     "retrieved_utc": "...",
     "sha256": "..."
   }

``publications`` lists the DOIs of the source papers in the file. Keep the record with
the CSV and your analysis.

Citing fetched data
-------------------

Releases are licensed under CC BY 4.0. When you use fetched data, cite:

- the **dataset release** you used, by its DOI from the source record, for example
  electrospinning-data.org, dataset release v5,
  `doi:10.5281/zenodo.25019659 <https://doi.org/10.5281/zenodo.25019659>`_;
- the **source papers** listed under ``publications``, for example Ziabari, M.,
  Mottaghitalab, V. & Haghi, A. K. *Korean J. Chem. Eng.* 27, 340–354 (2010),
  `doi:10.1007/s11814-009-0309-1 <https://doi.org/10.1007/s11814-009-0309-1>`_;
- the **platform**: Mahdian, M., Ender, F. & Pardy, T. Electrospinning-Data.org, a
  platform for electrospinning data and analysis.
  `arXiv:2603.27841 <https://doi.org/10.48550/arXiv.2603.27841>`_ (2026).

New experiments can be contributed through the platform, which makes them available to
everyone in the next release.
