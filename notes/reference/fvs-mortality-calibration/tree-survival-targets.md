# Tree-level survival targets for IDFdk3 and IDFxm

Date: 2026-11-02
Status: empirical target, not an FVS calibration
Source: FAIB PSP tree detail, visits 1965–2022
Related plan: `notes/plans/fvs-mortality-calibration-idf.md`

## Method

- Select FAIB PSP sites whose BEC is `IDFdk3` or `IDFxm`.
- Use consecutive visits per site–plot, 2–40 years apart.
- Start with live trees (`LV_D=L`) with positive `PHF_TREE`.
- Match by `TREE_NO` at the next visit.
- A tree is:
  - **dead** if it is `LV_D=D` at the next visit;
  - **missing** if it is absent from the next visit;
  - **live** otherwise.
- Annual mortality rate is `dead / (live × years)`; missing trees are
  excluded from exposure and reported separately.
- Aggregate by BEC, species group, DBH class, and stand BA class.

Data volume:

| Item | Count |
|---|---:|
| Intervals | 328 |
| Sites | 186 |
| Live tree records | 46,756 |
| Dead trees | 5,988 |
| Missing trees | 922 |
| Aggregate cells | 104 |

Missing rate is 1.97% of tree records. Missing is not death; it is a potential
bias and is kept separate.

## Overall rates

| BEC | Group | Trees | Dead | Annual mortality | 10-year probability |
|---|---|---:|---:|---:|---:|
| IDFdk3 | FD | 26,145 | 1,347 | 0.584% | 5.69% |
| IDFdk3 | PL | 13,923 | 3,841 | 3.149% | 27.4% |
| IDFdk3 | HW | 1,192 | 284 | 2.649% | 23.5% |
| IDFdk3 | SE | 836 | 68 | 1.060% | 10.1% |
| IDFxm | FD | 4,287 | 314 | 0.932% | 8.94% |
| IDFxm | PL | 236 | 113 | 4.608% | 37.6% |
| IDFxm | HW | 77 | 10 | 2.381% | 21.4% |
| IDFxm | SE | 60 | 11 | 1.517% | 14.2% |

## Comparison with the FVS-BC base table

Selected cells, annual percent:

| BEC | Species | DBH | Stand BA | Observed | FVS-BC base | Ratio |
|---|---|---|---:|---:|---:|---:|
| IDFdk3 | FD | 10–25 | 30–40 | 0.422% | 0.443% | 0.95 |
| IDFdk3 | FD | 10–25 | 40–50 | 0.753% | 0.647% | 1.16 |
| IDFdk3 | PL | <10 | 20–30 | 4.752% | 0.563% | 8.4 |
| IDFdk3 | PL | 10–25 | 30–40 | 4.491% | 0.445% | 10.1 |
| IDFxm | FD | 10–25 | 30–40 | 0.544% | 0.443% | 1.23 |
| IDFxm | PL | 10–25 | 20–30 | 4.713% | 0.452% | 10.4 |

This is the key result:

- **Douglas-fir base mortality is close to observed at ordinary density.**
  The problem is the high-BA tail, not the whole curve.
- **Lodgepole pine base mortality is roughly an order of magnitude too low**
  in these PSP plots. A single `MORTMULT ≈ 8` is not an arbitrary calibration
  artifact; it reflects a real base-rate gap. But the ratio is not constant
  across DBH and BA, so a single multiplier is still too crude.
- **Hemlock and spruce samples are too small** for separate calibration.
  Pool or treat as weak priors.
- The FVS density modifier may not be enough on its own. `BAMAX` and
  species/size-specific mortality both matter.

## What this supports

1. Fit a tree-level survival model with:
   - species group;
   - DBH class or spline;
   - stand BA / relative density;
   - BEC;
   - site random effect;
   - interval offset.
2. Calibrate `MORTMULT` by species group and DBH class, not one global value.
3. Calibrate `BAMAX` first or jointly, because the high-BA tail is where the
   FVS base table diverges.
4. Reject a parameter set that hits a bound. The old PL `MORTMULT = 8.0` is a
   symptom, not a final answer.
5. Treat missing trees explicitly; do not count them as dead.

## Caveats

- These are BEC-level targets, not site-series targets.
- PSP plots are subjectively located and uneven-aged; FVS-BC is even-aged.
- Intervals are repeated within sites and are not independent.
- Unrecorded fire, insects, drought, and harvest can inflate mortality.
- The 24 KC plots are a small subset; the broader FAIB PSP set supplies the
  sample size.
- No FVS calibration has been performed here.

## Files

- `tree-mortality-targets-idf.csv` — 104 aggregate cells.
- `tree-mortality-overall-idf.csv` — BEC × species-group totals.
- `tree-mortality-summary.json` — counts and caveat.
