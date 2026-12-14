# KC candidate ws4 integration test

Date: 2026-11-02
Status: **integration test failed to meet even-flow target**
Dataset: candidate BEC/recruitment recipe
Run: `ws4 optimize` with the 27,000 m³/decade even-flow target

## Compile

- 211 fragments
- 102 treatments
- `ws4 validate` passes

This proves the candidate recipe can be compiled into a valid ws4 dataset.

## Optimization

Command:

```text
ws4 optimize
  --dataset kc_dataset_candidate2
  --targets ws4/targets_kc_evenflow.yaml
  --initial-schedule kc_run_candidate2/selection_smoke.csv
  --years 200
  --iterations 1000
  --time-limit 00:05:00
  --threads 4
  --seed 42
```

Result:

- 145 blocks scheduled
- constraint feasible
- 35 target rows below, 3 met, 3 above
- product yield floor rows: **8,393–18,465 m³/period**
- mean: **12,709 m³/period**
- target: **27,000 m³/period**
- incumbent objective: 1,228,649,844

The even-flow target is not met.

## Diagnosis

This is not a mortality-curve result. The candidate multi-entry curves imply
about 29,000–55,000 m³/decade in the prototype arithmetic, but the ws4
schedule produces 8,000–18,000 m³/period.

The likely cause is that the compiled stage recipe and the smoke schedule
apply only the first treatment per block; they are not reproducing the
six-entry multientry sequence used to build the candidate curves. The
treatment chaining / stage transition behavior must be checked before the
dataset is treated as a selection model.

## What is valid

- the candidate curves compile;
- the dataset validates;
- the optimizer runs;
- the constraint layer is feasible.

## What is not valid

- the even-flow target is not met;
- the schedule is not a six-entry selection sequence;
- the 27k target cannot be used as an AAC;
- no claim of a calibrated long-run model.

## Next

1. Inspect the compiled treatments and `new_track` chains.
2. Confirm whether a block can re-enter stages 2–6.
3. Build a schedule that actually applies repeated entries.
4. Rerun the optimizer.
5. Only then compare with the 29k–55k prototype range.

Files:

- `kc-ws4-candidate-targets.csv`
- `kc-ws4-candidate-optimization.json`
