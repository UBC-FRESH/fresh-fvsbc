# Yield benchmark: FVS-BC, VDYP and TIPSY on the same PSP stands

Status: benchmark harness complete; results in `yield-comparison-1.0.md`.
Scope: 11 forested BC zones in principle; 8 zones with usable stands here.

## 1. Question

The 1.0.0 release is calibrated against PSP BA and TPH. It says nothing about
how FVS compares with the two operational BC yield tools. This benchmark asks,
on the same measured stands and the same lower DBH limit:

1. how far each model's BA, TPH, merchantable volume and top height are from the
   second measurement; and
2. where each model wins.

## 2. Stand selection

Source: the same FAIB PSP interval table used for calibration
(`intervals.csv`, 17,151 intervals).

Eligible intervals:

- BEC zone in scope, interval 5–20 years;
- start BA ≥ 15 m²/ha, TPH ≥ 100, QMD ≥ 7 cm;
- breast-height age 15–130 and site index 8–36 m;
- leading species ≥ 30 % of BA;
- a measured second visit with BA, TPH, volume and top height.

Selection is deterministic and stratified: within each zone, stands are sorted
by start BA and sampled evenly up to 40. The result is **320 stands** across
BWBS, CDF, CWH, ESSF, ICH, IDF, SBPS and SBS. MS, MH and PP had no interval
passing every filter, which is itself a sample-size finding.

## 3. Common denominator

All three models see trees with **DBH ≥ 7.5 cm**, which is VDYP's primary
utilization layer.

Top height is the **dominant** height (PHF-weighted mean of the tallest 200
trees per hectare), because FVS reports `TopHt` for the dominant band rather
than the plot maximum. `top-height-definition.md` carries the evidence; the
shared estimator is `fresh_fvsbc.backtest.dominant_height`.

For FVS the tree list is filtered before the run; for VDYP the layer's
`BASAL_AREA_75`/`STEMS_PER_HA_75` are built from the same filter; the PSP
observed BA/TPH/volume at both visits are recomputed on the same filter.

## 4. Model inputs

| Input | FVS-BC 1.0.0 | VDYP 7 (forward) | TIPSY 4.5 |
| --- | --- | --- | --- |
| Engine | `fresh-fvsbc-pyfvs 0.4.18` + default bundle | `bcgov/vdyp` `vdyp-forward` 1.3.0 | licensed TIPSY 4.5 `.tab` database |
| Tree list | measured trees, 7.5 cm+ | stand layer (BA, TPH, species %) | table lookup |
| Species | full 2-letter PSP codes | VDYP SP0 groups from the same species | TIPSY table species |
| Site index | observed leading-species SI | observed SI | observed SI |
| Age | observed breast-height age per tree | observed stand age | observed total age + interval |
| Regime | unmanaged | natural (forward) | natural (`N`), planted (`P`) sensitivity |

FVS keywords: `SITECODE` carries the stand's own leading species and site index,
not the calibration probe's `FD 20` placeholder. That matters: the probe's
placeholder would handicap FVS against two models that get the observed SI.

## 5. How TIPSY is run here

TIPSY is not abstracted away or approximated. The server holds a licensed TIPSY
4.5 installation (`Database/` with 96 `.tab`/`.taf` pairs) and FEMIC runs
BatchTIPSY Composer under Wine through `tipsybtc-wine.sh`; a recorded model
build (`btc_manifest-tsa08_model_build_tsa08.json`) shows `exit_code: 0` in
9.3 s for a `/TSR` run.

For this benchmark the tables are queried through **fresh-tipsy 0.1.0**, the
supported Python interoperability layer over the same licensed database, using
`CurveEngine.point(CurveQuery(...))`. Each stand is queried three ways:
the table's default untreated run at the start and end age, the planted (`P`)
family as a managed-regime sensitivity, and a **density-matched** untreated run
(the block whose projected TPH at the start age is closest to the observed TPH).
The density-matched run is the primary comparison, because TIPSY run blocks are
establishment densities and no absolute level is transferable without one.

