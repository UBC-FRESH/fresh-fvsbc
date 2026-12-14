# FVS-BC mortality calibration for IDFdk/IDFxm

**Status:** BEC audit complete; code fix in KC PR #128 (CI green, awaiting
merge). Full KC/GL reruns and mortality calibration remain. No calibration has
been claimed or implemented by this document.
**Date:** 2026-11-02
**Scope:** FVS-BC mortality and maximum-density behaviour for even-aged IDFdk
and IDFxm stands, with the immediate purpose of flagging or correcting
projections that pass through the local basal-area envelope.
**Reviewers intended:** Peter Marshall, Valerie Lemay, Bianca Eskelson, Don
Robertson, and any FVS-BC maintainer asked to accept a parameter set.
**Related plan:** `ws4/notes/plans/ws4-sdmd-au-explorer.md`

This is an internal working note. It cites third-party FVS and BC government
sources; it does not reproduce their full tables or text. Get the cited source
before quoting a coefficient or a default value in a public report.

---

## 1. The problem in one page

The KC 200-year FVS-BC run reaches approximately:

- **77.1 m²/ha basal area**
- **43.0 m top height**
- **~1,290 TPH**
- **28.5 cm QMD**
- **1,173.6 m³/ha**

That point is not a 2026 stand. It is an FVS no-cut projection many decades
beyond the inventory date, and it is outside every local IDFdk/IDFxm
observation available to us.

The first diagnostic is now answered: the existing KC runs are **not IDFdk3 or
IDFxm runs at all**. They write `STDINFO ("712", "CHS131")`; FVS-BC parses that
as an invalid BEC string and falls back to **ICHmw2/01**, whose default maximum
BA is **89 m²/ha**. That is why a no-cut run can sail to 77–81 m²/ha. With a
correct IDFdk3 code, the same synthetic stand stops near **52 m²/ha**. See §5.3
and `notes/reference/fvs-mortality-calibration/fvsbc-bec-capacity-audit.md`.

So the plan has two tracks, in this order:

1. **Fix the BEC/site-series code and capacity constraint.** Establish the
   correct region + BEC + site series for each KC plot/AU, whether
   `BAMAX`/`SDIMAX` bind as expected, and whether the IDFxm default (25–40
   m²/ha) should be replaced by a PSP-derived value.
2. **Mortality calibration on PSP remeasurements.** Only after the BEC fix,
   fit mortality behaviour to observed IDFdk/IDFxm tree survival and stand
   change, with independent validation and explicit uncertainty. Do not
   calibrate to the desired 200-year trajectory.

A capacity cap alone is not a mortality calibration. A mortality multiplier
alone is not a carrying-capacity model. Both are needed, and the distinction
must be kept in the notes and the model metadata.

---

## 2. Terms used, and terms not used

| Term | Meaning in this plan |
|---|---|
| **Calibration** | Parameters fitted on a defined training set and evaluated on independent sites/times. |
| **Tuning** | Iterative adjustment judged against the same data used to adjust it. Not a validation claim. |
| **Constraint** | A cap or plausibility envelope applied to output, e.g. `BAMAX` or a post-run flag. |
| **Validation** | Evaluation on data not used to fit the parameter set, ideally whole sites or whole TSAs. |
| **Envelope** | Empirical upper range of observed BA; not a claim that the true biological maximum is known exactly. |
| **Max BA culmination** | The upper BA level at which a stand's gross growth is approximately balanced by mortality; in practice estimated from SDMDs, long remeasurements, or an upper quantile of PSP BA. |
| **Plausibility flag** | A warning that an FVS trajectory is outside the local envelope; it is not proof that FVS is wrong at that point. |

I will not use “calibrated” for a parameter set that has only been fitted to
the same 24 KC plots and never tested elsewhere. The existing KC v1 parameter
set is a **tuned sensitivity**, not an independent calibration.

---

## 3. Data sources

### 3.1 Primary PSP data

All in the private PSP snapshot used on 2026-10-27. This note refers to the
snapshot as `$WS4_PSP_DIR`; the actual machine path is not recorded here.
These are the FAIB ground-sample/PSP compilations.

| File | Role | Records / size | SHA-256 |
|---|---|---:|---|
| `faib_header.csv` | Site-level BEC, TSA, coordinates, ownership | 7,341 sites | `f029e21c149079036683ad65acf03b74975952d945926d1d3d607047079ea8b2` |
| `faib_sample_byvisit.csv` | Visit date, measurement year, sample type, period | 23,956 visits | `9b6db29182c4509d526ef16c06fb03f6cd9959ccf0125099af055e7e52fece60` |
| `faib_plot_header.csv` | Plot area, BAF, plot weight | 24,974 plot records | `dcb206e5c70acc449a2371b1799ee915474b72cb9b200659e4905826b45514ae` |
| `faib_tree_detail.csv` | Tree-level live/dead, DBH, height, expansion, volume | 3,217,648 data rows; 706 MB | `d9f609cd42dd32d0d9e3cac19a6b654771ad2b1e2642c97452a6328143a4c910` |
| `faib_compiled_spcsmries_siteage.csv` | Species/site-age summaries; site index | 6.3 MB | `15e81a9c777ff472805b8464f7582ac9099bd00ee6f7e1d34b72671f5c5a4ef5` |
| `PSP_data_dictionary_2026Apr20.xlsx` | Official attribute definitions | version 2026-04-20 | `beda1c2a523a6495de92aad97b1b1a8f548548599c15d87fe0df07d4696ee6a1` |

Important dictionary facts:

- `PHF_TREE` is the per-hectare expansion factor. For variable plots it already
  includes `TREE_WT * PLOT_WT`; for fixed plots it is `1 / plot area * TREE_WT`.
- `TREE_WT` is 1 normally, 0 for dropped/walkthrough trees, 2 for double-counted
  trees.
- `BA_TREE` is tree basal area in m², including bark.
- `LV_D` is `L` live or `D` dead.
- `VOL_MER` is gross merchantable volume per tree (m³), stump 30 cm, 10 cm top.
- `BEC_ZONE`, `BEC_SBZ`, `BEC_VAR` are from a spatial overlay of the BCGW BEC
  layer, not necessarily field-verified.

### 3.2 Derived data used for this plan

Private, site-level derived tables remain in the private working area:

- `idf_dk_xm_plot_summaries.csv` — 1,502 visit-level plot summaries.
- `idf_dk_xm_intervals.csv` — 945 remeasurement intervals; contains site IDs.

Publishable aggregate table:

- `ws4/notes/reference/fvs-mortality-calibration/ba_envelope_and_mortality_by_bec.csv`

It contains **no site identifiers** and should be the table cited in reports.

### 3.3 FVS-BC variant and FVS documentation

