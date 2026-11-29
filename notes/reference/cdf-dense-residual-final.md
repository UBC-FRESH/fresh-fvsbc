# CDF dense-stand residual: no remaining covariate signal

Status: **documented limit.** The shipped W38 ramp stays; no further stand-level multiplier.

## 1. What has been tested on the dense >100 m²/ha stand

| Term | Result |
| --- | --- |
| BA-only mortality (W30 ×0.1 above 90) | helps the dense end, leaves mixed sign |
| QMD band 29–33 (W35) | changes 4 intervals; no full-fold pass |
| QMD ramp 25–50 (W38) | shipped; aggregate gain, dense mixed sign remains |
| BA/QMD/TPH covariates (interval-level) | LOOCV MAE 118.7–146.0 vs 51.5 baseline |
| prior BA/QMD history | weak LOOCV signal; misses 1977–1987 pulse |
| prior gross ingress (TPH/yr) | improves dense TPH 44.68 → 40.70 but BA 1.23 → 3.03 |
| cycle-boundary history in `morts.f` | works, changes 5/83 intervals, no both-improve |

## 2. What the residual is

The dense chronology contains a **within-interval ingress pulse** (1977–1987: TPH 422 → 589,
BA +9.7) followed by a mixed late period. No covariate available at the start of the interval —
BA, QMD, TPH, prior BA/QMD, prior ingress, cycle history, fire age — separates the over- and
under-predicted intervals. The pulse is not carried by prior state.

## 3. Consequence

The dense mixed sign is a documented limit of the available interval data. The shipped W38 QMD ramp
remains; no further stand-level multiplier should be attempted. A within-interval ingress event
model would need sub-interval recruitment observations that the PSP intervals do not carry.

## 4. Shipped state

- Engine 0.4.18: W38 CDF QMD ramp, W37 CW height form.
- Wrapper 1.0.0rc1.
- No A/B support cells; no fire-response calibration (2 usable events).

## 5. Tree-level new-stem ingress check

New trees were extracted per interval from `faib_tree_detail.csv` (tree present at the second visit
but not the first). The dense pulses are 18.9 and 16.1 new TPH/yr. A `new_rate ~ BA + QMD` model
has leave-one-site-out MAE 15.62 vs 12.44 baseline (all CDF) and 3.67 vs 3.56 (high-BA); the dense
time split predicts 1.8–6.6 vs actual 18.9/16.1. Tree-level ingress does not remove the block. See
`cdf-tree-ingress-negative.md`.
