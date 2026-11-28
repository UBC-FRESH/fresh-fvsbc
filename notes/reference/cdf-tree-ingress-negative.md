# CDF tree-level new-stem ingress: real pulse, no stand-state model

Status: **negative.** W38 stays; no engine or bundle change.

## 1. What was extracted

New trees were identified directly in `faib_tree_detail.csv`: a tree number present at the second
visit but not the first, summed by `PHF_TREE`. This is tree-level ingress, not the interval-level
gross `next_tph − tph0 + dead_tph`.

94 CDF intervals at 21 sites. High-BA new-stem rates:

| Interval | New TPH/yr |
| --- | ---: |
| dense 1977–1987 | **18.9** |
| dense 1987–1997 | **16.1** |
| dense 1966–1977 | 1.8 |
| dense 1997–2008 | 0.7 |
| dense 2008–2024 | 3.2 |
| 60–81 m²/ha sites | 0–5.3 |

The dense ingress pulse is real and large.

## 2. Can stand state predict it?

Linear model `new_rate ~ BA + QMD`, leave-one-site-out:

| Set | Model MAE | Baseline MAE |
| --- | ---: | ---: |
| all CDF (94 intervals) | 15.62 | **12.44** |
| high-BA (20 intervals) | 3.67 | **3.56** |

No skill. Dense time split (fit BA <90, predict BA ≥90):

| Late interval | Actual new TPH/yr | Predicted |
| --- | ---: | ---: |
| 1977–1987 | 18.9 | 1.8 |
| 1987–1997 | 16.1 | 5.1 |
| 1997–2008 | 0.7 | 6.6 |
| 2008–2024 | 3.2 | 5.8 |

The two pulse intervals are outside the state space of the earlier trajectory; the model cannot
anticipate them.

## 3. Consequence

The tree-level ingress check closes the last proposed covariate. The pulses are unique within-site
events, not a function of BA/QMD (or prior BA/ingress). No within-interval ingress/mortality term
can be fitted from the available start-state covariates.

W38 remains the shipped CDF change (engine 0.4.18). The dense mixed sign is documented as a
measurement/event limit, not a missing multiplier.

## Reproduce

- Table: `~/workspace/bwbs-work/cdf_tree_ingress.csv`.
- Model: BA/QMD linear, leave-one-site-out, in the turn's analysis.
