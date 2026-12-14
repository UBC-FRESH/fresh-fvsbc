# Tree-level survival model for IDFdk3/IDFxm

Date: 2026-11-02
Status: preliminary target model, not an FVS calibration
Data: 45,834 live-tree records from 186 sites, 328 intervals, 5,988 deaths
Related: `tree-survival-targets.md`

## Model

Complementary log-log GLM:

```text
cloglog(annual mortality) =
  b0
  + b_xm * IDFxm
  + b_PL * PL + b_HW * HW + b_SE * SE
  + b_logdbh * log(DBH)
  + b_ba * (BA/10) + b_ba2 * (BA/10)^2
  + species-specific BA and log(DBH) interactions
  + log(interval years)
```

The selected model has 14 parameters. It allows Douglas-fir, lodgepole pine,
hemlock, and spruce to have different BA and DBH slopes. It was chosen by
grouped site cross-validation, not only in-sample AIC.

Coefficients are in `tree-survival-model-coefficients.csv`; intervals are from
100 site-level bootstrap resamples.

## Model comparison

| Model | Parameters | AIC | BIC | 5-fold site CV log loss |
|---|---:|---:|---:|---:|
| common BA slope | 8 | 44,617.5 | 44,687.4 | 0.48719 |
| **species-specific BA/DBH** | **14** | **44,384.8** | **44,507.1** | **0.48535** |
| species × BA class | 23 | 44,581.1 | 44,781.9 | 0.48784 |

The 14-parameter model wins by CV. The 23-parameter class model overfits.

## Selected coefficients

| Term | Beta | exp(Beta) | 95% bootstrap interval |
|---|---:|---:|---:|
| intercept | −6.005 | 0.0025 | −7.54 to −5.03 |
| IDFxm | 0.384 | 1.47 | 0.058 to 0.708 |
| PL | 1.645 | 5.18 | 0.658 to 2.809 |
| HW | 2.935 | 18.83 | 1.335 to 3.992 |
| SE | −0.081 | 0.92 | −2.08 to 1.52 |
| log(DBH) | −0.989 | 0.372 | −1.19 to −0.73 |
| BA/10 | 1.089 | 2.97 | 0.405 to 1.920 |
| (BA/10)² | −0.051 | 0.950 | −0.172 to 0.053 |
| PL × BA/10 | −0.215 | 0.807 | −0.515 to 0.038 |
| PL × log(DBH) | 0.716 | 2.05 | 0.367 to 1.040 |
| HW × BA/10 | −0.394 | 0.674 | −0.756 to 0.071 |
| HW × log(DBH) | 0.178 | 1.20 | −0.347 to 0.614 |
| SE × BA/10 | −0.579 | 0.561 | −0.894 to −0.180 |
| SE × log(DBH) | 1.233 | 3.43 | 0.719 to 1.659 |

The main species terms are not directly interpretable because they are
interacted with DBH. Use the predictions.

## Predicted annual mortality

At DBH 17 cm and stand BA 35 m²/ha:

| BEC | Group | Annual mortality | 10-year probability |
|---|---|---:|---:|
| IDFdk3 | FD | 0.36% | 3.56% |
| IDFdk3 | PL | 6.51% | 47.9% |
| IDFdk3 | HW | 2.81% | 24.5% |
| IDFdk3 | SE | 1.44% | 13.4% |
| IDFxm | FD | 0.53% | 5.18% |
| IDFxm | PL | 9.41% | 61.0% |
| IDFxm | HW | 4.10% | 33.6% |
| IDFxm | SE | 2.11% | 19.0% |

The PL:FD ratio is about 18× in IDFdk3 and 18× in IDFxm.

## Calibration and validation

Overall:

- observed annual mortality: **1.47%**
- exposure-weighted predicted: **1.73%**
- overprediction: about **18%**

Grouped site CV log loss is 0.4854. TSA holdout:

| TSA | Rows | Sites | Log loss | Observed annual | Predicted weighted |
|---|---:|---:|---:|---:|---:|
| 100 Mile House | 26,783 | 93 | 0.519 | 1.48% | 2.01% |
| Williams Lake | 19,051 | 93 | 0.442 | 1.45% | 1.44% |

The model transfers better to Williams Lake than to 100 Mile House. The
100 Mile holdout overpredicts by about 36%, so this is not ready to be called
calibrated.

### Temporal holdout

Fitting on earlier intervals and testing later intervals shows that mortality
is **not stationary**:

| Split | Train rows | Test rows | Test log loss | Observed annual | Predicted weighted |
|---|---:|---:|---:|---:|---:|
| train ≤2004, test 2008–2013 | 28,733 | 7,127 | 1.283 | 1.67% | 1.04% |
| train ≤2008, test 2013 | 38,734 | 5,072 | 1.026 | 1.24% | 1.08% |

The early-period model under-predicts later mortality by roughly 35–40%. That
is consistent with increasing disturbance stress (drought, insects, or
unrecorded mortality), not a stable climate. A single historical mortality
surface cannot be treated as a future constant.

This is a major caveat for the FVS calibration: the candidate was fitted to all
available intervals and validated spatially, but the temporal drift is not
represented. Any long-run projection needs an era/disturbance assumption, not
just a fixed multiplier.

### A simple year term is not a fix

Adding a linear calendar-year term improves the test log loss (0.995 for
2008–2013; 0.620 for 2013) but fails badly on the rate:

| Split | Observed annual | Predicted annual |
|---|---:|---:|
| train ≤2004, test 2008–2013 | 1.67% | 2.75% |
| train ≤2008, test 2013 | 1.24% | 6.27% |

The year term extrapolates a trend and overshoots. It is not usable for
forecasting. Mortality must be treated as a scenario/era assumption, not a
deterministic time trend.

The high-BA Douglas-fir tail remains the main residual. A species-specific BA
slope improves CV, but does not remove the overall overprediction. Possible
causes are unrecorded disturbance, interval-length effects, and the even-aged
FVS model being fitted to uneven-aged plots.

## What this supports

1. FVS PL base mortality is roughly an order of magnitude too low.
2. A single global `MORTMULT = 8` is directionally right but too crude; PL
   mortality varies strongly with DBH and BA.
3. FD base mortality is close at ordinary density; high-BA FD needs a
   density/capacity term.
4. HW and SE samples are weak; do not calibrate them independently without
   pooling.
5. The next calibration step is species/size-specific `MORTMULT` plus `BAMAX`,
   validated by whole site and TSA.

## Caveats

- BEC-level targets, not site-series targets.
- Uneven-aged PSP plots modelled with an even-aged FVS variant.
- Repeated intervals within sites; CV groups by site, but TSA holdout has only
  two large groups.
- Missing trees (1.97%) are excluded, not counted as dead.
- No fire, insect, drought, or harvest covariate is included.
- This is a target model, not an FVS parameter set.

## Files

- `tree-survival-model-coefficients.csv`
- `tree-survival-model-predictions.csv`
- `tree-survival-model-observed-vs-predicted.csv`
- `tree-survival-model-comparison.csv`
- `tree-survival-model-tsa-holdout.csv`
- `tree-survival-model.json`
