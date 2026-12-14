# Provisional FVS-BC calibration candidate

Date: 2026-11-02
Status: provisional 24-plot tuning, independently checked on 92 FAIB sites.
Not a final calibration and not a legal/AAC result.

## Candidate parameters

```json
{
  "ba_multiplier": {"FD": 1.3, "SE": 1.3, "PL": 1.3, "HW": 1.3},
  "mortality_multiplier": {"FD": 1.2, "SE": 5.0, "PL": 10.0, "HW": 8.0}
}
```

The parameter file is `kc-fvs-calibration-candidate.json`.

`BAMAX` is **not** part of this candidate. It used the corrected FVS-BC BEC
default (IDFdk3 53 m²/ha) and no explicit cap.

## How it was selected

- Started from the tree-level survival model: PL is roughly an order of
  magnitude more mortal than the FVS-BC base table; FD is close at ordinary
  density.
- Used species multipliers from that model: FD 1.2, SE 5, PL 10, HW 8.
- Applied a common `BAIMULT` of 1.3 to compensate for the FVS growth gap after
  mortality.
- Checked a small 24-plot grid of mortality scale × BA multiplier. The selected
  point was `mort_scale = 1.0`, `BAIMULT = 1.3`.
- The 24 KC plots were used for tuning. The 92 FAIB IDFdk3/IDFxm sites were
  used only as an independent check.

## 24-plot tuning result

2013, 24 KC plots:

| Trial | BA bias | BA MAE | TPH bias | TPH MAE |
|---|---:|---:|---:|---:|
| base | −1.29 | 2.96 | +249.5 | 421.5 |
| candidate | −3.46 | 3.55 | −75.8 | 397.6 |
| v2c with corrected BEC | −9.84 | 9.84 | −426.3 | 522.8 |

The candidate does not match both BA and TPH on the 24 uneven-aged plots. That
is expected: FVS-BC is an even-aged model and the 24 plots are not a clean
even-aged sample.

## Independent 92-site validation

FAIB IDFdk3/IDFxm sites, 92 sites, one interval per site:

| Trial | BA bias | BA MAE | TPH bias | TPH MAE | QMD bias |
|---|---:|---:|---:|---:|---:|
| uncalibrated | +1.12 | 3.54 | +280.0 | 346.7 | −0.65 |
| v2c with corrected BEC | −8.47 | 8.68 | −310.4 | 441.2 | +0.08 |
| candidate (mort scale 0.8) | +0.68 | 3.59 | +111.7 | 283.9 | +0.63 |
| **candidate (mort scale 1.0)** | **−0.79** | **3.37** | **+37.2** | **282.4** | **+0.65** |

The candidate reduces TPH bias from +280 to +37 and keeps BA bias below
1 m²/ha on independent sites. The old v2c parameter set, when combined with the
corrected BEC, overkills: BA −8.47 and TPH −310.

### TSA-stratified validation

The fixed candidate was applied to the 92 FAIB sites and summarized by TSA:

| Trial | TSA | Sites | BA bias | BA MAE | TPH bias | TPH MAE |
|---|---|---:|---:|---:|---:|---:|
| uncalibrated | 100 Mile House | 43 | +1.66 | 3.52 | +185.1 | 275.4 |
| uncalibrated | Williams Lake | 49 | +0.64 | 3.55 | +363.3 | 409.3 |
| **candidate** | **100 Mile House** | **43** | **+0.45** | **3.41** | **−4.2** | **255.8** |
| **candidate** | **Williams Lake** | **49** | **−1.87** | **3.33** | **+73.6** | **305.7** |
| v2c | 100 Mile House | 43 | −8.13 | 8.55 | −286.6 | 370.2 |
| v2c | Williams Lake | 49 | −8.77 | 8.80 | −331.3 | 503.5 |

This is a strong result. The candidate is nearly unbiased in BA and TPH in
100 Mile House, and within 2 m²/ha / 74 TPH in Williams Lake. It is not a
leave-one-TSA-out fit; it is a fixed-parameter application.

### 200-year envelope check

The candidate was then run on the six KC AUs, five plots each, with explicit
`BAMAX 53` and no cut:

| AU | Max BA | Final TPH | Max volume |
|---|---:|---:|---:|
| IDFdk3 H | 45.4 | 186 | 493.8 |
| IDFdk3 L | 45.0 | 182 | 476.4 |
| IDFdk3 M | 37.2 | 242 | 364.6 |
| IDFxm H | 42.0 | 259 | 518.4 |
| IDFxm L | 42.8 | 180 | 515.0 |
| IDFxm M | 46.3 | 291 | 570.3 |

