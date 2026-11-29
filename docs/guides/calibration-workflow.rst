Calibrating and validating a bundle
===================================

This is the procedure behind the calibration matrix: build the interval table
once, run the uncalibrated baseline, probe candidate parameters on a held-out
split, and record the result. It does not fit parameters automatically; every
candidate is an explicit input, and the evidence decides whether it ships.

Step 1 — build the interval table
---------------------------------

The PSP ingest reads the FAIB tree, plot and site-age tables and writes
``intervals.csv`` plus the tree-survival table.

.. code-block:: bash

   python scripts/build_calibration_dataset.py \
     --psp-dir "$FAIB_PSP_DIR" \
     --out-dir runtime/calibration

Each row is one plot interval: two consecutive measurements, the start and end
BA/TPH/volume/top height, the dead-tree totals, and the BEC and TSA. The
inclusion rules and the data governance are in :doc:`../reference/calibration-data`.

Step 2 — run the uncalibrated baseline
--------------------------------------

The baseline grows the first measurement through the engine with no bundle and
compares it with the second. That comparison is the reference the calibration is
judged against; it is not a calibration.

.. code-block:: bash

   python scripts/run_baseline_backtest.py \
     --data-dir runtime/calibration \
     --psp-dir "$FAIB_PSP_DIR" \
     --out-dir runtime/baseline \
     --per-bec 5

Step 3 — probe a candidate on a held-out split
----------------------------------------------

The probe answers one question: does a candidate parameter set move an eligible
sample in the direction the residual requires, and does it still do so on a
held-out site group? Candidates live in a JSON file; the split is explicit.

.. code-block:: bash

   python scripts/run_calibration_probe.py \
     --data-dir runtime/calibration \
     --psp-dir "$FAIB_PSP_DIR" \
     --out-dir runtime/probe \
     --domain CWH \
     --per-bec 10 \
     --stable-dbh-limit \
     --max-dbh-growth-rate 5.0 \
     --max-unaccounted-removal 0.1 \
     --candidates notes/reference/calibration/d7-cwh-candidates.json \
     --test-sites PSP0001,PSP0002

The screens are not optional housekeeping. ``--stable-dbh-limit`` drops
intervals whose two visits tally different DBH limits, ``--max-dbh-growth-rate``
drops impossible diameter increments, and ``--max-unaccounted-removal`` drops
intervals that lose more BA/TPH than the recorded dead trees explain.

Step 4 — record the decision
----------------------------

A candidate that survives becomes a bundle, is added to ``DEFAULT_BUNDLES`` and
to the matrix, and gets a note. A candidate that does not survive gets a note
too: the negative results are evidence. The bundle contract is
:doc:`../reference/calibration-bundle`; the matrix is
``notes/reference/calibration-matrix.md``.

Terms to keep straight
----------------------

:fold
    One train/test partition. ``test`` is held out by site; ``train`` is the
    rest. A number without a fold label is not evidence.
:tier
    A/B/C/D/X. Every shipped cell in 1.0.0 is **C**.
:withdrawn
    A bundle removed from ``DEFAULT_BUNDLES``. Its file remains as a
    calibration record and is not loaded.
:documented limit
    A defect the data cannot resolve. It is recorded and shipped as a limit,
    not hidden.
