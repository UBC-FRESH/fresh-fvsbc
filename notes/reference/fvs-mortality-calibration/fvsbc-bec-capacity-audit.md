# FVS-BC BEC / maximum-BA audit

**Status:** critical diagnostic result; code fix in KC PR #128 (CI green,
awaiting merge). No calibration has been claimed.
**Date:** 2026-11-02
**Scope:** FVS-BC `STDINFO` BEC parsing and IDFdk3/IDFxm maximum-BA defaults.
**Related plan:** `notes/plans/fvs-mortality-calibration-idf.md`

---

## 1. Result

The existing KC FVS-BC runs use:

```text
STDINFO   712       CHS131    ...
```

That does **not** resolve to IDFdk3 or IDFxm. FVS-BC reports:

```text
STDINFO    BEC=ICHmw2/01
MAXIMUM BASAL AREA FOR ICHmw2/01 IS SET BY DEFAULT TO: 89.0 SQ M/HA.
```

So the 200-year KC trajectories are not IDFdk3/IDFxm trajectories. They are
default **ICHmw2/01** trajectories with a maximum BA of 89 m²/ha. That is why a
no-cut run can reach 77–81 m²/ha without an obvious cap.

This is the primary cause of the implausible long-run KC trajectory. It is not
yet evidence that FVS mortality is incorrectly calibrated for IDFdk3 or IDFxm.

---

## 2. Why the code is ignored

FVS-BC expects the BEC string in the **concatenation of `STDINFO` fields 1 and
2**. The parser looks for:

1. a region code: `CAR`, `KAM`, or `NEL`;
2. a BEC zone: `ESSF`, `ICH`, `IDF`, `MS`, `PP`, `SBS`, or `SBPS`;
3. a subzone/variant: e.g. `dk3`, `xm`;
4. `/` followed by a site-series code: e.g. `/01`.

The current `"712" + "CHS131"` string contains none of those tokens. The parser
falls back to the documented default, **ICHmw2/01**.

Source references (concept only; source not reproduced):

- `canada/bc/habtyp.f`: `HABTYP` merges the two fields, searches for
  region/zone/subzone, requires a `/series`, and defaults to ICHmw2/01 on
  failure.
- `canada/bc/initre.f`: the `STDINFO` option concatenates fields 1 and 2 before
  calling `HABTYP`.
- `canada/bc/sitset.f`: `SITSET` assigns default `BAMAX` values by BEC and
  site series after `BECSET`.

These references are from the FVS source tree inspected on 2026-11-02. The
installed binary was built from FVS source commit `ef5fa847`; the inspection
tree was current `main` at `c210536`. The synthetic tests below were run
against the installed binary, and they match the documented source behavior.
Before a code patch is accepted, repeat the check against the pinned commit.

---

## 3. Correct `STDINFO` form

The working form is:

```text
STDINFO   CAR       IDFdk3/01 60        200       35        16
STDINFO   CAR       IDFxm/01  60        200       35        16
```

The region can be `CAR`, `KAM`, or `NEL`. The variant/site series must match the
plot or AU. The site-series code is not optional: `CAR IDFdk3` alone falls back
to ICHmw2/01 because there is no `/series`.

For KC, the correct site series should come from the plot/AU record, not from a
single default. `IDFdk3/01` is a diagnostic default, not a claim that every KC
plot is site series 01.

---

## 4. Synthetic test

One even-aged Douglas-fir record was grown for 200 years in 10-year cycles:

- 1,000 TPH
- 20 cm DBH
- 20 m height
- crown ratio class 0.55
- site index 60
- no cut

Results from the installed FVS-BC binary:

| Case | BEC actually used | Max BA (m²/ha) |
|---|---|---:|
| `712 / CHS131` (legacy) | ICHmw2/01 | 81.5 |
| `CAR / IDFdk3/01`, default | IDFdk3/01 | 52.3 |
| `CAR / IDFdk3/01`, `BAMAX 53` | IDFdk3/01 | 52.3 |
| `CAR / IDFdk3/01`, `BAMAX 60` | IDFdk3/01 | 58.5 |
| `CAR / IDFdk3/01`, `BAMAX 66` | IDFdk3/01 | 63.6 |
| `CAR / IDFxm/01`, default | IDFxm/01 | 34.7 |
| `CAR / IDFxm/01`, `BAMAX 53` | IDFxm/01 | 51.9 |
| `CAR / IDFxm/01`, `BAMAX 54` | IDFxm/01 | 52.8 |

