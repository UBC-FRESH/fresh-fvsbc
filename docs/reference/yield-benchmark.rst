Yield benchmark: FVS vs VDYP vs TIPSY
=====================================

The calibration matrix measures FVS against PSP measurements. This benchmark
asks a different question: on the **same measured stands**, how does FVS compare
with the two operational BC yield models?

Method
------

* 320 PSP intervals, one per stand, 8 BEC zones (BWBS, CDF, CWH, ESSF, ICH,
  IDF, SBPS, SBS). MS, MH and PP had no interval passing every filter.
* Common lower DBH limit of **7.5 cm** for all three models, and the observed
  leading species, site index and age given to each.
* **FVS**: the shipped engine and default bundles, on the measured tree list.
* **VDYP 7**: the open-source ``bcgov/vdyp`` forward engine, run headless from
  rebuilt VRI layers.
* **TIPSY 4.5**: the licensed table database queried through ``fresh-tipsy``,
  using the untreated run whose projected TPH at the start age is closest to
  the observed TPH.
* Two results are reported, because each model builds its own year-zero stand:
  **end state** at the second measurement, and **interval change**, which
  isolates growth and mortality.

Pooled MAE
----------

.. csv-table::
   :header: "Model", "BA m²/ha", "TPH", "Volume m³/ha", "Top height m"
   :widths: 26, 18, 14, 20, 18

   "FVS, end state",5.5,190,73,1.5
   "VDYP, end state",5.3,465,89,4.8
   "TIPSY, end state",19.8,346,321,6.4
   "FVS, change",5.3,189,52,1.1
   "VDYP, change",3.9,208,42,1.3
   "TIPSY, change",4.1,232,46,1.0

End state by zone
-----------------

BA MAE (m²/ha):

.. csv-table::
   :header: "Zone", "FVS", "VDYP", "TIPSY"
   :widths: 20, 26, 26, 26

   BWBS,4.41,6.04,17.46
   CDF,4.60,2.35,25.49
   CWH,7.69,5.27,22.93
   ESSF,6.63,6.42,26.48
   ICH,5.70,5.97,17.61
   IDF,3.79,4.68,20.25
   SBPS,5.26,6.33,18.89
   SBS,5.72,5.26,14.22

TPH MAE:

.. csv-table::
   :header: "Zone", "FVS", "VDYP", "TIPSY"
   :widths: 20, 26, 26, 26

   BWBS,306,675,501
   CDF,52,114,255
   CWH,125,398,421
   ESSF,184,413,260
   ICH,218,511,292
   IDF,186,385,208
   SBPS,240,745,440
   SBS,205,484,328

Merchantable volume MAE (m³/ha):

.. csv-table::
   :header: "Zone", "FVS", "VDYP", "TIPSY"
   :widths: 20, 26, 26, 26

   BWBS,48.8,53.5,206.0
   CDF,77.1,88.3,475.8
   CWH,148.7,196.5,591.7
   ESSF,65.9,79.4,379.4
   ICH,66.0,101.6,305.1
   IDF,43.9,76.6,237.0
   SBPS,65.7,45.3,277.9
   SBS,65.9,74.4,180.1

Top height MAE (m):

.. csv-table::
   :header: "Zone", "FVS", "VDYP", "TIPSY"
   :widths: 20, 26, 26, 26

   BWBS,1.31,2.80,4.32
   CDF,1.30,4.67,11.73
   CWH,2.22,6.35,8.95
   ESSF,1.68,5.36,6.78
   ICH,1.72,6.16,5.26
   IDF,1.27,6.24,6.95
   SBPS,1.10,2.87,4.66
   SBS,1.53,4.04,3.94

Where each model wins
---------------------

* **FVS wins density.** Best on end-state TPH in 8/8 zones and on TPH change in
  6/8. That is the variable the 1.0 calibration targeted, and the measured tree
  list gives FVS an advantage the other two do not get.
* **FVS wins absolute volume in 7/8 zones**; VDYP wins SBPS.
* **VDYP wins basal-area level** (4/8 outright, effectively tied in the rest)
  and has the best volume change in 6/8 zones. Its growth equations are the
  strongest of the three on these stands.
* **VDYP's weakness is density.** Its VRI rebuild drops about 540 TPH at year
  zero, so absolute TPH is badly low even when BA is right.
* **TIPSY is not a stand-level predictor without a matched regime.** Absolute
  BA and volume are far off even after density matching; its interval change is
  competitive and its height change is the best of the three.

Top-height definition
---------------------

FVS reports ``TopHt`` for the dominant and co-dominant trees, not the tallest
tree. Comparing it with the plot maximum produced a spurious −4.3 m bias. At
year zero, against definitions built from the same tree lists:

.. csv-table::
   :header: "Definition", "Year-zero bias (m)", "MAE (m)"
   :widths: 34, 26, 26

   Tallest measured tree,−3.79,3.79
   Top 100 TPH,−1.47,1.47
   Top 200 TPH,−0.14,1.04
   Dominant 10 % by DBH,−0.45,0.71

The benchmark therefore uses a PHF-weighted top-200 dominant height. FVS's
end-state MAE falls from 4.38 m to **1.52 m** (CWH 7.03 → 2.22 m) with BA and
TPH unchanged. The estimator is ``fresh_fvsbc.backtest.dominant_height``, and
the diagnosis is ``notes/reference/top-height-definition.md``.

Limits
------

* One interval per stand, 5–20 years, not a full rotation.
* 320 stands from 8 zones; the three missing zones reflect sample size, not
  coverage.
* VDYP is run from a rebuilt VRI layer, so its year-zero stand is not the
  measured stand; that is why the change column matters.
* TIPSY is a table lookup, not a per-stand BatchTIPSY regime file.
* BL and EP (43 stands) have no TIPSY table.
* Volume definitions differ (FVS ``MCuM``, VDYP ``PRJ_VOL_CU``, TIPSY
  ``volume_merch``), and VDYP/TIPSY top height are further definitions, so
  cross-model height levels are not directly comparable.

Canonical evidence: ``notes/reference/yield-comparison-1.0.md`` and
``notes/reference/yield-benchmark.md``; the harness is
``notes/reference/benchmark/``.
