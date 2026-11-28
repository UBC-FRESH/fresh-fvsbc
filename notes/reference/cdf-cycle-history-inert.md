# CDF cycle-history term is inert in MORTS

Status: **technical block.** No engine or bundle change; engine stays at the shipped 0.4.18.

## 1. What was implemented

A within-site cycle-history term was added to `morts.f`:

- `SAVE` the previous cycle's metric BA and QMD (`LASTBAX`, `LASTQMD`);
- compute `HSTDBA = BAX − LASTBAX` and `HSTDQD = QMDCM − LASTQMD`;
- for CDF, BA >60, `HSTDBA > threshold`: multiply mortality by 0.7.

Two thresholds were built and run on the expanded clean fold: 4.0 and 1.0.

## 2. Result

**Zero of 83 intervals changed** at either threshold. The expanded fold is identical to W38:

```
test  BA 2.460  TPH 201.342
train BA 2.015  TPH 164.099
```

## 3. Why

`MORTS` is not a once-per-cycle post-growth hook. It is called more than once per cycle and before
the stand BA/QMD reflect the cycle's growth, so the saved values are overwritten with the same
current state and `HSTDBA` is effectively zero. A `SAVE` variable in `MORTS` therefore cannot see
the previous cycle's BA/QMD.

The statistical prior-*interval* model has weak and partly leaky signal (see
`cdf-within-site-history-negative.md`), and the engine has no input path for prior-interval state.
A real history term needs either:

1. a once-per-cycle hook after growth (for example `TREGRO`/`GRWCON`), or
2. prior-interval BA/QMD/ingress passed explicitly into the run.

Neither is a small calibration change.

## 4. Consequence

No history term ships. W38 remains the shipped CDF change (engine 0.4.18). The dense-stand mixed
sign stays documented; the available evidence does not support a within-site history parameter in
the current engine structure.

## Reproduce

- Builds: W40 threshold 4.0 and 1.0 in `morts.f` (reverted).
- Folds: `probe_cdf_w40_expanded/`, `probe_cdf_w40b_expanded/` against
  `probe_cdf_w38_50_expanded/`.
