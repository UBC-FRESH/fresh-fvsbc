# FVS-BC long-run structural limit for KC

Date: 2026-11-02
Status: decision note
Related: `fvs-calibration-candidate.md`, `fvsbc-bec-capacity-audit.md`

## Decision

Do **not** use the provisional FVS-BC candidate, or the uncalibrated FVS-BC
curves, as a long-run AAC basis for Knife Creek.

Use FVS-BC only for the short-term growth window where it was tested
(10–30 years). Use a state-transition/recruitment model for the long-run
selection system, with FVS curves as the growth edges.

## Evidence

Short-term, 92 independent FAIB sites:

- uncalibrated: BA +1.12, TPH +280
- provisional candidate: BA −0.79, TPH +37
- old v2c with corrected BEC: BA −8.47, TPH −310

Short-term is useful. The candidate is a real improvement.

Long-term, 200-year no-cut:

| BEC | PSP QMD p99 | PSP QMD max | Candidate QMD |
|---|---:|---:|---:|
| IDFdk3 | 27.2 cm | 45.8 cm | 45–58 cm |
| IDFxm | 26.7 cm | 26.8 cm | 45–58 cm |

The candidate also has 200-year TPH of 180–291. The base corrected-BEC curves
have the same problem in milder form.

Envelope flags:

- no-cut: 83/126 rows flagged, all QMD; 57 above observed max
- managed: 93/108 rows flagged, all QMD; 70 above observed max
- candidate GWM_LOW state graph: 37/53 residual states flagged, mostly QMD and
  low TPH; some post-cut states have BA 4–16 m²/ha with QMD 35–50 cm and
  TPH 30–200

A parallel 200-year run of the empirical PSP tree model (growth, survival,
ingrowth) does not rescue the no-cut case. It gives mean BA 16.3 m²/ha, TPH
687, QMD 25.9, but the range is 0.1–42.9 m²/ha and many plots collapse toward
a few trees. The empirical model also needs explicit treatment/recruitment
entries to hold a selection structure.

## Recruitment prototype

A first recruitment prototype is implemented in the multi-entry runbook:
`--recruitment-tpa` plants an FD cohort at every entry using `ESTAB`/`PLANT`.
FVS-BC reads the cohort as trees per hectare.

One AU (`KC_IDFdk3_FDI_H`), GWM_LOW, candidate calibration, 200 TPH per entry:

| Stage | BA | TPH | QMD |
|---|---:|---:|---:|
| 4, year 30 | 19 | 543 | 21.7 |
| 5, year 0 | 9 | 497 | 15.3 |
| 5, year 30 | 19 | 610 | 20.2 |
| 6, year 20 | 23 | 701 | 20.7 |

Recruitment restores the QMD/TPH envelope: TPH 497–746, QMD 15–21. BA is low
(9–23 m²/ha) because the current cut target/calibration removes too much. The
next step is to tune the BA target and mortality jointly, now that the
structural drift is controlled.

This is a prototype, not a calibrated recruitment model. The 200 TPH/entry
rate is a trial value, not yet fitted to PSP ingrowth.

## Rejected: toy even-flow LP

> **Rejected diagnostic (2026-11-02).** This was not a forest-estate model. It
> was a toy linear flow over averaged state transitions with fixed majority
> edges and no roads, operability, mills, legal structure, adjacency, or real
> treatment choices. Its 50,100 m³/decade result must not be used for AAC or
> any decision. It is retained only to record why that shortcut was rejected.

## Toy even-flow LP prototype

A time-expanded LP was built over the combined recruitment graph:

- 271 nodes (AU × stage × BA/QMD state)
- 473 transition edges
- initial area assigned by AU
- max-min harvest over entries 2–6
- initial entry excluded from the even-flow constraint

Result:

| Item | Value |
|---|---:|
| Minimum harvest per 30-year entry | **150,279 m³** |
| Decadal equivalent | **50,093 m³/decade** |
| Stage 2 | 198,306 |
| Stage 3 | 206,707 |
| Stage 4 | 168,700 |
| Stage 5 | 150,279 |
| Stage 6 | 150,279 |

The LP chooses to defer the initial entry (stage-1 harvest 0) to improve the
even-flow. This is a diagnostic of the graph, not a real estate schedule: it
has no road, operability, mill, legal, or spatial constraints.

The unoptimized arithmetic was about 55,500 m³/decade; the max-min LP is about
**50,100 m³/decade**. Both are far below the old 185k liquidation figure.

## Mortality scenarios

Because mortality is temporally nonstationary, the combined prototype was run
under three scenarios at B=28/q=1.3 and mixed 400 TPH/entry recruitment:

