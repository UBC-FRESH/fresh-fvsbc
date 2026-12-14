# KC selection prototype yield, not an AAC

Date: 2026-11-02
Status: diagnostic arithmetic from the combined recruitment prototype
Input: `kc-recruitment-mix400-b28-200y.csv`

## Calculation

For each AU, sum the cut volume per entry (`cut_m3_ha` at the start of each
stage), multiply by AU area, and divide by 18 decades (180 years, six 30-year
entries).

This is not an optimized even-flow schedule and not a sustained AAC. It is the
average cut implied by the prototype trajectories.

| AU | Area ha | Cut m³/ha over 180y | Decadal m³ |
|---|---:|---:|---:|
| IDFdk3 H | 1,288 | 327 | 23,405 |
| IDFdk3 L | 783 | 276 | 11,992 |
| IDFdk3 M | 834 | 198 | 9,176 |
| IDFxm H | 264 | 325 | 4,775 |
| IDFxm L | 78 | 220 | 950 |
| IDFxm M | 235 | 396 | 5,173 |
| **Total** | **3,482** | | **55,472** |

## Interpretation

The combined prototype was run under three mortality scenarios at the same
B=28/q=1.3 target and mixed 400 TPH/entry recruitment:

| Scenario | Mean BA | Mean TPH | Mean QMD | Mean volume | Decadal m³ |
|---|---:|---:|---:|---:|---:|
| Historical | 31.8 | 965 | 20.6 | 344 | **55,472** |
| Elevated (1.25× MORTMULT) | 28.9 | 864 | 20.8 | 317 | **42,031** |
| High (1.5× MORTMULT) | 26.6 | 776 | 21.0 | 294 | **29,077** |

All three final states stay inside the BA/QMD/TPH envelope. The mortality
scenario therefore moves the decadal cut from about **55,500 to 29,100 m³**,
which is the range that matters for planning.

- The **historical** scenario is the candidate calibration.
- The **elevated** scenario represents the observed later-period mortality.
- The **high** scenario is a stress case, not a forecast.
- None is an AAC. The range is a scenario envelope, not an optimized even flow.

A max-min even-flow LP over the combined graph was **rejected** as a
non-decision-grade toy: it used fixed averaged transitions and ignored roads,
operability, mills, legal structure, adjacency, and real treatment choices.
Do not use its 50,100 m³/decade result for AAC.

None of these numbers is comparable to the old **185,000 m³/decade**
liquidation figure or the old **172,000 m³/decade** 200-year FVS figure.
- It is also not a final AAC. The prototype uses:
  - a trial 400 TPH/entry recruitment;
  - a fixed species/size mix;
  - a B=28/q=1.3 target;
  - the provisional mortality calibration;
  - a site-series default of `01`.
- The cut includes the initial entry, so the first decade is not a steady-state
  decade.

## What this is useful for

It establishes the order of magnitude of a selection-based estate, and it shows
that the old liquidation numbers are not a sustained AAC. The next step is a
formal even-flow optimization on the pruned state graph, not more arithmetic.

## Claim boundary

Do not publish this as an AAC, a legal result, or a calibrated long-run model.
It is a diagnostic from a prototype.