| Document | Use | Reference note |
|---|---|---|
| ESSA Technologies. 2011. *PrognosisBC Version 4.2 Draft Variant Description.* | IDF mortality table, maximum-BA table, model structure | Private reference library; cite Tables 3.20–3.21, pp. 34–37. |
| USDA Forest Service. *Essential FVS: A User's Guide.* | Mortality process; `BAMAX`, `SDIMAX`, `MORTMULT`, `FIXMORT` behaviour | Public FVS documentation; cite §§7.3.1–7.3.2. |
| USDA Forest Service. *FVS Keyword Reference Guide.* | Exact keyword fields and units | Public FVS documentation; cite `BAMAX`, `SDIMAX`, `MORTMULT`, `FIXMORT`, `STDINFO`. |
| BC Ministry of Forests. 1997. *How to use a stand density management diagram: getting the stand and site data.* ISBN 0-7726-3186-7. | SDMD interpretation and data requirements | Public BC government publication. |
| Farnden, C. 1996. Interior Douglas-fir SDMD, natural and planted, v1.10, 1996-02-26. | Self-thinning/density-management reference for interior Douglas-fir | One-page SDMDs; full BC-X-360 report not yet acquired. |
| Day, K. and L. Wood. 2024. *Silviculture and Best Management Practices for the Dry-Belt Douglas-fir Area in the Cariboo Forest Region. First Approximation.* March 7, 2024. | Local Gingrich chart built from ~275 IDFxm/dk3/dk4 plots; maximum observed BA; 65% and 35% lines | Public BC government PDF; Appendix 4, pp. 57–58. |
| Moss, I. and K. Day. 2019. *Managing IDF Forests in the Cariboo for resistant and resilient mule deer winter range: silviculture prescriptions and stand dynamics.* Contract report, Cariboo Region, MFLNRORD. | Original source of the Gingrich chart; not yet obtained | Cited in Day and Wood 2024, p. 37 and Appendix 4. |

The published 1-page Farnden SDMDs are **not** the full 41-page BC-X-360 report.
They can support a species-level self-thinning line, but not a BEC-specific
maximum-BA table. The full report or equations must be obtained before using
Farnden numerically.

### 3.4 Current FVS-BC run provenance

From the existing KC runs:

- `fresh_fvsbc_version`: `0.20.0`
- `pyfvs_commit`: `e95172b`
- `fvs_source_commit`: `ef5fa847`
- variant: `BC`
- random seed: `1`

Any calibration must record the same fields, plus the keyword hash and tree-list
hash. A parameter set is not reproducible without the FVS source commit.

---

## 4. What the PSP data actually contain

### 4.1 Sample sizes

The BEC field is built as `BEC_ZONE + BEC_SBZ + BEC_VAR`, with the numeric
variant stripped of `.0`.

| BEC | Sites | Visits | Intervals | Sites with ≥2 visits |
|---|---:|---:|---:|---:|
| IDFdk (no variant) | 11 | 30 | 19 | 8 |
| IDFdk1 | 60 | 232 | 170 | 58 |
| IDFdk2 | 127 | 483 | 353 | 124 |
| **IDFdk3** | **242** | **540** | **298** | **161** |
| IDFdk4 | 28 | 37 | 9 | 7 |
| IDFdk5 | 22 | 96 | 66 | 20 |
| **IDFxm** | **54** | **84** | **30** | **25** |
| **Total** | **544** | **1,502** | **945** | **403** |

Notes:

- The interval table has 416 site–plot combinations, but only 403 unique sites
  because some sites have more than one plot.
- Median interval is 10 years; range is 2–34 years; years span 1922–2024.
- **IDFxm is small.** Thirty intervals from 25 sites are enough for a weak
  prior or external test, not for a species-by-size mortality curve with many
  parameters.
- **IDFdk4 and IDFdk5 are also small** in this extract. Do not present them as
  calibrated.

### 4.2 Basal-area envelope from all visits

BA is computed as `sum(BA_TREE * PHF_TREE * TREE_WT)` over live trees with
`PHF_TREE > 0`. This is the same definition used in the interval table.

| BEC | Mean BA | Median BA | p90 | p95 | p99 | Max | Mean TPH | Mean volume |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| IDFdk1 | 25.5 | 26.0 | 39.0 | 40.5 | 45.0 | 46.5 | 1,729 | 138.4 |
| IDFdk2 | 30.1 | 29.6 | 43.9 | 48.5 | 55.2 | 60.2 | 1,668 | 187.9 |
| **IDFdk3** | **26.8** | **26.1** | **43.6** | **47.5** | **54.1** | **63.7** | **2,820** | **134.2** |
| IDFdk4 | 20.2 | 20.8 | 29.8 | 40.3 | 51.3 | 52.4 | 2,605 | 86.9 |
| IDFdk5 | 21.7 | 23.5 | 32.5 | 34.2 | 36.0 | 37.4 | 1,261 | 132.6 |
| **IDFxm** | **27.9** | **30.4** | **42.5** | **44.5** | **52.9** | **53.8** | **2,672** | **123.6** |
| IDFdk (no variant) | 26.5 | 25.3 | 52.8 | 54.1 | 55.1 | 55.5 | 974 | 211.5 |

Interpretation:

- The local **IDFdk3 p99 is 54.1 m²/ha**, the maximum is **63.7 m²/ha**.
- The local **IDFxm p99 is 52.9 m²/ha**, the maximum is **53.8 m²/ha**.
- The FVS 77.1 m²/ha point is above the maximum observed in either subzone.
- The published FVS-BC default IDFdk3 max BA is **53 m²/ha**, close to the
  empirical p99. That makes the 77 m²/ha result more suspicious, not less.
- The 63.7 m²/ha IDFdk3 maximum is an outlier relative to the p99. It should be
  treated as an upper-bound observation, not as a new target.

### 4.3 Remeasurement mortality targets

Mortality is defined as a tree that was **live at the first visit** and **dead
at the second visit** with a matching `TREE_NO`. Dead BA is the initial live BA
of those trees; dead TPH is the final expanded TPH. Rates are annualized over
the interval.

| BEC | Intervals | Median BA mortality | p95 BA mortality | Median TPH mortality | p95 TPH mortality | Median net BA change | Median gross BA |
|---|---:|---:|---:|---:|---:|---:|---:|
| IDFdk1 | 170 | 0.29%/yr | 2.37% | 0.49%/yr | 2.68% | +0.459 m²/ha/yr | +0.538 |
| IDFdk2 | 353 | 0.44% | 2.73% | 0.83% | 2.87% | +0.363 | +0.551 |
| **IDFdk3** | **298** | **0.43%** | **5.93%** | **0.63%** | **5.14%** | **+0.326** | **+0.519** |
| IDFdk4 | 9 | 0.40% | 0.89% | 0.47% | 3.02% | +0.458 | +0.524 |
| IDFdk5 | 66 | 0.97% | 2.76% | 1.63% | 3.72% | +0.160 | +0.345 |
| **IDFxm** | **30** | **0.34%** | **1.24%** | **0.90%** | **3.93%** | **+0.380** | **+0.540** |

Ten-year mortality probability (from TPH rates):

| BEC | Median | p90 | p95 | Max |
|---|---:|---:|---:|---:|
| IDFdk3 | 6.1% | 32.4% | 41.0% | 63.9% |
| IDFxm | 8.6% | 27.0% | 33.0% | 40.2% |

These are **stand-level** targets. They mix background mortality, density
mortality, insects, drought, wind, and possibly unrecorded disturbance. They are
not yet a species-specific mortality model.

### 4.4 Independent local anchor: the Moss–Day Gingrich chart

The Day and Wood (2024) dry-belt BMP reproduces a Moss–Day Gingrich chart titled
**“Gingrich Chart: Interior Douglas-fir IDFdk3 01 Site Series”** (Appendix 4,
p. 57–58; Figure 6). It was built from approximately **275 growth-and-yield
plots throughout IDFxm, IDFdk3, and IDFdk4**.

Reading the chart:

- maximum BA observed: approximately **66 m²/ha**
- 65% of maximum (onset of competition-induced mortality): approximately
  **43 m²/ha**
