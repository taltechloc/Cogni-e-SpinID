Installation
============

Cogni-e-SpinID needs Python 3.10 or newer and runs on Linux, macOS and Windows.

From PyPI
---------

.. code-block:: bash

   pip install cogni-e-spinid
   pip install "cogni-e-spinid[data]"   # optional: fetch published data (see Data utilities)

On macOS, XGBoost needs the OpenMP runtime: install it once with ``brew install libomp``.

The development version can be installed from GitHub:

.. code-block:: bash

   pip install git+https://github.com/taltechloc/Cogni-e-SpinID.git

From a clone
------------

Use a clone to run the studies, the tests or the notebooks:

.. code-block:: bash

   git clone https://github.com/taltechloc/Cogni-e-SpinID.git
   cd Cogni-e-SpinID
   pip install -e .                # core package
   pip install -e ".[data]"        # optional: fetch published data (see Data utilities)
   pip install -e ".[analysis]"    # optional: SHAP, seaborn and Jupyter for the notebooks
   pip install -e ".[dev]"         # optional: pytest and ruff
   pip install -e ".[docs]"        # optional: build this documentation

The distribution is called ``cogni-e-spinid``, the import name is ``cogniespinid`` and
the command-line tool is ``cogniespinid``.

Dependencies
------------

NumPy, pandas, SciPy, scikit-learn, XGBoost, matplotlib, joblib and threadpoolctl.
They are installed automatically.

Check the installation
----------------------

.. code-block:: bash

   cogniespinid --help
   python -c "import cogniespinid; print(cogniespinid.__version__)"
   pytest -q                       # in a clone, with the [dev] extra