Species mapping:

- PL→PLI; FD→FDI (FDC on CWH/CDF); HW→HWI (HWC on CWH/CDF);
- CW→CW; SS→SS; SW/SE/SB/SX→SW; AT→AT; DR→DR;
- BL, EP and other species have no TIPSY table and are reported as
  `unsupported_species`.

264 of 320 stands resolve a TIPSY table; the other 56 are BL/EP or DR site
indices outside the table range.

## 6. Reproduce

```bash
python notes/reference/benchmark/build_yield_benchmark.py \
  --intervals ~/workspace/bwbs-work/calib/intervals.csv \
  --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
  --out-dir ~/workspace/bwbs-work/yield-benchmark --per-zone 40

# VDYP 7 forward, from the built HCSV inputs (see "VDYP runner" below)
java -cp "$VDYP_CP" RunHcsv \
  yield-benchmark/vdyp/VDYP7_INPUT_POLY.csv \
  yield-benchmark/vdyp/VDYP7_INPUT_LAYER.csv \
  yield-benchmark/vdyp/vdyp_yield.csv 0 300 1

# TIPSY 4.5 tables, via fresh-tipsy
export TIPSY_DATABASE=/path/to/tipsy/Database
fresh-tipsy db extract --source "$TIPSY_DATABASE" --out /path/to/tipsy-cache
PYTHONPATH=/path/to/fresh-tipsy/src \
python notes/reference/benchmark/tipsy_benchmark.py \
  --benchmark yield-benchmark/benchmark_stands.csv \
  --catalog /path/to/tipsy-cache/manifest.json --source "$TIPSY_DATABASE" \
  --out yield-benchmark/tipsy/tipsy_yield.csv

PYTHONPATH=notes/reference/benchmark:src python notes/reference/benchmark/compare_yield_benchmark.py \
  --benchmark yield-benchmark/benchmark_stands.csv \
  --intervals ~/workspace/bwbs-work/calib/intervals.csv \
  --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
  --vdyp yield-benchmark/vdyp/vdyp_yield.csv \
  --tipsy yield-benchmark/tipsy/tipsy_yield.csv \
  --out-dir yield-benchmark
```

### VDYP runner

`RunHcsv.java` (this directory) wraps the VDYP forward engine so it reads the
two HCSV files and writes `Output_YldTbl.csv`, with no console and no database.
It targets the open-source `bcgov/vdyp` library, not the Windows VDYP7 build:

```bash
# JDK 21 and the Maven wrapper that ships with the repository
export JAVA_HOME=/path/to/jdk-21
cd /path/to/vdyp
./lib/mvnw -B -DskipTests -Dformatter.skip -pl :vdyp-extended-core -am install
./lib/mvnw -B -q -pl :vdyp-extended-core dependency:build-classpath \
  -Dmdep.outputFile=/path/to/cp.txt -DincludeScope=runtime

# opencsv excludes commons-logging, which VDYP's logger needs at run time
export VDYP_CP="$(cat /path/to/cp.txt):/path/to/commons-logging.jar"
javac -cp "$VDYP_CP" -d . notes/reference/benchmark/RunHcsv.java
```

The engine reports each skipped polygon on stderr; a `processed=0 skipped=N`
line means the HCSV input failed validation, most often because `FEATURE_ID`
is not numeric or the species columns are not interleaved
`SPECIES_CD_n,SPECIES_PCT_n`.

## 7. Limits

- The benchmark measures one interval per stand, not a long projection.
- TIPSY is a managed-stand model; the natural tables are the fair start, and the
  planted tables are a sensitivity, not a like-for-like regime.
- BL/EP stands cannot be compared with TIPSY at all.
- Volume definitions differ: FVS `MCuM`, VDYP `PRJ_VOL_CU`, TIPSY
  `volume_merch`. They are close-utilization merchantable volumes but not
  identical estimators.
- Site index for VDYP/TIPSY is the PSP leading-species SI; FVS uses the same
  value through `SITECODE`.