- 35% of maximum (onset of crown closure): approximately **23 m²/ha**

These values are hand-read from the figure, not tabulated. The uncertainty is
at least ±1–2 m²/ha. They must be confirmed with Ian Moss or Ken Day before
being used as a hard threshold.

This anchor is important because it is independent of our PSP compilation and
because it is local. It supports an envelope of roughly **53–66 m²/ha** for
IDFdk3, not 77.

---

## 5. What FVS-BC is actually doing

### 5.1 Base mortality

The FVS-BC IDF variant uses:

- a **logistic mortality model for hardwoods**;
- a **tabular annual mortality model for conifers**;
- a maximum-BA modifier that adds mortality smoothly as the stand approaches
  the variant/site-series maximum.

The tabular annual mortality coefficients are in Table 3.20 of the 2011
variant description. The table is a lookup by species, stand BA class, and DBH
class; values are annual percent (1.0 = 1%/year). I am not reproducing the
full table here. The source table must be transcribed into a machine-readable
form and checked against the PDF by a second person before fitting.

The key comparison that motivated this plan:

- FVS-BC Douglas-fir, 30–40 m²/ha stand BA and 10–25 cm DBH: **0.443%/year**.
- Observed IDFdk3 median BA mortality: **0.43%/year**.

The base rate is therefore close to the observed median at ordinary density.
The suspected failure is not “background mortality is always wrong”; it is
that the rate does not rise enough near the maximum BA, or that the maximum-BA
modifier is not active. That distinction must be tested, not assumed.

The full table covers western white pine, western larch, Douglas-fir, grand
fir/subalpine fir, western hemlock, lodgepole pine, Engelmann spruce, and
ponderosa pine.

### 5.2 Maximum-BA table

FVS-BC Table 3.21 gives maximum BA by IDF variant and site series. The entries
that matter here are:

- **IDFdk3: 53 m²/ha** (published default).
- **IDFxm: not listed**; it must be assigned explicitly.
- Other IDF variants have their own values in the table; they are not needed
  for the first calibration but should be transcribed for the all-BEC validator.

The table is from the 2011 draft variant description. Current FVS-BC code may
differ; the current variant source/version must be checked before treating 53
as the default. But the published number is a strong benchmark and a testable
hypothesis.

### 5.3 Audit result: the current runs are not IDFdk3/IDFxm

The diagnostic was run on 2026-11-02. The answer is not “the mortality model is
too weak.” It is a BEC-code error.

The KC runbooks use:

```text
STDINFO   712       CHS131    ...
```

FVS-BC echoes:

```text
STDINFO    BEC=ICHmw2/01
MAXIMUM BASAL AREA FOR ICHmw2/01 IS SET BY DEFAULT TO: 89.0 SQ M/HA.
```

The BC variant concatenates `STDINFO` fields 1 and 2 and parses the result as
`region + zone + subzone + /site-series`. It requires a region token
(`CAR`/`KAM`/`NEL`) and a `/series` suffix. `712CHS131` contains neither, so
the parser falls back to its documented default, **ICHmw2/01**.

The working form is:

```text
STDINFO   CAR       IDFdk3/01 60        200       35        16
STDINFO   CAR       IDFxm/01  60        200       35        16
```

Correcting the code changes the synthetic 200-year result from **81.5 m²/ha**
to **52.3 m²/ha** for IDFdk3. The same test with the real 1993 KC tree list
(`KC_IDFdk3_FDI_M__4024754-PSP1`, no cut, no calibration) changes from
**77.4 m²/ha** to **49.6 m²/ha**. The legacy 77.4 reproduces the disputed KC
trajectory; the corrected run removes it. Full evidence and source references
are in
`notes/reference/fvs-mortality-calibration/fvsbc-bec-capacity-audit.md`.

Consequences:

- Every KC FVS-BC result using `("712", "CHS131")` is an **ICHmw2/01**
  trajectory, not IDFdk3/IDFxm.
- The Gavin/GL FVS library uses the same placeholder, so it is also
  **ICHmw2/01**, not the Gavin SBS/ICH target BEC.
- The existing KC and GL 200-year curves, calibrated curves, multi-entry runs,
  cohort graphs, and schedules must be marked **superseded** until rerun with a
  valid BEC code.
- The existing KC v1/v2c calibration is not evidence about IDFdk3 mortality;
  it was fitted while the projection used the wrong maximum-BA envelope. That
  explains the lodgepole pine `MORTMULT = 8.0` bound failure.
- The published IDFdk3 default of 53 m²/ha is real and active once the BEC code
  is correct.
- The IDFxm defaults are 25–40 m²/ha depending on series, far below the PSP
  p99 of 52.9/max 53.8. A six-AU corrected-BEC diagnostic showed
  `KC_IDFxm_FDI_H` reaching 57 m²/ha against a 30 m²/ha default, so the default
  did not bind. Explicit `BAMAX` and a capacity decision are required. This is
  a separate question from the parsing bug.

The remaining questions are:

1. Which site series is correct for each KC plot/AU?
2. Should IDFxm use the FVS default (25–40) or a PSP-derived `BAMAX` (53–54)?
3. Does the installed FVS-BC at `ef5fa847` match the inspected `main` tree?
4. Which other runbooks use the same placeholder?

Those are open decisions, not reasons to skip the fix.

### 5.4 Keyword mechanics

From the FVS keyword guide and Essential FVS:

- `BAMAX` modifies the maximum density and associated mortality for the stand.
  If `BAMAX` is set, it sets SDI maximum from BA maximum and any additional
  `SDIMAX` keywords are ignored.
- **BC `BAMAX` input is m²/ha, not ft²/ac**, despite the generic FVS keyword
  guide. The BC source converts it to ft²/ac internally and echoes `SQ M/HA`.
  Use `BAMAX 53` for 53 m²/ha. Do not write `231`.
- `SDIMAX` sets species-level maximum SDI. If `BAMAX` is not set, FVS uses
  species SDI maximums.
- FVS monitors stand SDI. Density-dependent mortality generally begins above
  about **55% of maximum SDI**. When QMD is small, mortality is SDI-mediated;
  when QMD is large, it is mediated by maximum BA.
- `MORTMULT` multiplies predicted mortality for a species/date/DBH range. It
  cannot create mortality where the base rate is zero, and it applies the same
  multiplier across the specified range.
- `FIXMORT` can replace, add to, take the maximum of, or multiply the predicted
  mortality, depending on field 6. It is a blunt instrument and should be used
  for diagnostics or bounding, not as the final calibration.
- `MORTMSB` (mature stand boundary) is not listed for the BC variant in the
  keyword guide. Do not rely on it without verifying the BC variant supports it.
- `BAMAX`/`SDIMAX` are site-capacity parameters, not mortality-rate parameters.
  Changing them changes the density at which mortality rises; it does not
  calibrate background mortality.

The exact syntax and units must be verified against the FVS keyword guide and a
minimal test run before being used in a calibration script. The BC variant
differs from the generic guide on `BAMAX` units; the variant-specific behaviour
wins.

---

## 6. Existing KC calibration: what it does and does not prove

**The existing KC FVS-BC runs used the wrong BEC.** They wrote
`STDINFO ("712", "CHS131")`, which FVS-BC resolves to **ICHmw2/01**, not
IDFdk3/IDFxm. The audit is in §5.3 and
`notes/reference/fvs-mortality-calibration/fvsbc-bec-capacity-audit.md`.
Everything below is therefore a record of a sensitivity run under an ICH
default maximum-BA envelope, not a KC IDF calibration. It must be rerun after
the BEC code is fixed.

