# Yield comparison: FVS-BC vs VDYP vs TIPSY on PSP stands

Status: **benchmark run complete.** 320 stands, 8 BEC zones, one interval each.
Harness and method: `yield-benchmark.md`. Data: `yield_comparison.csv` and
`yield_comparison_summary.csv` under `~/workspace/bwbs-work/yield-benchmark/`.

## 1. What was compared

The same measured stand, the same lower DBH limit (7.5 cm), the same site
index and the same interval, run through:

| Model | Version | What it received |
| --- | --- | --- |
| FVS-BC | `fresh-fvsbc-pyfvs 0.4.18`, default bundles | the measured tree list |
| VDYP | `bcgov/vdyp` forward 1.3.0 | BA, TPH, species %, age, SI, BEC |
| TIPSY | licensed TIPSY 4.5 database via `fresh-tipsy 0.1.0` | species, SI, age, density-matched run |

Stand composition:

| Zone | n | Start BA | Start TPH | SI | Age (BH) | Interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BWBS | 40 | 33.2 | 1754 | 18.0 | 65 | 10 |
| CDF | 40 | 50.2 | 928 | 27.5 | 68 | 7 |
| CWH | 40 | 66.9 | 1349 | 28.2 | 65 | 9 |
| ESSF | 40 | 37.4 | 1204 | 15.8 | 83 | 11 |
| ICH | 40 | 40.9 | 1375 | 21.6 | 70 | 11 |
| IDF | 40 | 32.8 | 1064 | 18.5 | 77 | 10 |
| SBPS | 40 | 29.9 | 1934 | 17.6 | 60 | 11 |
| SBS | 40 | 35.2 | 1592 | 20.0 | 53 | 11 |

Coverage: FVS 320/320, VDYP 316/320, TIPSY 264/320 (BL/EP and some DR site
indices have no table).

## 2. Year-zero initialisation (model minus observed)

| Model | BA | TPH | Volume | Top height |
| --- | ---: | ---: | ---: | ---: |
| FVS | −0.5 | −1.6 | −32.1 | −3.8 |
| VDYP | −4.3 | −546.6 | +51.5 | −0.1 |
| TIPSY (matched) | +15.0 | −183.6 | +246.6 | +0.8 |

FVS starts from the measured tree list, so its year-zero BA/TPH is essentially
exact. VDYP's VRI reconstruction discards small stems (TPH −541) and lowers BA.
TIPSY run blocks are establishment densities; even the closest-density run does
not reproduce a measured mid-rotation stand.

This is why the comparison reports **change** as well as **end state**.

## 3. End state at the second measurement

BA MAE (m²/ha):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 4.41 | 6.04 | 17.46 |
| CDF | 4.60 | 2.35 | 25.49 |
| CWH | 7.69 | 5.27 | 22.93 |
| ESSF | 6.63 | 6.42 | 26.48 |
| ICH | 5.70 | 5.97 | 17.61 |
| IDF | 3.79 | 4.68 | 20.25 |
| SBPS | 5.26 | 6.33 | 18.89 |
| SBS | 5.72 | 5.26 | 14.22 |

TPH MAE:

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 306 | 675 | 501 |
| CDF | 52 | 114 | 255 |
| CWH | 125 | 398 | 421 |
| ESSF | 184 | 413 | 260 |
| ICH | 218 | 511 | 292 |
| IDF | 186 | 385 | 208 |
| SBPS | 240 | 745 | 440 |
| SBS | 205 | 484 | 328 |

Merchantable volume MAE (m³/ha):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 48.8 | 53.5 | 206.0 |
| CDF | 77.1 | 88.3 | 475.8 |
| CWH | 148.7 | 196.5 | 591.7 |
| ESSF | 65.9 | 79.4 | 379.4 |
| ICH | 66.0 | 101.6 | 305.1 |
| IDF | 43.9 | 76.6 | 237.0 |
| SBPS | 65.7 | 45.3 | 277.9 |
| SBS | 65.9 | 74.4 | 180.1 |

Top height MAE (m):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 2.89 | 1.11 | 3.91 |
| CDF | 5.05 | 0.97 | 7.83 |
| CWH | 7.03 | 2.30 | 6.39 |
| ESSF | 5.14 | 1.27 | 5.39 |
| ICH | 4.50 | 1.57 | 5.94 |
| IDF | 4.53 | 1.36 | 4.40 |
| SBPS | 2.30 | 1.25 | 3.32 |
| SBS | 3.60 | 2.02 | 3.92 |

## 4. Interval change

ΔBA MAE (m²/ha):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 4.48 | 3.68 | 4.70 |
| CDF | 4.17 | 1.96 | 3.01 |
| CWH | 7.29 | 3.52 | 4.09 |
| ESSF | 6.41 | 5.94 | 6.21 |
| ICH | 5.69 | 3.89 | 4.21 |
| IDF | 3.60 | 3.91 | 3.34 |
| SBPS | 4.95 | 4.45 | 4.39 |
| SBS | 5.50 | 3.72 | 3.86 |

