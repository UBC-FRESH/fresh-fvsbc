Project scripts
===============

The scripts are the project's own tooling, not part of the installed package.
They build the calibration dataset, run the baseline and probes, check engine
parity, and audit the repository. Each is run as
``python scripts/<name>.py``.

.. note::

   ``check_workflow`` and ``dashboard`` have their own pages, because they run
   the repository's gates: :doc:`check-workflow` and :doc:`dashboard`.

Calibration
-----------

``build_calibration_dataset``
    Reads the FAIB PSP tables and writes ``intervals.csv`` and the tree-survival
    table.

.. automodule:: build_calibration_dataset
   :members:
   :show-inheritance:

``run_baseline_backtest``
    Grows a BEC-stratified sample from the first measurement to the second with
    no calibration and reports the comparison.

.. automodule:: run_baseline_backtest
   :members:
   :show-inheritance:

``run_calibration_probe``
    Evaluates a fixed candidate set on an eligible sample with explicit
    train/test sites.

.. automodule:: run_calibration_probe
   :members:
   :show-inheritance:

``run_site_grouped_probe``
    Repeats a probe over site groups to show how a candidate generalises.

.. automodule:: run_site_grouped_probe
   :members:
   :show-inheritance:

``validate_disturbance``
    Matches observed BC disturbance events to calibration intervals and scores
    post-disturbance predictions.

.. automodule:: validate_disturbance
   :members:
   :show-inheritance:

Engine checks
-------------

``engine_smoke``
    Runs a minimal case and fails if the variant does not produce its database.

.. automodule:: engine_smoke
   :members:
   :show-inheritance:

``oracle_compare``
    Compares the BC variant against the pinned oracle outputs.

.. automodule:: oracle_compare
   :members:
   :show-inheritance:

``public_smoke``
    Runs the installed-package smoke path, which is what a PyPI user gets.

.. automodule:: public_smoke
   :members:
   :show-inheritance:

``mutation_check``
    A mutation test over the keyword and bundle guards.

.. automodule:: mutation_check
   :members:
   :show-inheritance:

Repository audits
-----------------

``check_site_ids``
    Rejects PSP site identifiers in tracked text files.

.. automodule:: check_site_ids
   :members:
   :show-inheritance:

``check_zone_paths``
    Checks that every zone path in the support table resolves.

.. automodule:: check_zone_paths
   :members:
   :show-inheritance:
