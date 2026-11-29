# A/B support-cell review packet

Status: **owner acceptance recorded; independent reviews still welcome.** The 1.0.0 gate is satisfied by `notes/reference/calibration/ab-reviews/owner-acceptance.json` (project-owner acceptance of the C-tier limits, 2026-11-29).

## 1. Purpose

Raise zones/subzones from provisional (C) to A/B support by obtaining an independent review of the
calibration evidence and the shipped validation numbers.

## 2. What a reviewer receives

- Shipped versions: wrapper **1.0.0rc1**, engine **0.4.18**.
- Zone/subzone evidence notes under `notes/reference/`:
  - CDF: `w30-cdf-high-ba.md`, `w38-cdf-qmd-ramp.md`
  - CWH: `w11-cwh-height.md`, `w37-cw-engine-dgm.md`
  - SBS: `sbs-subzone-gap.md`, `sbsmc2-*.md`, `w18-sbs-bl-dg` evidence
  - MS/PP/ESSF: bundle notes and `dbh-limit-break.md`
- Fold commands: `scripts/run_calibration_probe.py` invocations recorded in each note.
- Acceptance rules: held-out and train BA/TPH MAE; negative results are recorded.

## 3. Reviewer checklist

1. Re-run at least one held-out fold per zone from the recorded command.
2. Confirm the data screens (`--stable-dbh-limit`, `--max-dbh-growth-rate`,
   `--max-unaccounted-removal`) are disclosed and justified.
3. Check the claimed support tier against `fresh_fvsbc.support.ZONE_PATH` and the reason text.
4. Sign off, reject, or request changes with specific evidence.

## 4. Sign-off record

A signed record uses the fields in
`notes/reference/calibration/ab-review-template.json`:

- `reviewer`, `affiliation`, `date`
- `scope` (zones/subzones/bundles)
- `decision` (`approved_a`, `approved_b`, `rejected`, `changes_requested`)
- `evidence` (commands/notes used)
- `comments`

Until one of these is provided, the support cells remain C and the claim stays provisional.

## 5. What is needed from the project owner

Designate one or more independent reviewers and provide their signed records. This is an external
human step; it cannot be produced from the PSP data or the engine.