The BA envelope is plausible: 37–46 m²/ha, below the 53 cap and the local
p99. The 200-year TPH is low (180–291) and the volume is high (365–570 m³/ha),
so the candidate is conservative on density but not obviously wrong on BA.
The volume is not directly comparable to the PSP merchantable-volume maximum,
and this is a no-cut projection, not a validation.

The candidate is still **provisional**. It needs a managed/multi-entry envelope
check and a decision on whether the low TPH is acceptable before it can be
adopted.

A candidate multi-entry GWM_LOW run gives first-entry volume of
**172–245 m³/ha** (base corrected-BEC 163–196), max BA 20.8–26.2 m²/ha, and
low residual TPH.

The managed one-entry runbook now accepts `--calibration`. Candidate GWM_LOW
at year 170:

| AU | Base BA | Candidate BA | Base TPH | Candidate TPH | Base volume | Candidate volume |
|---|---:|---:|---:|---:|---:|---:|
| IDFdk3 H | 43.0 | 42.5 | 268.6 | 133.5 | 473.8 | 483.8 |
| IDFdk3 L | 41.0 | 40.8 | 205.6 | 138.6 | 424.4 | 441.6 |
| IDFdk3 M | 42.6 | 43.3 | 382.2 | 192.0 | 458.4 | 455.0 |
| IDFxm H | 37.6 | 42.2 | 269.4 | 193.0 | 477.2 | 522.5 |
| IDFxm L | 28.0 | 39.8 | 124.2 | 153.6 | 338.8 | 476.8 |
| IDFxm M | 42.3 | 43.0 | 283.7 | 199.7 | 517.3 | 533.3 |

The candidate managed curves stay at 39.8–43.3 m²/ha and 441–533 m³/ha. The
low XM L base case is clearly improved. The candidate still removes a lot of
TPH, so density and structure need review before adoption.

### The long-run QMD envelope fails

The 200-year candidate states are **not** inside the local PSP QMD envelope:

| BEC | PSP QMD p99 | PSP QMD max | Candidate 200-year QMD |
|---|---:|---:|---:|
| IDFdk3 | 27.2 cm | 45.8 cm | 45–58 cm |
| IDFxm | 26.7 cm | 26.8 cm | 45–58 cm |

The candidate 200-year TPH is 180–291, also below the PSP lower tail for most
plots. The base corrected-BEC curves have the same problem in milder form
(QMD 30–49).

This is a **structural FVS issue**, not just a mortality parameter issue:
- FVS-BC keeps growing a few large trees for 200 years without regeneration;
- `BAMAX` constrains BA but not QMD or TPH;
- the candidate’s higher mortality accelerates the shift to a few large trees.

Therefore the candidate is **not adopted** for long-run AAC. It is useful as a
short-term survival calibration and as evidence that PL mortality is too low,
but the long-run state envelope must include QMD and TPH, not only BA.

Machine-readable QMD/TPH envelope: `kc-psp-qmd-tph-envelope.csv`.

Applying the new `scripts/fvs_envelope.py` flags to the candidate curves:

- no-cut: **83 of 126** rows flagged; all QMD; **57** exceed the observed
  QMD maximum.
- managed: **93 of 108** rows flagged; all QMD; **70** exceed the observed
  QMD maximum.

The flags are recorded in
`kc-fvs-candidate-no-cut-flags.csv` and
`kc-fvs-candidate-managed-flags.csv`.

The candidate GWM_LOW state graph is also unusable: **37 of 53 residual
states** are flagged, again mostly QMD and low TPH. Some post-cut states have
BA 4–16 m²/ha with QMD 35–50 cm and TPH 30–200. These are not plausible
selection states; the graph must not be compiled into an AAC model.
Flags: `kc-candidate-state-graph-flags.csv`.

## What this supports

- The FVS-BC PL base mortality is genuinely too low; a large PL multiplier is
  justified.
- The old v2c set is not valid under the corrected BEC. It was tuned while the
  model used the wrong ICH maximum-BA envelope.
- The candidate is a reasonable **provisional** parameter set for the
  IDFdk3/IDFxm BEC defaults.
- It is not yet validated by TSA or by the long-run 200-year envelope.
- It is not a final mortality calibration; `BAMAX` is still a separate
  capacity decision.

## Next

1. Validate the candidate by TSA holdout (not just pooled 92 sites).
2. Run the 200-year no-cut/managed curves with the candidate and check the BA
   envelope.
3. Recompute KC AAC on the calibrated, corrected-BEC curves.
4. Decide the IDFxm `BAMAX` (53 m²/ha current plausibility cap).
5. Only then consider adopting the parameter set.

## Files

- `kc-fvs-calibration-candidate.json`
- `kc-fvs-calibration-validation-summary.csv`
- `kc-fvs-calibration-grid.csv`
- `kc-fvs-mortality-calibration-trials.csv`
