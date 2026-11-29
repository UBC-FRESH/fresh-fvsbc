# FVS top height: definition, not bias

Status: **diagnosed and corrected.** No engine change is warranted.
Evidence: `~/workspace/bwbs-work/yield-benchmark/top_height_definitions.csv`.

## 1. The claim under test

`yield-comparison-1.0.md` reported FVS top height as biased low:

- pooled −4.34 m, MAE 4.38 m;
- CWH −7.0 m, MAE 7.03 m.

FVS is not obviously wrong: it reports `TopHt`, the height of the dominant and
co-dominant trees. The calibration backtest compares that with the **single
tallest measured tree** in the PSP plot (`HEIGHT` maximum). Those are different
estimators, so part of the gap is definition.

The discriminator is year zero: a definition difference is present before any
growth, while a growth bias accumulates over the interval.

## 2. Year-zero test

Observed definitions built from the same live trees (DBH ≥ 7.5 cm, `PHF_TREE`
weighted), against FVS `TopHt` at the start year:

| Zone | tallest tree | top 100 TPH | top 200 TPH | dominant 10 % |
| --- | ---: | ---: | ---: | ---: |
| BWBS | −2.54 | −1.41 | −0.69 | −0.35 |
| CDF | −3.57 | −1.37 | +0.46 | −0.68 |
| CWH | −5.19 | −1.69 | +0.15 | −0.77 |
| ESSF | −4.19 | −1.29 | +0.43 | −0.35 |
| ICH | −4.83 | −1.83 | −0.35 | −0.41 |
| IDF | −4.41 | −1.18 | +0.53 | −0.58 |
| SBPS | −2.32 | −1.25 | −0.74 | −0.34 |
| SBS | −3.31 | −1.73 | −0.91 | −0.10 |
| **Pooled** | **−3.79** | **−1.47** | **−0.14** | **−0.45** |

The whole pooled bias is present at year zero against the tallest tree, and it
disappears against a top-200 or dominant-10 % definition. **FVS's height at the
start of the projection is correct; the old comparison was not.**

## 3. Resolution

The benchmark now records `top_height_dom` (PHF-weighted mean of the tallest
200 trees per hectare) at both visits and uses it as the observed top height.
The estimator is exposed as `fresh_fvsbc.backtest.dominant_height` and covered
by `tests/test_top_height.py`.

FVS predictions are unchanged; only the observed side of the comparison moved.

## 4. Corrected result

End-state MAE against the dominant definition:

| Zone | tallest tree (old) | top 200 (new) |
| --- | ---: | ---: |
| BWBS | 2.89 | 1.07–1.31 |
| CDF | 5.05 | 1.30–2.06 |
| CWH | 7.03 | 2.22–2.87 |
| ESSF | 5.14 | 1.53–1.68 |
| ICH | 4.50 | 1.34–1.72 |
| IDF | 4.53 | 1.27–1.28 |
| SBPS | 2.30 | 1.03–1.10 |
| SBS | 3.60 | 1.16–1.53 |

Pooled: **MAE 1.52 m, bias −0.49 m**; interval change MAE 1.14 m. The success
criterion — CWH top-height MAE 7.03 → ≤ 3.0 m with BA/TPH untouched — is met at
**2.22 m**.

## 5. What this does and does not settle

- It settles FVS's internal height behaviour: the model is consistent with a
  dominant-band definition to about half a metre at year zero, and its height
  *growth* is within 1.1–1.8 m per interval in every zone.
- It does **not** make cross-model height levels directly comparable. VDYP's
  `PRJ_DOM_HT` and TIPSY's `height_top` are yet other estimators; against the
  dominant definition VDYP sits about +4.7 m and TIPSY +5.2 m, which is a
  definitional offset of the same kind, not evidence that those models are
  wrong. Cross-model height *change* remains the fair comparison.
- No calibration bundle or engine patch is added. Adding one to chase the old
  −4 m number would have biased the model upward against a metric FVS does not
  report.

## 6. Reproduce

```bash
PYTHONPATH=notes/reference/benchmark:src \
python notes/reference/benchmark/top_height_definitions.py \
  --benchmark ~/workspace/bwbs-work/yield-benchmark/benchmark_stands.csv \
  --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
  --runs ~/workspace/bwbs-work/yield-benchmark/fvs_runs_fair \
  --out ~/workspace/bwbs-work/yield-benchmark/top_height_definitions.csv
```