The synthetic legacy case reaches 81.5 m²/ha, the same order as the KC 77.1
m²/ha trajectory. The corrected IDFdk3 case stops at 52.3 m²/ha.

The IDFxm default is **30 m²/ha**, but the synthetic stand reaches 34.7 m²/ha
because the cap is applied through mortality and the 10-year cycle can
overshoot. An explicit `BAMAX` of 53–54 m²/ha produces the observed PSP
envelope, but this is a capacity assumption, not yet a calibrated IDFxm
default.

A six-AU diagnostic run with the corrected BEC showed the same pattern:

| AU | Max BA (m²/ha) |
|---|---:|
| KC_IDFdk3_FDI_H | 52 |
| KC_IDFdk3_FDI_L | 43 |
| KC_IDFdk3_FDI_M | 50 |
| KC_IDFxm_FDI_H | 57 |
| KC_IDFxm_FDI_L | 28 |
| KC_IDFxm_FDI_M | 45 |

The IDFxm high AU exceeds the 30 m²/ha default by 27 m²/ha. The default is not
binding in that run; explicit `BAMAX` must be used and the IDFxm capacity
target must be decided. This is a separate issue from the BEC parse.

### 4.4 Full KC AU no-cut diagnostic, 5 plots per AU

The patched no-cut runbook was run for all six KC AUs with the correct BEC,
five plots per AU (28 matched plots), no calibration, site series `01`:

| AU | Old max BA | New max BA | Old BA 200 | New BA 200 | Old TPH 200 | New TPH 200 | Old volume 200 | New volume 200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| KC_IDFdk3_FDI_H | 79.0 | 51.8 | 79.0 | 51.8 | 795.2 | 527.2 | 1202.2 | 555.8 |
| KC_IDFdk3_FDI_L | 68.8 | 48.8 | 68.8 | 48.8 | 755.6 | 373.8 | 947.8 | 491.6 |
| KC_IDFdk3_FDI_M | 78.0 | 50.0 | 78.0 | 50.0 | 1174.2 | 772.0 | 1232.2 | 509.8 |
| KC_IDFxm_FDI_H | 77.6 | 44.2 | 77.6 | 44.2 | 1005.6 | 531.2 | 1136.0 | 558.2 |
| KC_IDFxm_FDI_L | 56.4 | 29.6 | 56.4 | 29.6 | 440.4 | 142.2 | 750.4 | 353.4 |
| KC_IDFxm_FDI_M | 79.7 | 48.0 | 79.7 | 47.7 | 1079.3 | 489.0 | 1107.7 | 589.0 |

The old curves are the ICHmw2/01 outputs. The new curves are the corrected BEC.
The 200-year volume drops by roughly **40–55%**. That is the scale of the
model error; the old AAC and schedule diagnostics cannot stand.

This is a diagnostic, not the production rerun: the site series is `01` for
every plot, the curves are no-cut, and no calibration is applied.

### 4.5 Managed and multi-entry diagnostics

The same correction was applied to the managed and multi-entry runbooks and
tested on all six KC AUs:

Managed, GWM_LOW, year 170 (old → new volume):

| AU | Old volume | New volume |
|---|---:|---:|
| IDFdk3 H | 774.6 | 473.8 |
| IDFdk3 L | 658.6 | 424.4 |
| IDFdk3 M | 814.6 | 458.4 |
| IDFxm H | 728.2 | 477.2 |
| IDFxm L | 613.5 | 338.8 |
| IDFxm M | 766.7 | 517.3 |

Managed, GWM_MODERATE, year 170:

| AU | Old volume | New volume |
|---|---:|---:|
| IDFdk3 H | 821.8 | 496.8 |
| IDFdk3 L | 717.2 | 455.0 |
| IDFdk3 M | 916.6 | 474.4 |
| IDFxm H | 839.4 | 503.6 |
| IDFxm L | 640.5 | 340.7 |
| IDFxm M | 810.7 | 539.7 |