| Scenario | Mean BA | Mean TPH | Mean QMD | Mean volume | Decadal m³ |
|---|---:|---:|---:|---:|---:|
| Historical | 31.8 | 965 | 20.6 | 344 | 55,472 |
| Elevated (1.25×) | 28.9 | 864 | 20.8 | 317 | 42,031 |
| High (1.5×) | 26.6 | 776 | 21.0 | 294 | 29,077 |

All three final states stay inside the BA/QMD/TPH envelope. The scenario range
is **29,100–55,500 m³/decade**, not an AAC. The high case is a stress test, not
a forecast. `kc-mortality-scenarios.csv`.

This is the defensible planning range until a formal ws4 optimization is run.

Files: `kc-evenflow-lp-prototype.json`, `kc-evenflow-lp-stages.csv`.

Observed PSP ingrowth over 30 years is 0–690 TPH depending on block and
treatment; the pooled average is about 204 TPH/30 years. The C-block clearcut
plots are 645–690 TPH/30 years; the D-block plots are 15–225. A 200–400
TPH/entry prototype is therefore inside the observed range, not an arbitrary
number.

A full six-AU GWM_LOW run at 400 TPH/entry gives:

| AU | Final BA | Final TPH | Final QMD | Final volume |
|---|---:|---:|---:|---:|
| IDFdk3 H | 28.2 | 1,150 | 17.8 | 233 |
| IDFdk3 L | 28.2 | 1,105 | 18.2 | 238 |
| IDFdk3 M | 27.2 | 1,096 | 18.0 | 228 |
| IDFxm H | 20.4 | 1,467 | 13.5 | 178 |
| IDFxm L | 21.2 | 1,468 | 13.7 | 180 |
| IDFxm M | 20.3 | 1,448 | 13.5 | 184 |

At 400 TPH/entry, the selection states stay inside the BA/QMD/TPH envelope:
BA 20–28 m²/ha, QMD 13–18 cm, TPH 1,096–1,468. The cost is low volume
(178–238 m³/ha) and low BA relative to the GWM_LOW target. Recruitment and
BA/q target need joint fitting; the prototype proves the structural mechanism.

### Mixed-species recruitment

The 2024 KC remeasurement has 249 ingrowth trees:

| Species | Share |
|---|---:|
| FD | 64% |
| EP | 18% |
| SE | 7% |
| PL | 6% |
| AT | 5% |

A six-AU GWM_LOW run at 400 TPH/entry with this mix gives:

| AU | BA | TPH | QMD | Volume |
|---|---:|---:|---:|---:|
| IDFdk3 H | 25.0 | 892 | 19.1 | 216 |
| IDFdk3 L | 25.8 | 865 | 19.7 | 227 |
| IDFdk3 M | 25.0 | 883 | 19.1 | 212 |
| IDFxm H | 19.2 | 1,044 | 15.5 | 174 |
| IDFxm L | 19.2 | 1,044 | 15.5 | 170 |
| IDFxm M | 19.7 | 1,030 | 15.8 | 185 |

Only **7 of 138** rows are flagged, and all are early pre-entry states. The
final states are inside the envelope: BA 19–26 m²/ha, QMD 15–20 cm,
TPH 865–1,044. The mixed cohort is structurally credible, though BA/volume
remain below the GWM_LOW target.

### Raising the residual BA target

A one-AU grid showed that raising the residual BA target from 16 to 28 m²/ha
fixes the low-BA problem:

| B target | Final BA | TPH | QMD | Volume |
|---:|---:|---:|---:|---:|
| 20 | 25.0 | 916 | 18.9 | 260 |
| 24 | 28.0 | 931 | 19.9 | 308 |
| **28** | **33.0** | **946** | **21.1** | **356** |

Full six-AU GWM_LOW at B=28, q=1.3, mixed 400 TPH/entry:

| AU | BA | TPH | QMD | Volume |
|---|---:|---:|---:|---:|
| IDFdk3 H | 29.6 | 928 | 20.3 | 311 |
| IDFdk3 L | 32.6 | 938 | 21.1 | 324 |
| IDFdk3 M | 33.0 | 948 | 21.2 | 319 |
| IDFxm H | 31.2 | 983 | 20.1 | 358 |
| IDFxm L | 31.0 | 994 | 20.1 | 357 |
| IDFxm M | 33.3 | 1,000 | 20.7 | 394 |

Only **14 of 138** rows are flagged, all in the early stages. Final states are
inside the envelope: BA 29.6–33.3 m²/ha, QMD 20.1–21.2 cm, TPH 928–1,000.
Volume is 311–394 m³/ha. This is the first combined recruitment/target
prototype that is structurally plausible for the full horizon.

At the same B=28/q=1.3 target, raising recruitment from 400 to 600 TPH/entry
keeps final BA at 33 and volume at 356 but raises TPH from ~946 to ~1,344 and
lowers QMD from ~21 to ~18 on the test AU. Both are inside the envelope; the
recruitment rate mainly trades TPH against QMD, while the BA target controls
BA/volume.

