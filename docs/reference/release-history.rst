Release history
===============

The wrapper (``fresh-fvsbc``) and the engine (``fresh-fvsbc-pyfvs``) version
independently. A wrapper release that changes model behaviour also publishes a
new engine wheel, because the behaviour lives in the Fortran patch series.

Current
-------

.. csv-table::
   :header: "Artifact", "Version", "Notes"
   :widths: 28, 14, 58

   ``fresh-fvsbc`` (wrapper),1.0.0,"1.0 calibration baseline; 11 default bundles"
   ``fresh-fvsbc-pyfvs`` (engine),0.4.18,"W37 CW height–diameter form, W38 CDF QMD ramp"

1.0 line
--------

.. csv-table::
   :header: "Wrapper", "Engine", "What changed"
   :widths: 14, 12, 74

   1.0.0,0.4.18,"Frozen calibration matrix. CDF dense TPH, fire response and A/B reviews recorded as limits. Site-ID audit clean; bundles byte-identical to records. All cells tier C under owner acceptance."
   1.0.0rc1,0.4.18,"Release candidate with the full zone/subzone matrix and the same engine. Superseded by 1.0.0."

0.41 line (engine 0.4.16 → 0.4.18)
----------------------------------

.. csv-table::
   :header: "Wrapper", "Engine", "What changed"
   :widths: 14, 12, 74

   0.41.24,0.4.18,"W37: CW height–diameter form in CWH, shipped BA/TPH-neutral. CWH fold test BA 3.381 / TPH 171.491."
   0.41.23,0.4.17,"W38: CDF QMD mortality ramp. Expanded fold test BA 2.460 / TPH 201.342."
   0.41.22,0.4.16,"Disturbance contract; 24 public events at 20 sites, 2 inside calibration intervals. No parameter changed."
   0.41.21,0.4.16,"Observed-event disturbance contract; CW height form rejected again."
   0.41.20,0.4.16,"``--max-unaccounted-removal`` screen; CDF high-BA ingress rejected."
   0.41.19,0.4.16,"``--max-dbh-growth-rate`` screen; CDF held-out BA MAE 3.01 → 1.34."
   0.41.18,0.4.16,"``sbs-v3`` MORTMULT 1.1; SBPS/MS/ESSF bundles withdrawn."
   0.41.17,0.4.16,"SBS subzone refits; ``sbsmk1-v3`` withdrawn."
   0.41.16,0.4.16,"``sbsdw1-v3`` MORTMULT 1.25."
   0.41.15,0.4.16,"``sbswk2-v3`` BAIMULT 2.0 + MORTMULT 1.2."

Engine patch series
-------------------

The engine is built by applying the banked patches in
``notes/reference/calibration/`` in a fixed order; the wheels workflow applies
the same list. The families:

.. csv-table::
   :header: "Patches", "Area"
   :widths: 18, 82

   W2–W4,"Subzone parsing, the ``KAM``+``MS`` boundary, five-zone prototype, SBPS small-tree height"
   W5–W7,"BWBS V3 tables, SBS and SBPS large-tree growth"
   W8–W11,"CWH, MH and CDF on the V3 path; CWH height growth"
   W12–W17,"SBS/PP basal-area caps and site series; MS, ESSF and PP on V3"
   W18–W30,"SBS BL refits, CWH small-tree density, SBSmc2 stem shape, CDF high-BA mortality"
   W37,"CW engine height–diameter form"
   W38,"CDF QMD mortality ramp"
   D9,"Mountain pine beetle BC adjustments"

Verification per release
------------------------

Every release re-installs from PyPI and checks:

* the wrapper and engine versions reported by the installed wheel;
* ``DEFAULT_BUNDLES`` is byte-identical to the calibration records;
* the shipped data carries no PSP site identifiers
  (``scripts/check_site_ids.py``);
* the dashboard's six gates are green.

The full record is ``CHANGE_LOG.md``; the 1.0 dossier is
``notes/reference/release-1.0.0.md``.
