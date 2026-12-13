Data
====

.. _data-format:

Format
------

Training data are a CSV file with one row per experiment: one column per process
parameter and one column for the measured output. The bundled PVA data use:

==================  ===========================================
Column              Description
==================  ===========================================
``concentration``   solution concentration (wt%)
``distance``        tip-to-collector distance (cm)
``voltage``         applied voltage (kV)
``flow_rate``       feed rate (mL/h)
``diameter``        average fibre diameter (nm), the target
==================  ===========================================

Any other set of numeric parameters and any numeric output can be used; pass the
output column with ``cogniespinid train --target``. Replicate runs of the same
settings may appear as separate rows.

Bundled dataset
---------------

``data/ziabari2010_pva.csv`` holds the 96 PVA experiments of Ziabari et al. (2010),
taken from release v5 of Electrospinning-Data.org
(`doi:10.5281/zenodo.25019659 <https://doi.org/10.5281/zenodo.25019659>`_, CC BY 4.0).
To regenerate it and the development/test split of the original study (76/20):

.. code-block:: bash

   pip install -e ".[data]"
   python scripts/fetch_esd_data.py   # fetch release v5, extract and check the 96 PVA runs
   python scripts/make_split.py

To fetch other published data, see :doc:`data_utilities`.

Is my dataset suitable?
-----------------------

Run the :ref:`model check <model-check>` first. Design works best on systematic,
multi-factor data from one laboratory or a few consistent ones, with every input varied
and replicate runs recorded. Data pooled from many studies with different materials and
set-ups often predict new settings poorly, and the check will say so.