A full six-AU run at **690 TPH/entry** (the top of the observed C-block range)
gives:

| AU | BA | TPH | QMD | Volume |
|---|---:|---:|---:|---:|
| IDFdk3 H | 30.6 | 1,500 | 16.2 | 311 |
| IDFdk3 L | 33.4 | 1,499 | 16.9 | 324 |
| IDFdk3 M | 33.6 | 1,467 | 17.2 | 315 |
| IDFxm H | 31.6 | 1,570 | 16.1 | 358 |
| IDFxm L | 31.4 | 1,597 | 16.0 | 354 |
| IDFxm M | 33.3 | 1,573 | 16.6 | 389 |

The 690 TPH/entry run gives essentially the same BA/volume and decadal cut as
400 (55,299 vs 55,472 m³/decade), but doubles TPH and lowers QMD. The observed
C-block recruitment range is 645–690 TPH/30 years; 690 is the high-end match,
400 is the conservative end.

When the same run is collapsed into a BA/QMD state graph, **15 of 58 residual
states** are still flagged. These are mostly early-stage or outlier post-cut
states with high QMD or low TPH; the final six-AU states are inside.

Pruning the 15 flagged states leaves **43 valid nodes and 41 valid edges**.
The two valid dead-ends are stage-6 terminal states.

A formal graph validator (`scripts/state_graph.py`) now checks unique keys,
edge endpoints, non-terminal dead ends, terminal states, and envelope
compliance. Terminal states are any node observed at stage 6; self-edges are
allowed because a BA/QMD bin can repeat across an entry.

With those semantics, the pruned graph **passes** structural validation:
**43 nodes, 41 edges, 0 problems**.

This means the graph is structurally compilable. It does not mean the growth,
recruitment, or AAC result is validated.

Files:
`kc-state-graph-mix400-b28-flags.csv`,
`kc-state-graph-mix400-b28-valid-nodes.csv`,
`kc-state-graph-mix400-b28-valid-edges.csv`,
`kc-state-graph-mix400-b28-validation.json`.

## Why

FVS-BC is an individual-tree, distance-independent model with no natural
regeneration in these runs. Under repeated selection:

1. small trees are removed or die;
2. the survivors grow into very large trees;
3. BA stays plausible because `BAMAX` constrains it;
4. QMD rises and TPH falls outside the local PSP envelope.

This is not fixed by another `MORTMULT` value. More mortality makes the
large-tree drift worse. Less mortality keeps TPH but raises BA and volume.
The model lacks the recruitment/ingrowth process that maintains a selection
structure.

## Options considered

### A. Add planting/ingrowth to FVS

Add a fixed recruitment cohort at each entry with species, TPH, and size.
This is possible, but the recruitment rate and size distribution would be
assumptions unless fitted to PSP ingrowth. It also mixes a process model with
a calibrated empirical recruitment rule.

Status: possible later; not the first choice.

### B. FVS short-term + empirical state transitions

Use FVS for 10–30 year growth, then chain observed PSP state transitions or a
fitted transition matrix for the long-run selection cycle.

This uses the best part of FVS (short-term tree growth/survival) and avoids its
weak part (no recruitment). The KC repository already has observed PSP
transitions and state-support work.

Status: **preferred for KC**.

### C. State-transition model with fitted recruitment

Fit growth, survival, and ingrowth from PSP, then build a matrix/state model.
Use FVS only as a comparison.

This is the most defensible long-run model, but it needs the ingrowth model to
transfer across blocks. Existing KC work found that growth/survival transfer
reasonably; empirical ingrowth did not transfer consistently.

Status: preferred long-run direction, but more work.

### D. Hard QMD/TPH cap

Reject candidate states outside the envelope. This is a valid **screening**
rule, but it does not create a plausible trajectory. It only stops the model
from reporting one.

Status: required regardless; not sufficient.

## What to do next

1. Keep the candidate as a **short-term** survival calibration.
2. Add a 10-year FVS edge to the existing KC state-transition graph.
3. Use observed/fitted recruitment for the long-run state model.
4. Apply BA, QMD, and TPH envelope flags to every edge and state.
5. Recompute AAC only from the state-transition model, not from 200-year FVS.
6. Do not claim a calibrated long-run FVS model.

## Acceptance criteria for the long-run model

- BA, QMD, and TPH remain inside the local PSP envelope at every reported
  state.
- Growth and survival transfer by site/TSA.
- Recruitment is explicit and sourced.
- The state graph closes; no state is reachable only through an invalid edge.
- The AAC result is reproducible from the compiled dataset and schedule.

## Claim boundary

The FVS-BC candidate is a short-term survival calibration. It is not a
long-run KC growth model, not an AAC basis, and not a legal-compliance result.