Multi-entry GWM_LOW, first entry at year 30:

| AU | Old volume | New volume |
|---|---:|---:|
| IDFdk3 H | 286.6 | 195.8 |
| IDFdk3 L | 243.8 | 176.6 |
| IDFdk3 M | 277.6 | 163.0 |
| IDFxm H | 245.2 | 164.6 |
| IDFxm L | 241.4 | 176.6 |
| IDFxm M | 219.0 | 182.3 |

The managed volume is roughly **30–45% lower** after the BEC correction. The
first-entry multi-entry volume is roughly **25–40% lower**. These are
diagnostics, not the production rerun: site series `01`, no calibration, and
the managed/multi-entry curves still carry the legacy structural assumptions.

Machine-readable tables are in this directory:
`kc-managed-low-old-vs-new.csv`, `kc-managed-moderate-old-vs-new.csv`, and
`kc-multientry-low-first-entry-old-vs-new.csv`.

### 4.6 Explicit `BAMAX 53` sensitivity

The six-AU no-cut diagnostic was repeated with explicit `BAMAX 53` m²/ha on
every AU:

| AU | Default max BA | `BAMAX 53` max BA | Default 200y volume | `BAMAX 53` 200y volume |
|---|---:|---:|---:|---:|
| IDFdk3 H | 51.8 | 50.2 | 555.8 | 541.4 |
| IDFdk3 L | 48.8 | 48.8 | 491.6 | 491.6 |
| IDFdk3 M | 50.0 | 50.0 | 509.8 | 509.8 |
| IDFxm H | 44.2 | 49.2 | 558.2 | 621.6 |
| IDFxm L | 29.6 | 45.2 | 353.4 | 532.2 |
| IDFxm M | 48.0 | 51.7 | 589.0 | 635.3 |

Explicit `BAMAX 53` brings every AU inside the local envelope and makes the
IDFxm L/M volumes more plausible. It is a **capacity sensitivity**, not a
calibrated parameter. The IDFxm default of 30 m²/ha is too low and does not
bind; 53 is the current empirical p99.

Machine-readable: `kc-au-bamax53-sensitivity.csv`.

### 4.7 24 KC PSP plots with corrected BEC

The 24 AFRF Knife Creek PSP plots were rerun with `CAR / IDFdk3/01`,
no cut, 200 years:

| Statistic | Max BA | Final TPH | Max volume |
|---|---:|---:|---:|
| Mean | 50.0 | 668 | 484.4 |
| Median | 49.0 | 453 | 477.0 |
| Min | 45.0 | 256 | 447.0 |
| Max | 67.0 | 2,910 | 589.0 |

The mean maximum BA is 50 m²/ha, close to the IDFdk3 default of 53 and the
PSP p99 of 54.1. One plot reaches 67 m²/ha, above the observed IDFdk3 maximum
of 63.7; it is a high-initial-BA plot and a candidate for the envelope flag.
The 200-year volume range is 447–589 m³/ha.

The 1993–2013 backtest with the same BEC gives 2013 BA bias −1.29 m²/ha
(MAE 2.96) and TPH bias +249.5 (MAE 421.5), unchanged from the earlier
corrected-BEC preliminary run.

Machine-readable:
`kc-psp-200y-becfix-summary.csv` and
`kc-psp-1993-2013-becfix-summary.csv`.

### 4.1 Actual KC tree list

The same test was repeated with the real 1993 KC tree list from
`KC_IDFdk3_FDI_M__4024754-PSP1`, grown 200 years with no cut and no calibration
keywords:

| `STDINFO` | Max BA (m²/ha) | Year | Final TPH | Final top height |
|---|---:|---:|---:|---:|
| `712 / CHS131` (legacy) | **77.4** | 200 | 401 | 150 ft |
| `CAR / IDFdk3/01` | **49.6** | 180 | 258 | 99 ft |

This is the decisive evidence. The 77 m²/ha trajectory is reproduced exactly
by the legacy BEC string, and it disappears when the BEC is corrected. The
corrected run also changes top height and TPH, so the error is not only a BA
cap: it changes the growth path.

The exact 77.4 vs 77.1 difference is because this run used the copied tree list
and a minimal key, not the full calibrated key set. The direction and magnitude
are the point.

