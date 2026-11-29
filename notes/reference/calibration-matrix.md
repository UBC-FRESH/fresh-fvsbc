# Calibration matrix: 1.0-rc baseline

Status: **frozen for 1.0.0 (2026-11-29).** Engine `fresh-fvsbc-pyfvs 0.4.18`, wrapper `1.0.0`.
All zones/subzones are tier **C** (provisional, unsigned); no A/B cells are claimed. The project owner accepted the C-tier limits in `calibration/ab-reviews/owner-acceptance.json`.

## 1. Method

- Data: province-wide FAIB PSP intervals.
- Folds: stable-DBH-limit intervals (`--stable-dbh-limit`); 20% site splits where a split exists.
- Zone samples: `--per-bec 10` (CDF expanded to `--per-bec 200`); subzones use their full clean fold.
- Screens: `--max-dbh-growth-rate 5.0` and `--max-unaccounted-removal 0.1` where noted in the evidence.
- Metrics: BA and TPH bias / MAE, m²/ha and TPH. CDF and CWH use 5-year cycles; CWH A/B is
  separate.
- The engine is the same 0.4.18 for every row; W37 affects CWH, W38 affects CDF only.

## 2. Zone matrix

BA / TPH MAE. `base` is the engine without the zone bundle; `shipped` is the default bundle.
`none` means the zone bundle is withdrawn and the engine runs bare.

| Zone | Tier | Fold (n) | Base BA / TPH | Shipped BA / TPH | Bundle |
| --- | --- | --- | ---: | ---: | --- |
| IDF | C | train 162 | 3.210 / 323.189 | — | none |
| ICH | C | train 212 | 4.722 / 489.023 | — | none |
| CWH | C | test 65 | 5.588 / 206.706 | **3.381 / 171.491** | `cwh-v3` |
| CWH | C | train 142 | 6.156 / 331.486 | **4.263 / 269.124** | `cwh-v3` |
| SBS | C | test 40 | 7.010 / 543.087 | **6.760 / 538.586** | `sbs-v3` |
| SBS | C | train 104 | 4.687 / 333.735 | **4.617 / 331.783** | `sbs-v3` |
| BWBS | C | train 50 | 4.661 / 372.299 | — | none (`bwbs-v3` empty) |
| SBPS | C | test 7 | 11.332 / 846.785 | — | none (withdrawn) |
| SBPS | C | train 20 | 5.805 / 490.232 | — | none |
| MH | C | test 3 | 2.710 / 99.700 | **2.043 / 85.700** | `mh-v3` |
| MH | C | train 14 | 4.770 / 444.523 | **3.443 / 395.837** | `mh-v3` |
| CDF | C | test 31 | 3.795 / 198.012 | **2.406 / 200.826** | `cdf-v3` |
| CDF | C | train 52 | 3.622 / 163.388 | **1.938 / 164.041** | `cdf-v3` |
| MS | C | test 11 | 4.768 / 307.088 | — | none (withdrawn) |
| MS | C | train 62 | 4.634 / 584.029 | — | none |
| ESSF | C | test 25 | 5.493 / 394.891 | — | none (withdrawn) |
| ESSF | C | train 174 | 5.847 / 534.627 | — | none |
| PP | C | test 4 | 2.007 / 80.250 | **1.257 / 79.750** | `pp-v3` |
| PP | C | train 12 | 2.506 / 40.538 | **1.839 / 38.774** | `pp-v3` |

CDF is the one documented trade: BA improves strongly, held-out TPH is 2.8 TPH MAE worse under
5-year cycles; the one-cycle fold (the W38 release evidence) improved both.

## 3. Subzone matrix

| Subzone | Tier | Fold (n) | Base BA / TPH | Shipped BA / TPH | Bundle |
| --- | --- | --- | ---: | ---: | --- |
| SBSmc2 | C | test 34 | 7.294 / 676.909 | **6.248 / 655.001** | `sbsmc2-v3` |
| SBSmc2 | C | train 134 | 7.746 / 495.093 | **6.754 / 467.614** | `sbsmc2-v3` |
| SBSmk1 | C | test 38 | 5.143 / 381.370 | — | none (withdrawn) |
| SBSmk1 | C | train 149 | 4.810 / 430.224 | — | none |
| SBSmw | C | test 43 | 4.880 / 239.047 | **4.774 / 231.163** | `sbsmw-v3` |
| SBSmw | C | train 175 | 4.062 / 139.374 | **4.000 / 139.138** | `sbsmw-v3` |
| SBSwk2 | C | test 28 | 3.778 / 244.463 | **3.774 / 221.480** | `sbswk2-v3` |
| SBSwk2 | C | train 119 | 4.182 / 441.294 | **4.005 / 372.726** | `sbswk2-v3` |
| SBSdw1 | C | test 10 | 6.717 / 221.797 | **4.243 / 210.562** | `sbsdw1-v3` |
| SBSdw1 | C | train 53 | 7.808 / 215.490 | **6.794 / 210.551** | `sbsdw1-v3` |
| SBSmc | C | test 24 | 1.930 / 71.165 | — | none |
| SBSmc | C | train 95 | 2.541 / 69.148 | — | none |

## 4. Shipped inventory

Default bundles (`DEFAULT_BUNDLES`): `bwbs-v3`, `cdf-v3`, `cwh-v3`, `mh-v3`, `pp-v3`, `sbs-v3`,
`sbsmc2-v3`, `sbsmw-v3`, `sbswk2-v3`, `sbsdw1-v3`, `recruitment-bc-v1`.

Withdrawn (files kept only as historical calibration records): `sbsmk1-v3`, `sbps-v3`, `ms-v3`,
`essf-v3`.

Every shipped bundle has a note under `notes/reference/`; every engine patch W2–W38 is applied in
`.github/workflows/wheels.yml` and has a reference note.

## 5. Open defects and dispositions

| Defect | Disposition | Evidence |
| --- | --- | --- |
| CDF dense >100 TPH mixed sign | documented limit; no remaining covariate signal | `cdf-dense-residual-final.md`, `cdf-tree-ingress-negative.md`, `cdf-disturbance-estab.md` |
| Fire response (2 usable intervals) | data block | `fire-before-after.md`, `disturbance-fire-response.md` |
| A/B support cells | C tier; signed review pending | `ab-review-packet.md` |
| W38 train TPH +0.037 | documented trade | `w38-cdf-qmd-ramp.md` |

## 6. Why this is a release candidate, not 1.0 final

All zones are C. The evidence and validation are complete, but no independent signed A/B review
has been received. `ab-review-packet.md` defines the review and sign-off record. 1.0 final is gated
on those signatures; 1.0.0rc1 is the honest baseline.
