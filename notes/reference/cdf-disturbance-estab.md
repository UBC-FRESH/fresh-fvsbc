# Post-disturbance ingress (ESTAB) from the event input

Status: **implemented and tested; no bundle/engine change ships.**

## 1. The input

`--disturbance CSV` now accepts optional `ingress_tph_per_year` and `ingress_years`. A matching
interval gets an `ESTAB` block with `NATURAL` lines split across FD/BG/AC and the projection cycles.
This is a post-disturbance ingress response, separate from the mortality factor.

## 2. Dense 2008–2024 test

Event: harvest, severity 1, `ingress_tph_per_year=3.0`, `ingress_years=16`; 4-year cycles.

| Build | Predicted BA | Predicted TPH | Observed TPH |
| --- | ---: | ---: | ---: |
| W38 | 123.0 | 439.0 | 517.7 |
| + post-harvest ESTAB | 123.0 | **499.0** | 517.7 |

TPH error improves −78.7 → −18.7. BA is unchanged; against the corrected observed BA (123.8) the
model was already close.

## 3. Expanded 31/52 fold

The only interval with an explicit event is 2008–2024, which the tree-84 typo screen removes from
the expanded fold. The fold is therefore unchanged. The 1977–1987 and 1987–1997 pulse intervals
have no event record, so the ESTAB response cannot apply to them.

## 4. Consequence

The post-disturbance ingress mechanism works and closes most of the 2008–2024 TPH gap, but it does
not improve BA and cannot be tested on the expanded fold with the available events. No ship; W38
remains the CDF change.

The mechanism is ready for a future event table that covers the pulse intervals.

## Reproduce

- Event CSV: `~/workspace/bwbs-work/disturbance_dense_estab.csv`.
- Dense runs: `probe_dense_estab_{base,dist}/`.
- Tests: `tests/test_calibration_probe.py::test_disturbance_ingress_builds_the_estab_block`.