### 4.2 1993–2013 KC backtest

The 24 KC PSP plots were also run from 1993 to 2013 with no calibration, once
with the legacy code and once with `CAR / IDFdk3/01`:

| Run | 2013 BA bias | BA MAE | 2013 TPH bias | TPH MAE |
|---|---:|---:|---:|---:|
| legacy `712 / CHS131` | +1.04 m²/ha | 3.94 | +421.8 TPH | 514.6 |
| corrected `CAR / IDFdk3/01` | −1.29 m²/ha | 2.96 | +249.5 TPH | 421.5 |

The corrected code reduces the TPH overshoot and the BA MAE, but it does not
remove the positive TPH bias. That is the remaining mortality-calibration
problem, and it is now visible with a plausible BEC. This is a preliminary
diagnostic, not validation: the 24 plots are uneven-aged, and the run assigns
every plot to `IDFdk3/01` because the plot BEC/site series is not yet joined.

### 4.3 Runbook check after the helper patch

The first runbook patch (`build_kc_au_yield_200y.py`) was tested with one real
AU (`KC_IDFdk3_FDI_H`, one FAIB plot, site series `01`). The FVS echo is now:

```text
STDINFO    BEC=IDFdk3/01
MAXIMUM BASAL AREA FOR IDFdk3/01 IS SET BY DEFAULT TO: 53.0 SQ M/HA.
```

The 200-year no-cut curve reaches a maximum of **52.0 m²/ha** (at year 50) and
stays there, instead of the old 77 m²/ha trajectory. This is the expected
behaviour after the fix.

The site series is still an explicit diagnostic default (`01`), not a
plot-level classification. The run is a one-case contract check, not a full
library rerun.

