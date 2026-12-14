# BEC rollout and corrected-model work plan

Date: 2026-11-02
Status: active
Related: KC issue #127, PR #128

## Why

The FVS-BC runs used `STDINFO ("712", "CHS131")`, which resolves to
`ICHmw2/01` (max BA 89 m²/ha), not the target BEC. The three KC AU curve
runbooks are fixed. The remaining FVS-dependent runbooks still carry the
legacy string or lack a validated BEC path.

## Phase A — finish the BEC guard and remaining KC validation

- [x] Add `scripts/fvs_bec.py` and 14 tests.
- [x] Patch `build_kc_au_yield_200y.py`, `build_kc_au_managed_200y.py`,
  `build_kc_au_multientry_200y.py`.
- [x] Patch the KC 24-plot 200-year and backtest runbooks:
  `build_kc_psp_fvs_200y.py`, `fvs_validate_afrf_kc_psp.py`,
  `fvs_validate_kc_2024.py`.
- [x] Add explicit BEC arguments and record them in the manifests.
- [x] Rerun the 24-plot 200-year and 1993–2013 backtests with the corrected BEC.
  Results: 200-year max BA mean 50.0 m²/ha (range 45–67); volume 447–589
  m³/ha. 2013 BA bias −1.29 m²/ha, TPH bias +249.5.
- [ ] Mark the old `data/psp/kc_afrf_psp_fvs_200y_curves.csv` and validation
  outputs superseded in the KC ledger.

Acceptance: no KC FVS runbook emits a bare `CHS131`; the 24-plot outputs echo
`BEC=IDFdk3/01` or the explicit plot BEC.

## Phase B — Gavin/GL

- [ ] Patch `build_gl_fvsbc_pilot.py`, `build_gl_fvsbc_multientry.py`,
  `build_gl_fvsbc_regeneration.py` to use the AU/stand BEC and site series.
- [ ] Rerun the pilot, 79-AU library, 200-year, second-entry, and regeneration
  layers.
- [ ] Mark all old GL FVS-derived AAC/schedules superseded.

Acceptance: every GL run echoes its actual BEC, not ICHmw2/01.

## Phase C — corrected AAC

- [~] Rebuild the KC and GL cohort graphs on corrected curves. Decision:
  200-year FVS curves are not a valid long-run KC basis because QMD/TPH leave
  the local envelope. Use FVS for 10–30 year growth edges and a
  state-transition/recruitment model for the long run. See
  `notes/reference/fvs-mortality-calibration/fvs-long-run-structural-limit.md`.
- [~] Recompute even-flow, final-harvest, and second-rotation diagnostics on
  the state-transition model. Mortality scenarios at B=28/q=1.3 and mixed
  400 TPH/entry give a diagnostic range: historical **55,472**, elevated
  **42,031**, high **29,077 m³/decade**; all final states inside the
  BA/QMD/TPH envelope. This is a planning range, not an AAC.
  A toy max-min LP was **rejected** as non-decision-grade; the real AAC path
  is the ws4 optimizer with the corrected data.
- [~] Compile the candidate recipe into ws4. 211 fragments, 102 treatments,
  dataset validates. `ws4 optimize` runs, constraints are feasible, but the
  even-flow target is **not met**: product 8,393–18,465 m³/period vs a
  27,000 target. Diagnosis: the smoke schedule appears to apply only the first
  treatment per block, not repeated entries. Rerun after treatment chaining is
  fixed. See `notes/reference/fvs-mortality-calibration/kc-ws4-candidate-optimization.md`.
- [ ] Compare against 185k / 172k / 113k and report the corrected range.
- [ ] Do not publish a sustained AAC until the estate optimization is rerun.

## Phase D — mortality calibration

- [x] Build tree-level survival and stand-change tables from IDFdk3/IDFxm PSP.
  328 intervals, 186 sites, 46,756 live trees, 5,988 deaths.
- [x] Compare observed survival with the FVS-BC base table. FD is close at
  ordinary density; PL is roughly 8-10× too low; HW/SE samples are weak.