ΔTPH MAE:

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 303 | 320 | 430 |
| CDF | 51 | 49 | 44 |
| CWH | 125 | 127 | 185 |
| ESSF | 186 | 190 | 166 |
| ICH | 218 | 230 | 219 |
| IDF | 185 | 203 | 198 |
| SBPS | 240 | 334 | 302 |
| SBS | 205 | 216 | 240 |

Δvolume MAE (m³/ha):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 38.1 | 33.4 | 39.8 |
| CDF | 55.5 | 22.1 | 28.1 |
| CWH | 96.9 | 59.4 | 67.1 |
| ESSF | 51.0 | 48.3 | 59.2 |
| ICH | 56.3 | 50.7 | 56.1 |
| IDF | 30.2 | 37.4 | 41.0 |
| SBPS | 40.4 | 38.5 | 37.5 |
| SBS | 47.2 | 45.7 | 48.7 |

Δtop height MAE (m):

| Zone | FVS | VDYP | TIPSY |
| --- | ---: | ---: | ---: |
| BWBS | 1.00 | 1.11 | 0.95 |
| CDF | 1.53 | 0.87 | 0.69 |
| CWH | 2.20 | 1.93 | 1.53 |
| ESSF | 1.39 | 1.27 | 0.96 |
| ICH | 1.31 | 1.55 | 0.99 |
| IDF | 1.15 | 1.38 | 1.14 |
| SBPS | 1.02 | 1.37 | 1.20 |
| SBS | 1.07 | 1.86 | 1.42 |

## 5. Pooled result

| Model | BA MAE | TPH MAE | Volume MAE | Height MAE |
| --- | ---: | ---: | ---: | ---: |
| FVS end | 5.5 | **190** | **73** | 4.4 |
| VDYP end | **5.3** | 465 | 89 | **1.5** |
| TIPSY end | 19.8 | 346 | 321 | 5.0 |
| FVS change | 5.3 | **189** | 52 | 1.3 |
| VDYP change | **3.9** | 208 | **42** | 1.4 |
| TIPSY change | 4.1 | 232 | 46 | **1.1** |

## 6. Where each model wins

- **FVS wins density.** It is the best model on end-state TPH in 8/8 zones and
  on TPH change in 6/8. That is the variable the 1.0 calibration targeted, and
  the measured tree list gives it a real advantage VDYP and TIPSY do not get.
- **FVS wins absolute volume in 7/8 zones** (BWBS, CDF, CWH, ESSF, ICH, IDF,
  SBS); VDYP wins SBPS.
- **VDYP wins basal area level** (4/8 zones outright, effectively tied in the
  rest) **and top height in 8/8**, and it has the best volume *change* in 6/8
  zones. Its weakness is density: the VRI reconstruction drops roughly 540 TPH
  at year zero, so absolute TPH is badly low even when BA is right.
- **VDYP has the best growth response** (ΔBA best in 6/8 zones, Δvolume best in
  6/8). Its growth equations are the strongest of the three on these stands.
- **TIPSY is not a stand-level predictor without a matched regime.** Absolute
  BA/TPH/volume are far off (BA +12 m²/ha, volume +271 m³/ha even after
  density matching). Its interval *change* is competitive and it has the best
  height change, so the growth signal is good; the level is not transferable.
- **FVS top height is biased low** (pooled −4.3 m; CWH −7.0 m). That is a
  definition/curve issue, not a density issue, and it is the clearest FVS
  defect this benchmark exposes.

## 7. Limits

- One interval per stand (5–20 years), not a full rotation.
- 320 stands from 8 zones; MS, MH and PP had no interval passing the filters.
- VDYP is run from a rebuilt VRI layer, which is how VDYP is used operationally,
  but its year-zero stand is not the measured stand.
- TIPSY is queried from the licensed 4.5 table database, not from a BatchTIPSY
  regime file built for each stand; the density-matched run is the closest
  available approximation.
- BL/EP (43 stands) have no TIPSY table and are excluded from TIPSY rows.
- Volume definitions differ (FVS `MCuM`, VDYP `PRJ_VOL_CU`, TIPSY
  `volume_merch`); all are close-utilization merchantable volumes, but they are
  not the same estimator.
- FVS top height is read from `FVS_Summary_Metric.TopHt`; the PSP observation is
  the tallest measured tree. The two are not identical definitions.

## 8. Reproduction

`yield-benchmark.md` carries the commands. Provenance:

- engine `fresh-fvsbc-pyfvs 0.4.18`, wrapper 1.0.0;
- `bcgov/vdyp` at `1.3.0`, batched through `RunHcsv` over the HCSV inputs;
- TIPSY 4.5 Ministry Standard Database (February 2022 / March 2023), 96 tables,
  queried with `fresh-tipsy 0.1.0`.
