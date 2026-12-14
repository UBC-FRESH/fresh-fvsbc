# FVS mortality calibration evidence

This directory holds **aggregate, non-site-identifying** evidence for the
IDFdk/IDFxm FVS-BC mortality and maximum-BA calibration plan.

Six site-level tables are **withheld from the repository** because they carry raw BC PSP
site identifiers, which this repository must not track (`tests/test_site_ids.py`):
`kc-recruitment-690-b28-200y.csv`, `kc-recruitment-mix400-200y.csv`,
`kc-recruitment-mix400-b28-200y.csv`, `kc-recruitment-prototype-200y.csv`,
`kc-recruitment-prototype-400-200y.csv` and `kc-ws4-candidate-targets.csv`. They are kept
under `data/private/fvs-mortality-calibration/`, which git ignores.

- Plan and full assumptions register:
  `../../plans/fvs-mortality-calibration-idf.md`
- BEC / maximum-BA audit (critical finding):
  `fvsbc-bec-capacity-audit.md`
- Audit test results:
  `fvsbc-bec-audit-results.csv`
- KC 1993–2013 BEC comparison:
  `kc-backtest-bec-comparison.csv`
- Six-AU corrected-BEC diagnostic:
  `kc-becfix-six-au-summary.csv`
- Full six-AU old-vs-new no-cut comparison:
  `kc-au-becfix-old-vs-new.csv`
- Managed old-vs-new comparisons:
  `kc-managed-low-old-vs-new.csv`, `kc-managed-moderate-old-vs-new.csv`
- Multi-entry first-entry comparison:
  `kc-multientry-low-first-entry-old-vs-new.csv`
- Explicit `BAMAX 53` sensitivity:
  `kc-au-bamax53-sensitivity.csv`
- 24-plot corrected-BEC 200-year summary:
  `kc-psp-200y-becfix-summary.csv`
- 24-plot corrected-BEC 1993–2013 validation summary:
  `kc-psp-1993-2013-becfix-summary.csv`
- Tree-level survival target note:
  `tree-survival-targets.md`
- Tree-level target table:
  `tree-mortality-targets-idf.csv`
- BEC × species totals:
  `tree-mortality-overall-idf.csv`
- Preliminary survival model:
  `tree-survival-model.md`
- Survival model coefficients and predictions:
  `tree-survival-model-coefficients.csv`,
  `tree-survival-model-predictions.csv`,
  `tree-survival-model-observed-vs-predicted.csv`
- Survival model comparison and TSA holdout:
  `tree-survival-model-comparison.csv`,
  `tree-survival-model-tsa-holdout.csv`
- Survival model temporal holdout:
  `tree-survival-temporal-validation.csv`,
  `tree-survival-temporal-validation.json`
- Calendar-year-term temporal test:
  `tree-survival-temporal-year-term.csv`,
  `tree-survival-temporal-year-term.json`
- Long-run structural decision:
  `fvs-long-run-structural-limit.md`
- State-graph validator result:
  `kc-state-graph-mix400-b28-validation.json`
- Selection prototype yield diagnostic:
  `kc-selection-prototype-yield.md`
- Rejected toy even-flow LP:
  `kc-evenflow-lp-prototype.json`,
  `kc-evenflow-lp-stages.csv`
- Mortality-scenario planning range:
  `kc-mortality-scenarios.csv`
- Candidate ws4 integration test:
  `kc-ws4-candidate-optimization.md`,
  `kc-ws4-candidate-optimization.json`,
  `kc-ws4-candidate-targets.csv`
- Recruitment prototype curves:
  `kc-recruitment-prototype-200y.csv`,
  `kc-recruitment-prototype-400-200y.csv`,
  `kc-recruitment-mix400-200y.csv`,
  `kc-recruitment-mix400-flags.csv`,
  `kc-recruitment-mix400-b28-200y.csv`,
  `kc-recruitment-mix400-b28-flags.csv`,
  `kc-recruitment-690-b28-200y.csv`,
  `kc-state-graph-mix400-b28-flags.csv`,
  `kc-state-graph-mix400-b28-valid-nodes.csv`,
  `kc-state-graph-mix400-b28-valid-edges.csv`,
  `kc-state-graph-mix400-b28-validation.json`
- Provisional FVS calibration candidate:
  `fvs-calibration-candidate.md`,
  `kc-fvs-calibration-candidate.json`,
  `kc-fvs-calibration-validation-summary.csv`,
  `kc-fvs-calibration-tsa-validation.csv`,
  `kc-fvs-candidate-200y-envelope.csv`,
  `kc-fvs-candidate-managed-envelope.csv`,
  `kc-psp-qmd-tph-envelope.csv`,
  `kc-fvs-candidate-no-cut-flags.csv`,
  `kc-fvs-candidate-managed-flags.csv`,
  `kc-candidate-state-graph-flags.csv`
- Aggregate envelope/mortality table:
  `ba_envelope_and_mortality_by_bec.csv`

The site-level PSP extracts used to build the aggregate table remain in the
private working area and are not published here.

No calibration claim is made by these files. They are inputs to the plan.