The code fix is in KC PR
[#128](https://github.com/UBC-FRESH/femic-afrf-knifecreek-instance/pull/128)
(issue [#127](https://github.com/UBC-FRESH/femic-afrf-knifecreek-instance/issues/127)). CI is green.

---

## 5. `BAMAX` units in FVS-BC

The generic FVS keyword guide describes `BAMAX` as **square feet per acre**.
The BC variant is metric at the keyword boundary:

- `BAMAX` input is **m²/ha**.
- The BC source multiplies it by `M2pHAtoFT2pACR` internally.
- The echo says `MAXIMUM BASAL AREA ... 53.0 SQ M/HA`.

So do not convert 53 m²/ha to 231 ft²/ac when writing a BC key file. Use
`BAMAX 53`. This is a variant-specific exception and must be documented in
every runbook that writes BC keys.

---

## 6. Default maximum BA values from the source

The current BC source defaults include:

| BEC | Default max BA (m²/ha) |
|---|---:|
| IDFdk3 | 53 |
| IDFxm series 1,5,6,7 | 30 |
| IDFxm series 2,3,4 | 25 |
| IDFxm series 8 | 40 |
| IDFdk2 | 89 |
| IDFdk4 | 40 |
| IDFdm1 | 43 |
| IDFdm2 | 52–53 |
| IDFmw1/2 | 47 |
| IDFxh1 | 48 (series 4: 32) |
| IDFxh2 | 48 (series 1: 42) |
| ICHmw2 | 89 |

The IDFxm defaults are far below the empirical PSP envelope (p99 52.9 m²/ha,
max 53.8). That may be a deliberate management cap, or it may be stale. It must
be reviewed with Don Robertson and the variant maintainer before being treated
as a biological maximum.

The IDFdk3 default of 53 is close to the PSP p99 of 54.1 and below the maximum
of 63.7. It is plausible; the local Gingrich chart suggests ~66. The difference
is a capacity-range question, not a parsing question.

---

## 7. Consequences

Every FVS-BC result that used `("712", "CHS131")` is affected:

- KC AU 200-year no-cut curves;
- KC calibrated 200-year curves;
- KC multi-entry and selection runs;
- KC cohort graph and schedules derived from those curves;
- KC validation/backtests that used the same `STDINFO`;
- Gavin/GL FVS pilot, full 79-AU library, 200-year untreated curves,
  second-entry chain, regeneration library, cohort graph and schedules;
- any other runbook using the same placeholder.

Known affected runbooks:

KC: `build_state_library.py`, `fvs_validate_faib_idf.py`,
`build_kc_au_multientry_200y.py`, `build_state_library_v1.py`,
`build_policy_pilot.py`, `build_psp_space_for_time.py`,
`fvs_validate_kc_2024.py`, `build_kc_psp_fvs_200y.py`,
`build_kc_au_managed_200y.py`, `build_kc_au_yield_200y.py`,
`build_gwm_pilot.py`, `fvs_validate_afrf_kc_psp.py`.

Gavin: `build_gl_fvsbc_pilot.py`, `build_gl_fvsbc_multientry.py`,
`build_gl_fvsbc_regeneration.py`.

The trajectories are not necessarily useless as **ICHmw2/01** sensitivity
runs, but they must not be labelled IDFdk3/IDFxm or SBS/ICH. They should be
marked superseded for BEC-specific work.

The existing KC v1/v2c calibration is also affected: it was fitted to 24 KC
plots but projected with an ICH default maximum BA. That explains why the
lodgepole pine multiplier hit the 8.0 bound: the model was fighting the wrong
maximum-BA envelope. The calibration is not evidence about IDFdk3 mortality.

---

## 8. Required fix

1. Add a BEC-code helper to the KC runbooks:
   - region (`CAR`/`KAM`/`NEL`);
   - BEC zone/subzone/variant;
   - site series;
   - reject a bare zone or a missing series.
2. Use the actual plot/AU site series where available; use `IDFdk3/01` only as
   a documented diagnostic default.
3. For IDFxm, decide and document the capacity target:
   - FVS default 25–40;
   - PSP p99 52.9/max 53.8;
   - explicit `BAMAX` 53–54.
4. Keep `BAMAX` in m²/ha for BC; add a test that the key echo says
   `SQ M/HA`.
5. Rerun a representative KC case with `CAR IDFdk3/01` and confirm the
   200-year BA asymptote drops from ~77 to ~52.
6. Only then rerun the full KC curves, validation, cohort graph, and schedules.
7. Mark old outputs in the ledger as **superseded: wrong BEC default**.
8. Add a regression test that a legacy `("712","CHS131")` key is rejected or
   warned about, not silently accepted.

---

## 9. What is still uncertain

- Whether `IDFdk3/01` is the correct site series for each KC plot/AU. The
  current VRI layer (`vri_2025_kc.gpkg`) has BEC zone/subzone/variant but no
  site-series field; `bec_kc.gpkg` is BEC polygon only; the Klinka 2004 table
  has site-series/SI relationships but no spatial join. P1.2a's site-series
  map is still the missing input. Until it lands, `01` is a diagnostic
  default, not a plot classification.

  The private DataLad mirror of the UBC OneDrive modelling dropbox was checked:
  its inventory has 589 files / 39.8 GB, but no site-series, BEC, or VRI GIS
  layer. It contains the 992 Marshal plot shapefiles, Kozak taper work, and
  LiDAR. The Klinka 2004 report is present, but the report itself says the
  georeferenced site maps are folded map-pocket sheets and a CD-ROM, not PDF
  content. The P1.2a branch has the classification catalog
  (`config/site_series.yaml`) and the context note, but the spatial map is
  still blocked.
- Whether the IDFxm 25–40 defaults should be replaced by a PSP-derived cap.
- Whether the current FVS-BC source at `ef5fa847` has the same defaults as the
  inspected `main` tree.
- Whether any other BEC placeholder is used in Gavin/GL runbooks.
- Whether `SITECODE`/site index should also be reset from the plot record; the
  current runs use a fixed value.

These are recorded as open questions in the calibration plan.

---

## 10. Claim boundary

Today I can defend this statement:

> The existing KC FVS-BC curves are not IDFdk3/IDFxm curves. They use the
> FVS-BC default ICHmw2/01 BEC because `STDINFO` fields 1–2 do not contain a
> valid region + BEC + site series. The default maximum BA is therefore 89
> m²/ha, not 53. Correcting the BEC code makes the synthetic 200-year IDFdk3
> stand stop near 52 m²/ha. This must be fixed before any mortality calibration
> or AAC conclusion is accepted.

That is the claim. It is supported by the source, the FVS echo, and the
synthetic test.
