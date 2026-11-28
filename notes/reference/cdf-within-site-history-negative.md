# CDF high-BA within-site history: weak signal, no shippable term

Status: **negative.** W38 stays; no engine or bundle change.

## 1. The features

For the 20 high-BA intervals, each interval's prior BA change, prior QMD change and prior gross
ingress/removal were computed from the preceding interval at the same site. The target was the W38
TPH error.

## 2. Leave-one-site-out

| Feature set | LOOCV MAE | Baseline |
| --- | ---: | ---: |
| prior BA change | **42.0** | 48.5 |
| prior QMD change | 54.0 | 48.5 |
| prior gross ingress | unstable | 48.5 |
| all three | unstable | 48.5 |

Only the prior BA change has a modest signal (42.0 vs 48.5, 14 intervals with a prior).

## 3. Dense-site time split

Fit on intervals before 1977, test 1977 onward:

- late actual TPH errors: −169.3, −58.3, +28.6;
- predictions: −33.9, −42.1, −13.4;
- late MAE **64.5** against an 85.4 baseline.

The model gets the direction but misses the 1977–1987 pulse by ~100 TPH. The pulse is an ingress
event, not a function of prior BA growth.

## 4. Post-hoc correction is leakage

Using the fitted prior-BA model to correct the expanded high-BA TPH gives MAE 38.6 vs 51.5 — but
the model is fitted on the same intervals, and the −169 pulse only moves to −104. A genuine
out-of-sample correction does not exist.

## 5. Consequence

A prior-BA history term has weak out-of-sample skill, cannot capture the ingress pulse, and would
affect TPH only — BA is unchanged. It fails the both-improve rule and would require engine state
that is not present. W38 remains the shipped CDF change.

The dense residual is a within-site ingress event that the available interval covariates cannot
predict. No engine or bundle change ships.

## Reproduce

- Table: `~/workspace/bwbs-work/cdf_highba_w38_history.csv`.
- W38 errors: `probe_cdf_w38_50_loocv_*/`.
- Expanded correction: `probe_cdf_w38_50_expanded/`.

## 6. Engine history term was implemented and tested

The first `SAVE`-based attempt was inert because `MORTS` is called many times per cycle. Moving the
state to an `ICYC` boundary changed 5 of 83 intervals. With 5-year cycles: W38 test BA/TPH
2.406/200.826 vs history 2.428/200.858; train BA 1.938 (flat), TPH 164.041 → 163.984. The term
does not improve both. See `cdf-cycle-history-inert.md`.
