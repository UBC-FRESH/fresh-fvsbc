Calibration status
==================

Status: **1.0.0**, engine ``fresh-fvsbc-pyfvs 0.4.18``. Every support cell is
tier **C**: the bundles have held-out evidence, but no independent A/B review
has been signed. The project owner accepted the C-tier limits on 2026-11-29
(``notes/reference/calibration/ab-reviews/owner-acceptance.json``).

What ships
----------

* All 11 forested BC zones run on the V3 path. CMA is out of scope by decision.
* Zone bundles: CWH, SBS, MH, CDF and PP.
* Engine-only zones: IDF, ICH, BWBS, SBPS, MS and ESSF.
* Subzone bundles: SBSmc2, SBSmw, SBSwk2 and SBSdw1.
* Withdrawn and kept only as calibration records: SBSmk1, SBPS, MS and ESSF.

A bundle is a versioned parameter file checked against its domain, bounds and
provenance; see :doc:`calibration-bundle`. The engine with no bundle is the
published baseline, which is what the ``Base`` columns below measure.

Zone matrix
-----------

BA and TPH MAE on stable-DBH-limit folds. ``base`` is the engine without the
zone bundle; ``shipped`` is the default bundle. ``none`` means the zone runs
bare because its bundle was withdrawn or is empty.

.. csv-table:: Zone calibration (BA m²/ha / TPH MAE)
   :header: "Zone", "Tier", "Fold (n)", "Base BA / TPH", "Shipped BA / TPH", "Bundle"
   :widths: 10, 6, 12, 20, 22, 18

   IDF,C,train 162,"3.21 / 323.2","—",none
   ICH,C,train 212,"4.72 / 489.0","—",none
   CWH,C,test 65,"5.59 / 206.7","3.38 / 171.5",cwh-v3
   CWH,C,train 142,"6.16 / 331.5","4.26 / 269.1",cwh-v3
   SBS,C,test 40,"7.01 / 543.1","6.76 / 538.6",sbs-v3
   SBS,C,train 104,"4.69 / 333.7","4.62 / 331.8",sbs-v3
   BWBS,C,train 50,"4.66 / 372.3","—","none (bwbs-v3 empty)"
   SBPS,C,test 7,"11.33 / 846.8","—","none (withdrawn)"
   SBPS,C,train 20,"5.81 / 490.2","—",none
   MH,C,test 3,"2.71 / 99.7","2.04 / 85.7",mh-v3
   MH,C,train 14,"4.77 / 444.5","3.44 / 395.8",mh-v3
   CDF,C,test 31,"3.80 / 198.0","2.41 / 200.8",cdf-v3
   CDF,C,train 52,"3.62 / 163.4","1.94 / 164.0",cdf-v3
   MS,C,test 11,"4.77 / 307.1","—","none (withdrawn)"
   MS,C,train 62,"4.63 / 584.0","—",none
   ESSF,C,test 25,"5.49 / 394.9","—","none (withdrawn)"
   ESSF,C,train 174,"5.85 / 534.6","—",none
   PP,C,test 4,"2.01 / 80.3","1.26 / 79.8",pp-v3
   PP,C,train 12,"2.51 / 40.5","1.84 / 38.8",pp-v3

CDF is the one documented trade: BA improves strongly, but held-out TPH is
2.8 TPH MAE worse under 5-year cycles. The one-cycle release fold, which is the
W38 evidence, improved both.

Subzone matrix
--------------

.. csv-table:: SBS subzone calibration (BA m²/ha / TPH MAE)
   :header: "Subzone", "Tier", "Fold (n)", "Base BA / TPH", "Shipped BA / TPH", "Bundle"
   :widths: 10, 6, 12, 20, 22, 18

   SBSmc2,C,test 34,"7.29 / 676.9","6.25 / 655.0",sbsmc2-v3
   SBSmc2,C,train 134,"7.75 / 495.1","6.75 / 467.6",sbsmc2-v3
   SBSmk1,C,test 38,"5.14 / 381.4","—","none (withdrawn)"
   SBSmk1,C,train 149,"4.81 / 430.2","—",none
   SBSmw,C,test 43,"4.88 / 239.0","4.77 / 231.2",sbsmw-v3
   SBSmw,C,train 175,"4.06 / 139.4","4.00 / 139.1",sbsmw-v3
   SBSwk2,C,test 28,"3.78 / 244.5","3.77 / 221.5",sbswk2-v3
   SBSwk2,C,train 119,"4.18 / 441.3","4.01 / 372.7",sbswk2-v3
   SBSdw1,C,test 10,"6.72 / 221.8","4.24 / 210.6",sbsdw1-v3
   SBSdw1,C,train 53,"7.81 / 215.5","6.79 / 210.6",sbsdw1-v3
   SBSmc,C,test 24,"1.93 / 71.2","—",none
   SBSmc,C,train 95,"2.54 / 69.1","—",none

Documented limits
-----------------

These are not open bugs waiting for a fix; they are the evidence boundary.

* **CDF dense stands (>100 m²/ha).** TPH residual is mixed-sign with no
  remaining covariate signal. Inner-interval history or an event record would
  be needed, and neither exists for 1977–1997.
* **Fire response.** Only 2 usable before/after intervals exist in the 96
  severity-rated BC fire events, so no fire-response term is fitted.
* **A/B support cells.** Every cell is C. Signed independent reviews are the
  only missing item for a higher tier.
* **W38 train TPH.** The CDF QMD ramp leaves train TPH flat at
  +0.037 (164.062 → 164.099); the one-cycle fold improves both BA and TPH.

Canonical evidence
------------------

* ``notes/reference/calibration-matrix.md`` — the full matrix and fold details.
* ``notes/reference/release-1.0.0.md`` — release dossier and limits.
* ``notes/reference/ab-review-packet.md`` — what an independent review covers.
* :doc:`yield-benchmark` — how FVS compares with VDYP and TIPSY on the same stands.
