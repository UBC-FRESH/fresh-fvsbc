# fresh-fvsbc 1.0.0rc1: calibration baseline

Status: **published 1.0.0rc1** (wrapper and wheel). Engine `fresh-fvsbc-pyfvs 0.4.18`; wrapper `1.0.0rc1`.
All support cells are **C** (provisional, unsigned).

## What is in the candidate

- 11 forested BC zones on V3; CMA out of scope.
- Zone bundles: CWH, SBS, MH, CDF, PP; engine-only for IDF, ICH, BWBS, SBPS, MS, ESSF.
- Subzone bundles: SBSmc2, SBSmw, SBSwk2, SBSdw1.
- Engine patches W2–W38, including W30/W38 CDF mortality and W37 CW height.
- Calibration matrix: `notes/reference/calibration-matrix.md`.

## Install and verify

```
pip install "fresh-fvsbc[fvs]==1.0.0rc1"
python -c "import fresh_fvsbc, importlib.metadata as m; print(fresh_fvsbc.__version__, m.version('fresh-fvsbc-pyfvs'))"
```

Expected: `1.0.0rc1 0.4.18`.

## Known limits

- CDF dense >100 m²/ha TPH is mixed-sign; no remaining covariate signal (documented).
- Fire response has 2 usable before/after intervals.
- No signed A/B reviews; all zones C.
- CDF `cdf-v3` under 5-year cycles: BA improves, TPH +2.8 MAE; one-cycle release evidence improved both.
- W38 train TPH 164.062 → 164.099 (flat).

## 1.0-final gate

Signed independent reviews using `notes/reference/calibration/ab-review-template.json`, or an
explicit project-owner acceptance of the C-tier limits. Until then, this is the candidate.
