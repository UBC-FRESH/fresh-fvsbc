# CDF prior-ingress mortality rule: negative

Status: **negative.** W38 stays; no engine or bundle change.

## 1. The rule

Prior-interval gross ingress (TPH/yr) was used to choose a mortality multiplier:

| Prior gross | FD/AC MORTMULT |
| --- | ---: |
| > 1 TPH/yr | 0.5 (save stems) |
| ≤ 0 | 2.0 (thin) |
| 0–1 | 1.0 |

Each high-BA interval was run with its rule value; the W38 ramp stayed on.

## 2. Dense site

| Build | BA MAE | TPH MAE |
| --- | ---: | ---: |
| W38 | **1.23** | 44.68 |
| prior-ingress rule | 3.03 | **40.70** |

TPH improves but BA worsens. The 1977–1987 pulse is unchanged (−169); its prior interval has
zero gross ingress.

## 3. High-BA expanded set (19 intervals, test/train by site)

| Fold | W38 BA / TPH | Rule BA / TPH |
| --- | ---: | ---: |
| test (11) | **1.42 / 41.84** | 3.25 / 41.20 |
| train (8) | **1.61 / 64.86** | 2.33 / 71.00 |

The rule slightly improves test TPH, but BA is much worse in both folds and train TPH is worse.

## 4. Consequence

No prior-ingress rule ships. The dense chronology's largest error is a current-interval ingress
pulse that prior ingress cannot see, and the rule's thinning of early over-predicted intervals
damages BA. W38 remains the shipped CDF change (engine 0.4.18).

## Reproduce

- Groups and bundles: `~/workspace/bwbs-work/calib_highba_m*`, `cdf_ingress_rule_*.json`.
- Folds: `probe_highba_rule_m{5,10,20}/`.
- Baseline: `cdf_highba_w38_history.csv`.
