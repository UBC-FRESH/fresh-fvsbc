# fresh-fvsbc 1.0.0: final calibration baseline

Status: **published 1.0.0** (wrapper and wheel). Engine `fresh-fvsbc-pyfvs 0.4.18`; wrapper `1.0.0`.
All zones/subzones are **C**; the project owner accepted the documented limits.

## 1. What ships

- 11 forested BC zones on V3; CMA out of scope.
- Zone bundles: CWH, SBS, MH, CDF, PP. Engine-only: IDF, ICH, BWBS, SBPS, MS, ESSF.
- Subzone bundles: SBSmc2, SBSmw, SBSwk2, SBSdw1. Withdrawn: SBSmk1, SBPS, MS, ESSF.
- Engine patches W2–W38 (CDF W30/W38, CW W37, SBS W18/W22/W28, CWH W11/W21, …).
- Frozen validation matrix: `notes/reference/calibration-matrix.md`.

## 2. Support gate

`notes/reference/calibration/ab-reviews/owner-acceptance.json` records the project-owner acceptance
of the C-tier limits, dated 2026-11-29. No independent A/B reviewer records were supplied.

## 3. Data-policy audit

`scripts/check_site_ids.py` scans tracked text files for BC PSP site identifiers. It reports zero
violations; `tests/test_site_ids.py` enforces it. The historical notes use anonymized `PSP####`
tokens; the mapping is kept outside the repository.

## 4. Artifact audit

- `tests/test_default_bundles.py::test_the_data_files_match_the_calibration_record` proves every
  default bundle is byte-identical to `notes/reference/calibration`.
- Withdrawn bundles are absent from `DEFAULT_BUNDLES` and from the wheel data.
- Every applied patch is listed in `.github/workflows/wheels.yml` and documented in
  `notes/reference/calibration/README.md` and the matching evidence note.

## 5. Install and verify

```
pip install "fresh-fvsbc[fvs]==1.0.0"
python -c "import fresh_fvsbc, importlib.metadata as m; print(fresh_fvsbc.__version__, m.version('fresh-fvsbc-pyfvs'))"
```

Expected: `1.0.0 0.4.18`.

## 6. Known limits

- CDF dense >100 m²/ha TPH is mixed-sign; no remaining covariate signal (documented).
- Fire response has 2 usable before/after intervals.
- CDF `cdf-v3` under 5-year cycles: BA improves, TPH +2.8 MAE; the one-cycle release fold improved
  both.
- W38 train TPH 164.062 → 164.099 (flat).
- No independent A/B reviews; all cells C under owner acceptance.
