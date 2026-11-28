# CDF cycle-history term: implementable, but not improving

Status: **negative.** W38 stays; no engine or bundle change.

## 1. First attempt was inert

A `SAVE` pair (`LASTBAX`, `LASTQMD`) in `morts.f` changed **zero of 83 intervals**. `MORTS` is
called many times per cycle with the same BA/QMD, so the saved values were overwritten and the
history delta was always zero.

## 2. Correct cycle-boundary state

The state was moved to an `ICYC` boundary inside `MORTS`:

- `ICYC = 1`: initialise `LASTBAX`, `LASTQMD`, set history deltas to zero;
- `ICYC` changes: `HSTDBA = BAX − LASTBAX`, `HSTDQD = QMDCM − LASTQMD`, then update the saved
  values.

MORTS can then be called repeatedly within a cycle without erasing the prior-cycle delta. This
changed **5 of 83 intervals**.

## 3. Result (expanded clean fold, 5-year cycles)

| Build | Test BA MAE | Test TPH MAE | Train BA MAE | Train TPH MAE |
| --- | ---: | ---: | ---: | ---: |
| W38, cycles 5 | **2.406** | **200.826** | 1.938 | 164.041 |
| W38 + history, threshold 1.0, ×0.7 | 2.428 | 200.858 | 1.938 | **163.984** |

The history term changes five intervals. It helps train TPH by 0.06 and worsens held-out BA/TPH.
The changed intervals include both over-predicted and under-predicted stands; prior BA gain does
not separate the sign.

## 4. Consequence

The cycle-history mechanism now works technically, but the term does not improve both BA and TPH.
W38 remains the shipped CDF change (engine 0.4.18). The dense mixed sign remains an ingress pulse
that prior BA/QMD growth does not identify.

## Reproduce

- Fold: `probe_cdf_w41c_cycles5/` against `probe_cdf_w38_cycles5/`.
- Earlier inert attempts: `probe_cdf_w40_executed/`, `probe_cdf_w41_expanded/`.
