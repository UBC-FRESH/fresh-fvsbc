# Fire before/after intervals from raw PSP visits: only two exist

Status: **data block.** No fire-response term can be fitted.

## 1. The attempt

The 96 severity-rated fire events at 95 sites were expanded into before/after intervals directly
from `faib_sample_byvisit.csv` and `faib_tree_detail.csv`:

- pre = latest visit before the fire year;
- post = earliest visit after the fire year;
- BA/TPH from the live tree rows at each visit;
- severity from the burn-severity rating.

This includes sites outside the current calibration set.

## 2. Result

Only **2 of 96** events have both a pre-fire and a post-fire visit:

| Rating | Intervals | Median BA ratio | Median TPH ratio | Years |
| --- | ---: | ---: | ---: | ---: |
| medium | 1 | 0.27 | 0.14 | 22 |
| unburned | 1 | 1.34 | 0.99 | 20 |

The other 94 events are single-visit sites or have the fire outside the PSP measurement window.
The raw PSP network is not a fire-response dataset: the severity polygons overlap sites, but the
visits needed to measure the response are absent.

## 3. Consequence

No fire-response term can be fitted or validated. The two usable events are the same intervals
already documented in `disturbance-fire-response.md`. Expanding to sites outside the calibration
set does not add usable events.

This is a measurement-layout block, not a data-access block: the public layers are resolved, but
the PSP visits around the fires do not exist.

## Reproduce

- `~/workspace/bwbs-work/fire_before_after.csv` (2 rows).
- Inputs: `faib_header.csv`, `faib_sample_byvisit.csv`, `faib_tree_detail.csv`,
  `disturbance-data/site_fire_severity_pairs.csv`.