The existing KC work is in:

- `runbooks/fvs_calibrate_afrf_kc_psp.py`
- `runbooks/fvs_validate_afrf_kc_psp.py`
- `ws4/kc_psp_calibration/calibration_parameters_faib_v2c.json`
- `notes/reports/kc-au-calibrated-sensitivity.md`

The v2c parameter set:

| Group | BAIMULT | MORTMULT |
|---|---:|---:|
| FD | 1.20 | 2.80 |
| SE | 1.3948 | 3.8261 |
| PL | 1.00 | **8.00** |
| HW | 1.00 | 1.2012 |

Observations:

- **PL is at the upper bound (8.0).** A parameter at its bound is a failure
  signal, not a calibration success. The model could not match the observed
  lodgepole pine trajectory within the allowed multiplier range.
- The fit used **24 KC PSP plots**, 1993–2013, and no independent sites.
- The 2024 temporal check shows the calibrated model has BA bias
  **−2.59 m²/ha** and TPH bias **−70.8 TPH**; the uncalibrated model has BA bias
  **+0.83 m²/ha** and TPH bias **+201.3 TPH**. Calibration improved TPH but
  overcorrected BA.
- The 92-plot FAIB validation shows calibrated BA bias **−0.21 m²/ha**, TPH
  bias **−6.0 TPH**; uncalibrated BA bias **+5.16 m²/ha**, TPH bias
  **+380 TPH**. This is encouraging but still not a whole-site independent
  validation, and it mixes IDF variants.
- The calibrated 200-year AU mean BA is about **50.7 m²/ha** at year 200,
  versus **73.2 m²/ha** uncalibrated. The calibrated maximum still reaches about
  **60 m²/ha** in at least one AU, and PL remains at the bound.

Conclusion: the existing calibration is useful evidence that mortality
multipliers can move the trajectory, but it is not a defensible IDFdk/IDFxm
mortality calibration. It should be retained as a sensitivity and explicitly
labelled as such.

---

## 7. Calibration design

### Stage 0 — Freeze and audit

1. Freeze the PSP snapshot and record checksums (already in §3.1).
2. Record FVS-BC version, FVS source commit, pyfvs commit, keyword hashes.
3. Run a minimal synthetic stand to test:
   - no `BAMAX`, no site series;
   - explicit `BAMAX 53`;
   - explicit `BAMAX 53` + valid IDFdk3 site-series code;
   - explicit `SDIMAX` instead of `BAMAX`;
   - long cycle vs short cycle.
4. Compare the resulting BA asymptote to 53. This establishes whether the
   default table is active.
5. Inspect the current FVS-BC source for the IDF maximum-BA table and the
   `STDINFO` site-series lookup. Record file/line references. If the code is
   not available, ask Don Robertson or the maintainer.

