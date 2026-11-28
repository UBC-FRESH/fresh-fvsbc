# CDF sub-interval ingress event: the state is indistinguishable

Status: **data/event block.** No engine or bundle change ships.

## 1. The two decisive intervals

The dense chronology's two large ingress pulses and the following quiet interval have essentially
the same start state:

| Interval | BA0 | QMD | New TPH/yr | W38 TPH error |
| --- | ---: | ---: | ---: | ---: |
| 1987–1997 | 102.8 | 47.1 | **16.1** | −58.3 |
| 1997–2008 | 109.6 | 46.8 | **0.7** | +28.6 |

BA differs by 6.8 m²/ha and QMD by 0.3 cm, but new-stem ingress differs by 23× and the model error
changes sign. No function of the start state can assign 16.1 TPH/yr to one and 0.7 to the other.

## 2. What a sub-interval event model would require

The pulses are events — a partial harvest/regeneration episode or a measurement/plot event — not a
stand-state response. A sub-interval ingress term scoped by BA/QMD would either:

- hit both intervals (and add ~180 TPH to the quiet one), or
- miss 1987–1997 while hitting 2008–2024 (QMD 52).

There is no public harvest or fire polygon at the dense site to identify the event. The observed
tree-level ingress is real, but it is not predictable from anything in the interval table.

## 3. Consequence

A sub-interval ingress/event model fitted to these intervals would be fitting the validation point.
It cannot be validated on held-out state, and it is not shippable. W38 remains the CDF change.

No engine or bundle change.

## Reproduce

- Ingress table: `~/workspace/bwbs-work/cdf_tree_ingress.csv`.
- W38 errors: `probe_cdf_w38_50_loocv_*/`.
- The pair above is from the dense site's 1987–1997 and 1997–2008 rows.