- [x] Fit preliminary empirical survival by species, DBH, BA/SDI, and BEC.
  Cloglog GLM (45,834 trees): PL is ~18× FD at DBH 17/BA 35; overall
  prediction is 18% high. Species-specific BA/DBH slopes win grouped site CV
  (0.4854 vs 0.4872). TSA holdout: Williams Lake nearly unbiased, 100 Mile
  House 36% high. Ready for FVS parameter mapping, not yet a calibration.
- [~] Calibrate `BAMAX` first, then `MORTMULT`. A provisional candidate exists:
  `BAIMULT 1.3` all groups; `MORTMULT` FD 1.2, SE 5.0, PL 10.0, HW 8.0.
  Independent 92-site check: BA −0.79, TPH +37.2, versus uncalibrated
  BA +1.12/TPH +280 and old v2c BA −8.47/TPH −310. TSA split is good:
  100 Mile House BA +0.45/TPH −4.2; Williams Lake BA −1.87/TPH +73.6.
  200-year no-cut max BA 37–46 m²/ha with `BAMAX 53`, but TPH is low
  (180–291). Candidate multi-entry GWM_LOW first entry is 172–245 m³/ha
  versus 163–196 base. The managed one-entry runbook now accepts
  `--calibration`; candidate GWM_LOW year 170 is 39.8–43.3 m²/ha and
  441–533 m³/ha, with low TPH. The candidate fails the long-run QMD envelope
  (45–58 cm vs PSP p99 27 cm) and is **not adopted** for AAC. Added
  `scripts/fvs_envelope.py` with BA/QMD/TPH flags: 83/126 no-cut rows and
  93/108 managed rows flagged, all QMD; 57 and 70 exceed the observed max.
  Candidate GWM_LOW state graph: 37/53 residual states flagged, mostly QMD
  and low TPH. The 200-year PSP tree model also collapses many plots (mean BA
  16.3, range 0.1–42.9). Do not compile either no-cut model into an AAC model.
- [~] Recruitment prototype: `--recruitment-tpa` on the multi-entry runbook
  plants an FD cohort at each entry. Full six-AU GWM_LOW at 400 TPH/entry:
  BA 20–28 m²/ha, QMD 13–18 cm, TPH 1,096–1,468, volume 178–238 m³/ha.
  The structural envelope is restored; BA/volume and the GWM_LOW target still
  need joint fitting. Observed PSP recruitment is 0–690 TPH/30 years; pooled
  mean about 204. The 200–400 prototype is inside the observed range. A
  mixed-species cohort (FD 64%, EP 18%, SE 7%, PL 6%, AT 5%) at 400 TPH/entry
  gives final BA 19–26 m²/ha, QMD 15–20, TPH 865–1,044; only 7/138 rows
  flagged, all early states. Raising the **residual BA target to 28 m²/ha**
  and q to 1.3 gives final BA 29.6–33.3, QMD 20.1–21.2, TPH 928–1,000,
  volume 311–394; only 14/138 flags, all early. This is the first
  structurally plausible full-horizon prototype. Collapsed to a BA/QMD graph,
  15/58 residual states still flag (mostly early/outlier post-cut states).
  Pruning leaves 43 valid nodes and 41 edges. The graph validator treats
  stage-6 occurrences as terminal and allows self-edges; with those semantics
  the pruned graph passes structural validation (0 problems). It is
  structurally compilable, not growth/AAC validated. Recruitment sensitivity:
  400 vs 600 TPH/entry at B=28 keeps BA/volume at 33/356, trades TPH 946 vs
  1,344 and QMD 21 vs 18. Full six-AU at 690 gives BA 30.6–33.6,
  TPH 1,467–1,597, QMD 16–17, volume 311–389; cut 55,299 m³/decade,
  essentially unchanged from 400.
- [ ] Validate by whole site and TSA.
- [ ] Flag 200-year runs outside the local envelope.

## Phase E — site series

Blocked on Ionut's AFRF/MKRF GIS layers. Until then:

- use `IDFdk3/01` / `IDFxm/01` only as diagnostic defaults;
- keep the Klinka classification catalog as the class definition;
- do not treat BEC as a site series;
- label any rule-based assignment provisional.

## Phase F — SDMD/AU Explorer

After Phase C. The extension must consume corrected curves and the capacity
envelope, not the old ICH-default trajectories.

## Claim boundary

No AAC, legal-compliance, or calibrated-mortality claim is made until the
corresponding phase is complete and reviewed.