**Stage 0 result (2026-11-02):** complete for the parsing/default question.
The legacy `("712","CHS131")` string falls back to ICHmw2/01 (max BA 89);
`("CAR","IDFdk3/01")` resolves to IDFdk3/01 (max BA 53). Synthetic 200-year
max BA: 81.5 m²/ha legacy, 52.3 m²/ha corrected. Real KC case: 77.4 legacy,
49.6 corrected. Full evidence:
`notes/reference/fvs-mortality-calibration/fvsbc-bec-capacity-audit.md`.
Code fix: KC PR
[#128](https://github.com/UBC-FRESH/femic-afrf-knifecreek-instance/pull/128);
CI green.

Still open: the correct site series for each plot/AU, the IDFxm capacity target,
and the source check against pinned commit `ef5fa847`.

**Deliverable:** `fvsbc-bec-capacity-audit.md` with a yes/no answer and the exact
keyword/site-series combination that activates the cap. The file is written;
the per-AU site-series decision is still open.

### Stage 1 — Build analysis tables

1. Build visit-level plot summaries from tree detail:
   - live BA, TPH, volume, QMD, top height;
   - species composition;
   - BEC, TSA, plot design, DBH limit, measurement year.
2. Build interval table:
   - consecutive visits per site–plot;
   - 2–40 year intervals;
   - newly dead trees by matching `TREE_NO`;
   - dead BA/TPH; net and gross BA change.
3. Build tree-level survival table:
   - one row per live tree at interval start;
   - status at end: live, dead, missing;
   - predictors: species, DBH, relative DBH, crown ratio, BA, BAL, SDI,
     relative density, BEC, TSA, interval length.
4. QA checks:
   - BA recomputed from tree list matches compiled summaries where available;
   - no negative BA/TPH;
   - no duplicate tree IDs within a visit;
   - dead trees have plausible DBH;
   - intervals with harvest, fire, or insect damage flagged if data allow;
   - compare KC 1993–2013 to known values.
5. Freeze the analysis tables and checksums.

**Deliverable:** data dictionary and QA report; no model fitting yet.

### Stage 2 — Baseline FVS backtest

For each PSP interval:

1. Initialize FVS from the first measurement's tree list.
2. Grow to the second measurement with no cut and no calibration.
3. Compare observed vs predicted:
   - BA, TPH, QMD, top height, volume;
   - annual BA mortality, TPH mortality;
   - species composition.
4. Stratify by:
   - BEC (dk3, xm, other dk);
   - BA class (low, medium, high, near-envelope);
   - DBH class;
   - species group;
   - TSA;
   - interval length.
5. Identify where the model fails:
   - too little mortality at high BA;
   - too much/too little background mortality;
   - growth compensation after mortality;
   - species-specific bias;
   - site-series/default-cap issue.

**Preliminary result (2026-11-02):** the first runbook patch was checked on one
real AU (`KC_IDFdk3_FDI_H`, one FAIB plot, site series `01`). FVS now echoes
`BEC=IDFdk3/01` and max BA 53; the 200-year curve tops out at **52.0 m²/ha**,
not 77. The site series is still a diagnostic default, not a plot claim.

A six-AU, 28-plot diagnostic with the corrected BEC gives 200-year volumes of
**353–589 m³/ha**, versus **750–1,232 m³/ha** on the old ICH-default curves.
The old curves are not usable for KC AAC work. The managed curves are
**30–45% lower** and the first multi-entry volume is **25–40% lower**. This is a
diagnostic, not the production rerun: no calibration, no-cut (or one entry),
site series `01` for every plot.

An explicit `BAMAX 53` m²/ha sensitivity brings the IDFxm H/L/M AUs to
49.2/45.2/51.7 m²/ha and 200-year volumes of 621.6/532.2/635.3 m³/ha. It also
leaves the IDFdk3 AUs essentially unchanged. This is the current best
plausibility cap, not a calibrated parameter.

The 24 KC plots were backtested 1993–2013 with no calibration. Legacy `712/CHS131`: 2013 BA bias +1.04 m²/ha,
BA MAE 3.94, TPH bias +421.8, TPH MAE 514.6. Corrected `CAR/IDFdk3/01`:
BA bias −1.29 m²/ha, BA MAE 2.96, TPH bias +249.5, TPH MAE 421.5. The BEC fix
reduces the TPH overshoot but does not remove it; that residual is the mortality
calibration target. The plots are uneven-aged and all assigned `IDFdk3/01` in
this preliminary run, so it is not validation.

**Deliverable:** baseline validation report and residual plots. This is the
reference against which any calibration is judged.

### Stage 3 — Empirical mortality model

Fit a transparent model to the tree-level survival data:

- annual mortality probability;
- logistic or complementary log-log link with `log(interval)` offset;
- species group;
- DBH class or spline;
- relative density / SDI;
- BAL / competition;
- BEC and TSA;
- random effect for site/plot, or cluster-robust standard errors.

Start simple:

1. Species group + DBH class + BA class.
2. Add relative density and BAL.
3. Add BEC (dk3 vs xm) and TSA.
4. Test interactions only where sample size supports them.
5. Check calibration and discrimination; report confidence intervals.

Do **not** use a black-box model as the final target. The purpose is to
understand which strata FVS gets wrong and to define defensible multipliers.

**Preliminary result (2026-11-02):** the tree-level survival table is built
from 328 IDFdk3/IDFxm intervals, 186 sites, and 46,756 live tree records
(5,988 deaths, 922 missing). Overall annual mortality: IDFdk3 FD 0.58%,
PL 3.15%, HW 2.65%, SE 1.06%; IDFxm FD 0.93%, PL 4.61%. The FVS base FD rate
at 30–40 m²/ha and 10–25 cm is 0.443%/yr versus observed 0.422%; the PL base
is 0.445% versus observed 4.49% at the same cell. The PL gap is real, but the
ratio is not constant by size/BA. See
`notes/reference/fvs-mortality-calibration/tree-survival-targets.md`.

**Preliminary model (2026-11-02):** a 14-parameter cloglog GLM with species,
log DBH, BA/10 and BA², IDFxm, and species-specific BA/DBH slopes is fitted to
45,834 tree records. It wins grouped site CV (log loss 0.4854) over a common-BA
model (0.4872) and a species×BA-class model (0.4878). At DBH 17 and BA 35,
predicted annual mortality is FD 0.36%, PL 6.51%, HW 2.81%, SE 1.44% in IDFdk3.
The model overpredicts overall mortality by about 18% (1.73% vs 1.47%). TSA
holdout: Williams Lake is nearly unbiased (1.44% vs 1.45%), 100 Mile House
overpredicts (2.01% vs 1.48%). This is a target model, not an FVS parameter set.
See `notes/reference/fvs-mortality-calibration/tree-survival-model.md`.

**Temporal holdout (2026-11-02):** mortality is not stationary. A model
trained on intervals ending ≤2004 predicts 1.04%/yr for 2008–2013, where the
observed rate is 1.67%; a model trained ≤2008 predicts 1.08% for 2013 versus
1.24% observed. Test log loss is 1.28 and 1.03. The early model
under-predicts later mortality by 35–40%. A linear year term does not fix it:
it over-predicts 2.75% vs 1.67% (2008–2013) and 6.27% vs 1.24% (2013).
Any long-run projection needs an era/disturbance scenario, not a fitted time
trend and not a fixed historical multiplier.

**Deliverable:** empirical mortality curves by species/size/density, with
sample sizes and uncertainty.

### Stage 4 — Capacity calibration

1. Decide the capacity target:
   - published FVS-BC default: 53 m²/ha for IDFdk3;
   - empirical p99: 54.1 m²/ha for IDFdk3, 52.9 for IDFxm;
   - empirical max: 63.7 for IDFdk3, 53.8 for IDFxm;
   - local Gingrich chart: ~66 m²/ha for IDFdk3.
2. Treat these as a **range**, not a point:
   - lower bound / default: 53;
   - central: 54–60;
   - upper bound: 63–66.
3. Run a sensitivity grid of `BAMAX` values, e.g. 53, 56, 60, 63, 66.
4. For IDFxm, use 53–54 unless a better local source is found; document that
   the published variant table has no IDFxm entry.
5. Evaluate:
   - 200-year no-cut BA asymptote;
   - time to reach 90% of cap;
   - mortality rate at cap;
   - volume asymptote;
   - species composition.
6. Select a **plausibility envelope**, not a single “true” cap:
   - warning above p99;
   - hard flag above max/literature;
   - never silently clip output.

**Deliverable:** `bamax_sensitivity.csv` and a recommendation with uncertainty.

### Stage 5 — Mortality calibration

Calibrate `MORTMULT` after the capacity audit, not before.

1. Fix growth multipliers (`BAIMULT`) to the existing validated values or
   re-estimate them separately. Do not tune growth and mortality together
   against the same BA trajectory; they are confounded.
2. Parameterize `MORTMULT` by species group and, only where sample size
   supports it, DBH class:
   - FD, SE, PL, HW;
   - small (<10 cm), medium (10–25 cm), large (>25 cm).
3. Bounds:
   - soft bounds 0.5–3.0;
   - hard bounds 0.25–4.0;
   - **no 8.0 bound**. If the optimum hits 4.0, stop and diagnose; a multiplier
     is not the right model.
4. Objective:
   - weighted squared log ratio of predicted/observed annual mortality by
     stratum;
   - plus BA/TPH trajectory error;
   - plus a penalty for deviation from 1.0;
   - weights chosen before fitting, not after looking at results.
5. Optimize with a derivative-free or Bayesian method; record every evaluation.
6. Check identifiability:
   - profile likelihood / posterior intervals;
   - correlation between `BAMAX` and `MORTMULT`;
   - sensitivity to interval length and plot inclusion.
7. If parameters hit bounds, reject the parameterization and move to a
   structural alternative:
   - species/size-specific multipliers;
   - explicit `FIXMORT` diagnostic;
   - source-code mortality modification, if justified and reviewed.

**Provisional candidate (2026-11-02):** `BAIMULT 1.3` all groups and
`MORTMULT` FD 1.2, SE 5.0, PL 10.0, HW 8.0. Tuned on the 24 KC plots, then
checked on 92 independent FAIB IDFdk3/IDFxm sites. On the 92 sites:
uncalibrated BA +1.12/TPH +280; old v2c with corrected BEC BA −8.47/TPH −310;
candidate BA −0.79/TPH +37.2. TSA split: 100 Mile House BA +0.45/TPH −4.2;
Williams Lake BA −1.87/TPH +73.6. 200-year no-cut max BA is 37–46 m²/ha with
explicit `BAMAX 53`; TPH is low at 180–291. Candidate managed GWM_LOW year 170
is 39.8–43.3 m²/ha and 441–533 m³/ha. However the candidate 200-year QMD is
45–58 cm versus a PSP p99 of 27 cm (IDFdk3) and 27 cm (IDFxm), and TPH is
180–291. The long-run QMD/TPH envelope fails. The candidate is therefore
**not adopted** for AAC; it is a short-term survival calibration and evidence
that PL mortality is too low. New `scripts/fvs_envelope.py` flags 83/126
no-cut and 93/108 managed rows, all on QMD; 57 and 70 exceed the observed
maximum. See
`notes/reference/fvs-mortality-calibration/fvs-calibration-candidate.md`.

**Deliverable:** calibrated parameter set with covariance/uncertainty and a
statement of what it does and does not fix.

### Stage 6 — Joint capacity–mortality calibration

Only after Stages 4 and 5:

1. Fit `BAMAX` and `MORTMULT` jointly with regularization.
2. Use a hierarchical structure:
   - global IDFdk3 parameters;
   - IDFxm as a weak group or separate intercept;
   - TSA random effects if supported.
3. Compare:
   - capacity-only;
   - mortality-only;
   - joint;
   - uncalibrated.
4. Use information criteria or cross-validated loss, not in-sample fit.

**Deliverable:** model comparison table; joint model only if it beats the
simpler alternatives out of sample.

### Stage 7 — Independent validation

Validation must be by **site**, not by interval, and preferably by TSA.

1. **Spatial holdout:** leave one TSA out (Williams Lake, 100 Mile House,
   Merritt, Kamloops, Okanagan, etc.) and predict its intervals.
2. **Subzone holdout:** fit on IDFdk3, test on IDFxm; and vice versa where
   sample size allows.
3. **Temporal holdout:** fit on intervals ending before 2000, test on later
   intervals.
4. **Site holdout:** 10-fold grouped by site; no site appears in both train and
   test.
5. Report:
   - mortality rate bias and RMSE by species/size/density;
   - BA, TPH, QMD, volume bias and RMSE;
   - calibration slope/intercept;
   - envelope exceedance rate;
   - uncertainty intervals.
6. Compare against:
   - uncalibrated FVS;
   - capacity-only;
   - existing KC v1/v2c;
   - a simple empirical model.

**Deliverable:** independent validation report. No calibration claim without
it.

### Stage 8 — Long-run plausibility, not long-run tuning

1. Run 200-year no-cut and managed scenarios from KC and GL initial
   conditions with the calibrated parameter set.
2. Check:
   - BA asymptote vs envelope;
   - volume asymptote vs local PSP volume range;
   - TPH/QMD trajectory;
   - species composition;
   - time to envelope;
   - sensitivity to `BAMAX`.
3. Do **not** adjust parameters to make the 200-year curve look nice. The
   200-year run is a plausibility test, not calibration data.
4. Mark every trajectory that exceeds the envelope as **flagged**, not
   “validated.”

**Result:** the 200-year candidate fails the QMD/TPH envelope. Decision: do
not use 200-year FVS curves as the KC long-run basis. Use FVS for 10–30 year
growth edges and a state-transition/recruitment model for the long run. See
`notes/reference/fvs-mortality-calibration/fvs-long-run-structural-limit.md`.

**Deliverable:** long-run plausibility report with flags.

### Stage 9 — Implementation and review

1. Put parameters in a versioned JSON file with:
   - parameter values and bounds;
   - training/validation split;
   - FVS version/commit;
   - data checksums;
   - objective and weights;
   - convergence diagnostics;
   - reviewer sign-off.
2. Add a CLI/runbook that reproduces the calibration from raw PSP data.
3. Add contract tests:
   - `BAMAX` actually binds in a synthetic high-density stand;
   - `MORTMULT` changes mortality in the expected direction;
   - no parameter at bound;
   - output envelope flags fire on the 77 m²/ha test case.
4. Add a post-run validator that reads FVS summary output and flags:
   - BA > p99;
   - BA > max/literature;
   - volume > local p99;
   - TPH/QMD outside plausible range.
5. Review with Marshall, Lemay, Eskelson, Robertson. Record disagreements and
   resolutions; do not hide them in code comments.

---

## 8. Parameter and prior decisions

| Parameter | Initial value / range | Rationale | Status |
|---|---|---|---|
| `BAMAX` IDFdk3 | 53 default; test 53–66 | published FVS-BC default; PSP p99 54.1; max 63.7; Gingrich ~66 | must audit |
| `BAMAX` IDFxm | 53–54 | no published variant entry; PSP p99 52.9, max 53.8 | assumption |
| `BAMAX` IDFdk2 | 60–89? | published default 89; PSP p99 55.2, max 60.2 | sensitivity only |
| `MORTMULT` FD | 0.5–4.0 | observed median near base rate; high-BA tail may need >1 | fit |
| `MORTMULT` SE | 0.5–4.0 | small samples; existing 3.83 | fit with caution |
| `MORTMULT` PL | 0.5–4.0 | existing 8.0 at bound; likely overfit | fit; reject bound |
| `MORTMULT` HW | 0.5–4.0 | small samples | fit with caution |
| `BAIMULT` | freeze at existing values | avoid growth/mortality confounding | fixed |
| `FIXMORT` | diagnostic only | not biologically responsive | not final |

No parameter is allowed to sit at a bound in the final set. If it does, the
model structure is wrong for the question, or the data do not identify the
parameter.

---

## 9. Assumptions register

These are the assumptions a reviewer should attack first. Each has a test or a
caveat.

### Data and measurement

**A1. BEC labels are adequate.**
`BEC_ZONE + BEC_SBZ + BEC_VAR` from the BCGW overlay is accurate enough to
separate IDFdk3 from IDFxm. Test: compare with plot coordinates and VRI BEC;
check known misclassifications; report confusion.

**A2. PSP plots represent the target stand population.**
PSPs are subjectively located and may over-represent older, accessible, or
merchantable stands. Test: compare BA/TPH/species distributions to VRI and to
the KC/GL inventories. Do not claim random representativeness.

**A3. No unrecorded stand-replacing disturbance.**
Intervals with fire, harvest, windthrow, or insect outbreak can masquerade as
mortality. Test: use available disturbance codes, owner/TSA notes, and
post-2000 mountain pine beetle history; flag or exclude suspected intervals.

**A4. Tree identities are consistent across visits.**
`TREE_NO` is assumed stable within site–plot. Test: duplicate IDs, missing
trees, renumbering, and trees that disappear without `LV_D=D`. Treat
“missing” separately from “dead”; do not count missing as dead.

**A5. Expansion factors are correct.**
`PHF_TREE` already includes `TREE_WT` and `PLOT_WT`. Test: recompute BA/TPH
from tree list and compare to compiled summaries where available; check fixed
vs variable plots.

**A6. BA is computed correctly.**
`BA = Σ BA_TREE × PHF_TREE` over live trees with positive expansion. This
excludes trees below the DBH limit. Test: compare to independent cruise/VRI
BA; check units.

**A7. Mortality is correctly identified.**
A tree is “dead” only if `LV_D=D` at the later visit and was live at the
earlier visit. Dead BA uses the initial live BA. Test: inspect tree-level
transitions; check salvage/removal codes.

**A8. Interval lengths are correct.**
`MEAS_YR` is used, not `PERIOD`, because some periods are nominal. Test:
compare `PERIOD` to year difference; flag discrepancies.

**A9. Intervals are not independent.**
Repeated intervals from the same site are correlated. Test: use site-level
bootstrap or mixed models; do not use naive standard errors.

**A10. Small-tree tally is excluded consistently.**
The tree detail may not include all small trees below the DBH limit. Test:
compare with `DBH_LIMIT_TAG` and `SAMPLE_BREAK_POINT`; state the lower limit.

### FVS and model structure

**A11. FVS-BC is an even-aged individual-tree model.**
It is not a selection-system model. KC is uneven-aged. Calibrating FVS on
uneven-aged KC plots does not make it a valid selection model. Test: separate
even-aged and uneven-aged plots; do not claim KC selection validation.

**A12. FVS-BC ignores site index in this context.**
The existing runbooks state this. Test: verify in the current variant
documentation/source; if site index is used, add it explicitly.

**A13. The 2011 variant table is still applicable.**
The current FVS-BC source may have changed the IDF maximum-BA table. Test:
inspect current source/version; run the `BAMAX` synthetic test; ask the
maintainer.

**A14. `BAMAX` is the right capacity knob.**
`BAMAX` is stand-level maximum BA; `SDIMAX` is species-level maximum SDI. Test:
compare both parameterizations; check that `BAMAX` overrides `SDIMAX` as
documented.

**A15. `MORTMULT` is a multiplier, not an additive rate.**
It cannot create mortality where base mortality is zero and applies uniformly
over the specified range. Test: run a zero-mortality synthetic stand; confirm
behaviour.

**A16. The FVS summary BA units are known.**
The summary may report ft²/ac; convert explicitly. Test: compare FVS BA to
the tree list calculation in m²/ha.

**A17. The FVS volume units are known.**
`mcuft` is not m³/ha. Convert explicitly and document the conversion. Test:
compare to tree-level `VOL_MER` sums.

**A18. A long cycle can overshoot the cap within a cycle.**
FVS applies mortality after growth. A 20-year cycle may exceed `BAMAX` and then
be pulled back. Test: compare 5-, 10-, and 20-year cycles; report the overshoot.

**A19. The maximum-BA modifier is active only above a density threshold.**
FVS density mortality starts around 55% of maximum SDI. Test: run a density
gradient and locate the inflection.

**A20. `FIXMORT` is not a calibration.**
It forces a rate and can hide the process failure. Test: use only as a bounding
diagnostic; never present it as the calibrated model.

### Envelope and inference

**A21. Observed maximum BA is not the biological maximum.**
PSPs are finite samples; the true maximum could be higher. Use p99 and max as
an envelope with uncertainty, not as a hard universal constant.

**A22. The Moss–Day chart is read correctly.**
The ~66 m²/ha value is hand-read from a figure. Test: obtain the underlying
data or digitize the vector figure; confirm with the authors.

**A23. IDFxm is data-poor.**
Thirty intervals/25 sites cannot support a rich separate model. Test: use
IDFdk3 to fit and IDFxm as external validation; or a hierarchical model with a
weak IDFxm prior.

**A24. IDFdk4/IDFdk5 are data-poor.**
Nine and 66 intervals, respectively. Do not present them as calibrated.

**A25. The envelope is stationary.**
Historical BA maxima may shift with climate, fire suppression, and management.
Test: split by era; report temporal drift; do not extrapolate a 1970s envelope
to 2100 without a caveat.

**A26. The PSP data are not a treatment experiment.**
Most plots are untreated; some may have had partial harvest or spacing. Test:
use treatment/history fields where available; otherwise flag.

**A27. Species composition is adequate.**
FVS species codes and PSP species codes are compatible after mapping. Test:
crosswalk table; check unidentified species (`OH`) share.

**A28. The target is mortality, not the 200-year curve.**
Calibrating to the 200-year BA asymptote would be circular. Test: hold out the
long-run runs from the objective; use them only for plausibility.

**A29. “Calibrated” requires independent validation.**
No independent validation, no calibration claim. Test: freeze the validation
split before fitting; do not change it after seeing results.

**A30. No legal/AAC claim.**
This work does not establish a legal order, a legal stand-structure map, or a
sustained AAC. Test: keep the model metadata explicit; do not feed the result
into compliance claims without the legal verification.

---

## 10. Known threats to validity

1. **Confounding growth and mortality.** `BAIMULT` and `MORTMULT` both change
   BA trajectories. Fix growth first or fit jointly with separate data.
2. **Small IDFxm sample.** A separate IDFxm curve will be unstable.
3. **Unrecorded disturbance.** Insect, fire, and drought mortality can be
   mistaken for density-dependent mortality.
4. **Site-series ambiguity.** `STDINFO` field 2 must resolve to a valid
   variant/site-series code; otherwise the maximum-BA table may not apply.
5. **Default-table version drift.** The 2011 table may not match current code.
6. **BA overshoot within long cycles.** Annual mortality can be correct while
   the end-of-cycle BA still exceeds the cap.
7. **Selection-system misuse.** FVS-BC is even-aged; KC is not.
8. **Envelope circularity.** If the envelope is derived from the same plots
   used to calibrate, it is not independent.
9. **Multiple comparisons.** Testing many species × size × density strata will
   produce false positives; pre-register the primary strata.
10. **Reviewer disagreement.** Record it; do not average it away.

---

## 11. Metrics and acceptance criteria

### Primary calibration metrics

- Annual mortality rate bias by species group and DBH class.
- BA and TPH trajectory bias/RMSE at the next measurement.
- Calibration slope and intercept for observed vs predicted mortality.
- Envelope exceedance rate (BA > p99, BA > max).
- Parameter-at-bound indicator.

### Suggested acceptance thresholds (to be agreed before fitting)

| Metric | Target |
|---|---|
| BA bias, independent sites | within ±3 m²/ha or ±10% |
| TPH bias, independent sites | within ±15% |
| Mortality rate slope | 0.8–1.2 |
| Mortality rate intercept | not significantly different from 0 |
| Parameters at bound | none |
| Envelope exceedance, 200-year no-cut | 0% above max; report p99 exceedance |
| Reproducibility | exact rerun from checksummed data and recorded FVS commit |

These are not universal truths; they are reviewable acceptance criteria. If the
model cannot meet them, report that rather than relaxing them silently.

---

## 12. Deliverables

1. `fvsbc-bec-capacity-audit.md` — does `BAMAX`/the default table actually bind?
2. `psp_idf_mortality_dataset.md` — data dictionary, QA, sample sizes.
3. `baseline_backtest.md` — uncalibrated FVS vs PSP intervals.
4. `empirical_mortality_model.md` — fitted survival model and curves.
5. `bamax_sensitivity.csv` — capacity grid and envelope.
6. `mortality_calibration.json` — parameter set with provenance and bounds.
7. `independent_validation.md` — spatial/temporal/subzone holdout results.
8. `long_run_plausibility.md` — 200-year flags, not tuning.
9. `reviewer_response.md` — issues from Marshall/Lemay/Eskelson/Robertson and
   how each was resolved.
10. A post-run validator that flags FVS output outside the envelope.

---

## 13. Reviewer checklist

For each reviewer, the questions I expect:

**Peter Marshall / Valerie Lemay**
- Is the mortality target estimand correct (tree survival vs stand BA change)?
- Are the intervals independent, and is the validation truly independent?
- Is the growth/mortality confounding handled?
- Is the maximum-BA envelope defensible, or is it circular?
- Are the FVS keyword mechanics and units correct?

**Bianca Eskelson**
- Is the statistical model identified?
- Are random effects / repeated measures handled?
- Are confidence intervals and prediction intervals reported?
- Is model selection pre-specified?
- Are the sample sizes adequate for the number of parameters?

**Don Robertson**
- Is the FVS-BC variant table still current?
- Does `BAMAX` behave as documented in the BC variant?
- Is `STDINFO` field 2 resolving to a valid site series?
- Is `MORTMULT` the right lever, or is a source-level mortality change needed?
- Is `MORTMSB` available in BC?

**All**
- What would falsify the calibration?
- What is the failure mode if the envelope is wrong?
- What is the claim boundary (no legal/AAC)?
- Can the result be reproduced from raw data and the recorded FVS commit?

---

## 14. Open decisions

1. Is the target **IDFdk3 only**, or **IDFdk3 + IDFxm**? Current evidence says
   fit on IDFdk3 and validate on IDFxm, then decide whether to pool. Per-plot
   site series is still unavailable: VRI has BEC but no site-series field, the
   BEC layer is polygon-only, and the Klinka table is not spatial. The P1.2a
   branch has the Klinka classification catalog, but the report says the
   georeferenced site maps are map-pocket sheets and a CD-ROM. The private
   OneDrive/DataLad mirror has 589 files and no site-series GIS layer. `01`
   remains diagnostic until that map is acquired.
2. Is the capacity target the **published 53**, the **empirical p99 54**, the
   **empirical max 63.7**, or the **Gingrich 66**? Recommendation: use 53 as the
   default, 54 as the central, 63–66 as the upper sensitivity, and report all.
3. Is the existing KC v2c parameter set allowed as a prior, or must it be
   re-fit from the IDFdk/IDFxm PSP data? Recommendation: use it only as a
   sensitivity, not as a prior.
4. Do we have permission/access to the Moss–Day 2019 report and the 275-plot
   data? If not, the Gingrich chart remains a hand-read anchor.
5. Does the current FVS-BC source expose the IDF maximum-BA table? If not, is a
   source change acceptable, or is `BAMAX` sufficient?
6. What is the acceptance threshold for “plausible” at 200 years? Recommendation:
   no trajectory above the empirical max; warnings above p99; never silently
   clip.

---

## 15. References

1. FAIB. PSP data compilation and data dictionary, version 2026-04-20.
   `PSP_data_dictionary_2026Apr20.xlsx`; files as listed in §3.1. Program page:
   https://www2.gov.bc.ca/gov/content/industry/forestry/managing-our-forest-resources/forest-inventory/ground-sample-inventories/permanent-sample-plot
2. ESSA Technologies Ltd. 2011. *PrognosisBC Version 4.2 Draft Variant
   Description.* Sections 3.11, Tables 3.20 and 3.21, pp. 34–37. BC government
   copy: https://a100.gov.bc.ca/pub/eirs/finishDownloadDocument.do?subdocumentId=14543
3. USDA Forest Service. *Essential FVS: A User's Guide to the Forest
   Vegetation Simulator.* Sections 7.3.1–7.3.2; `BAMAX`/`SDIMAX`/`MORTMULT`
   discussion. https://www.fs.usda.gov/sites/default/files/forest-management/essential-fvs.pdf
4. USDA Forest Service. *FVS Keyword Reference Guide.* Entries for `BAMAX`,
   `SDIMAX`, `MORTMULT`, `FIXMORT`, `MORTMSB`, `STDINFO`, `SETSITE`.
   https://www.fs.usda.gov/sites/default/files/fvs-keyword.pdf
5. Farnden, C. 1996. *Stand density management diagrams for lodgepole pine,
   white spruce and interior Douglas-fir.* Canadian Forest Service, Pacific
   Forestry Centre, BC-X-360, 41 p. (full report not yet acquired; 1-page SDMDs
   used only as a visual reference).
6. BC Ministry of Forests. 1997. *How to use a stand density management
   diagram: getting the stand and site data.* Forest Practices Branch,
   ISBN 0-7726-3186-7. BC stand-density-management page:
   https://www2.gov.bc.ca/gov/content/industry/forestry/managing-our-forest-resources/silviculture/silvicultural-systems/silvicultural-interventions/stand-density-management
7. Day, K. and L. Wood. 2024. *Silviculture and Best Management Practices for
   the Dry-Belt Douglas-fir Area in the Cariboo Forest Region. First
   Approximation.* March 7, 2024. Appendix 4 and Figure 6, pp. 57–58.
   https://www2.gov.bc.ca/assets/gov/environment/natural-resource-policy-legislation/legislation-regulation/frpa-pac/frpa-information/drybeltbmpdouglas-fir_area.pdf
8. Moss, I. and K. Day. 2019. *Managing IDF Forests in the Cariboo for
   resistant and resilient mule deer winter range: silviculture prescriptions
   and stand dynamics.* Contract report, Cariboo Region, MFLNRORD. Cited in
   Day and Wood 2024; original not yet obtained.
9. KC calibration code and evidence:
   `runbooks/fvs_calibrate_afrf_kc_psp.py`,
   `runbooks/fvs_validate_afrf_kc_psp.py`,
   `ws4/kc_psp_calibration/calibration_parameters_faib_v2c.json`,
   `notes/reports/kc-au-calibrated-sensitivity.md`.

---

## Appendix A — Exact derived-data definitions

### A.1 Plot BA

```
phf = PHF_TREE * TREE_WT          # PHF_TREE already includes PLOT_WT
ba_tree_ha = BA_TREE * phf
plot_ba = sum(ba_tree_ha) over live trees with phf > 0
```

### A.2 Plot TPH

```
plot_tph = sum(phf) over live trees with phf > 0
```

### A.3 Plot volume

```
plot_vol = sum(VOL_MER * phf) over live trees with phf > 0
```

### A.4 Interval mortality

For consecutive visits `t0`, `t1`:

```
live0 = trees with LV_D=L and phf>0 at t0
live1 = trees with LV_D=L and phf>0 at t1
dead  = trees in live0 whose TREE_NO is LV_D=D at t1

dead_ba  = sum(initial BA_TREE * initial phf) over dead
dead_tph = sum(final phf) over dead

ba_mortality_rate  = dead_ba  / plot_ba0  / years
tph_mortality_rate = dead_tph / plot_tph0 / years
net_ba_rate        = (plot_ba1 - plot_ba0) / years
gross_ba_rate      = (plot_ba1 - plot_ba0 + dead_ba) / years
```

### A.5 Ten-year mortality probability

```
p10 = 1 - (1 - annual_tph_mortality_rate)^10
```

This is an approximation; it is used only for communication, not for fitting.

---

## Appendix B — Machine-readable aggregate table

`ws4/notes/reference/fvs-mortality-calibration/ba_envelope_and_mortality_by_bec.csv`

Columns:

- `BEC`
- `sites`, `visits`, `intervals`, `sites_with_intervals`, `site_plots`
- `ba_mean`, `ba_median`, `ba_p90`, `ba_p95`, `ba_p99`, `ba_max`
- `tph_mean`, `vol_mean`, `vol_p99`, `vol_max`
- `median_years`, `min_year`, `max_year`
- `ba0_median`, `ba0_p95`, `ba0_max`
- `tph0_median`
- `mort_ba_median`, `mort_ba_p95`
- `mort_tph_median`, `mort_tph_p95`
- `net_ba_median`, `gross_ba_median`, `net_vol_median`

This table contains no site identifiers.

---

## Appendix C — Reproduction commands

The current derived tables were produced with pandas from the files in §3.1.
The exact script is not yet promoted to a runbook. Before any calibration
claim, it must be:

1. checked into `runbooks/`;
2. run from the checksummed snapshot;
3. tested against the KC 1993–2013 known values;
4. recorded with its own output checksums.

Minimum test:

```
python runbooks/build_idf_mortality_dataset.py \
  --psp-dir "$WS4_PSP_DIR" \
  --out-dir ws4/evidence/fvs_mortality_idf \
  --bec IDFdk3 IDFxm
```

The command above is a placeholder; it does not exist yet and must not be
cited as if it does.

---

## Appendix D — The one-sentence claim I am willing to defend today

> The KC 200-year FVS-BC point of 77 m²/ha BA and 1,173 m³/ha is outside the
> local IDFdk3/IDFxm PSP envelope and above the published FVS-BC IDFdk3
> maximum-BA default of 53 m²/ha; before calling FVS mortality “calibrated,” we
> must determine why the default cap did not bind and validate any parameter
> set on independent sites.

That is the claim. Everything else is work.
