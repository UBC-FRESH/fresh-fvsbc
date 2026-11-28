# CDF explicit per-interval disturbance input

Status: **implemented; only one event applies, and it cannot fix the pulses.** No bundle change.

## 1. The input

`scripts/run_calibration_probe.py --disturbance CSV` reads:

```
interval_id,type,years_since,severity
```

`type` is `fire` or `harvest`; `severity` is 0–1. The interval gets a post-disturbance FD/AC
mortality factor (`1 + 0.5·severity` for fire, `1 − 0.7·severity` for harvest). This is an explicit
event input, not a BA/QMD state rule.

## 2. Which dense intervals have an event

- 1977–1987: no public fire/harvest polygon; no prior-interval removal.
- 1987–1997: same.
- 1997–2008: a large unaccounted removal (117 TPH gone), so 2008–2024 can carry a prior-harvest
  event.
- 2008–2024: the only interval with an explicit event record.

## 3. Test

Dense 2008–2024, no screen:

| Build | Predicted BA | Predicted TPH | Observed TPH |
| --- | ---: | ---: | ---: |
| W38 | 125.0 | 462.0 | 517.7 |
| + harvest event (m=0.3) | 125.0 | 464.0 | 517.7 |

A mortality release adds only 2 TPH; the deficit is missing ingress, not excess mortality. An
ingress response would be needed, and it would be fitted to the interval's own new stems.

The pulse intervals have no event record. The 2008–2024 interval is also removed by the tree-84
screen from the expanded 31/52 fold, so the input changes nothing there.

## 4. Consequence

The explicit input is available and validated at the contract level, but the event inventory
cannot populate the intervals that need it. No bundle or engine change ships; W38 stays.

## Reproduce

- Event CSV: `~/workspace/bwbs-work/disturbance_dense.csv`.
- Dense interval: `probe_dense_event_{base,dist,dist2}/`.
- Probe tests: `tests/test_calibration_probe.py`.
