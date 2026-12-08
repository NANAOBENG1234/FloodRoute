# FloodRoute — Testing and Evaluation

**Status:** Methodology only. No domain tests, evaluation harness, experimental run or result exists; only the environment smoke test is present.  
**Last updated:** 8 December 2026  
**Related:** [Project Specification](PROJECT_SPECIFICATION.md) · [Architecture](ARCHITECTURE.md) · [Algorithms](ALGORITHMS.md) · [Data and Simulation](DATA_AND_SIMULATION.md) · [Proposal §21–§23](DCIT313_Milestone_2_Proposal.md#21-experimental-design-and-evaluation-metrics)

---

## 1. Purpose

This document defines how FloodRoute will be tested and evaluated. It separates:

- **correctness testing** — does each component do what the design says?
- **safety testing** — does the agent handle closures, conflicts and failure cases conservatively?
- **reproducibility testing** — does the same seed produce the same result?
- **comparative evaluation** — does P2 achieve a higher safe-arrival rate than B0 on a frozen test set?

No experimental result is reported here.

## 2. Test strategy

| Level | Purpose | Examples | Status |
|---|---|---|---|
| Unit | Test individual functions and invariants | Cost function, heuristic, parser, snapper, tie-breaker | Not started |
| Property-based | Test general properties on generated graphs and cases | Non-negative costs, admissibility, consistency, A* optimality | Not started |
| Integration | Test component interactions | Graph loader + router; parser + risk estimator; replanner + selector | Not started |
| End-to-end | Run a complete simulated case | Report → recommendation → confirmation → outcome → log | Not started |
| Regression | Prevent known failures from returning | Frozen scenarios with expected outcomes | Not started |
| Performance | Check the small-graph runtime budget | One case and one full test run | Not started |

A package import smoke test is part of the environment scaffold. It verifies installation only; it is not evidence that any planning component works.

## 3. Planned automated tests

The brief requires at least five automated tests. The project plans the following, adapted from [Proposal §22](DCIT313_Milestone_2_Proposal.md#22-automated-testing-strategy).

| ID | Test | Type | Acceptance | Status |
|---|---|---|---|---|
| T1 | Graph loads with the expected node and edge counts | Integration | Counts match the recorded extract statistics | Not started |
| T2 | UCS and A* return equal cost on a static graph | Property/integration | Costs equal within floating-point tolerance | Not started |
| T3 | A* expands no more nodes than UCS with an admissible heuristic | Property | A* expansions ≤ UCS expansions on the test graphs | Not started |
| T4 | A reported-closed road never appears in a P1/P2 route | Unit/integration | No route uses an edge with infinite cost | Not started |
| T5 | A case with a finite safe route does not abstain | Integration | A recommendation is produced | Not started |
| T6 | A location outside the map produces a referral | Integration | Referral with a snapping reason | Not started |
| T7 | The same seed gives identical results | Reproducibility | Truth, reports, routes and metrics match | Not started |
| T8 | Edge costs are non-negative | Property | All costs are ≥ 0 or infinity | Not started |
| T9 | The heuristic is admissible and consistent on random small graphs | Property | No overestimation; consistency inequality holds | Not started |
| T10 | Replanning is triggered only by a relevant closure | Unit | Irrelevant reports do not change the route | Not started |
| T11 | Unit selection is deterministic | Unit | Ties resolve by the documented rule | Not started |
| T12 | The JSONL decision log has the required schema | Integration | Every record has the required fields | Not started |
| T13 | Graph data pass validation checks | Integration | CRS, connectivity, duplicates and missing values are handled | Not started |
| T14 | A performance smoke test completes within the documented budget | Performance | The small graph runs within the budget | Not started |

Additional tests may be added. Removing a planned test requires a documented reason and must not weaken the leakage or safety checks.

## 4. Test fixtures

- A small hand-built graph with a known optimal path.
- A graph with a reported closure that forces a detour.
- A graph with no passable route.
- A graph with a disconnected component.
- A scenario with a conflicting report.
- A scenario with a false-positive report.
- A scenario with a delayed report.
- A scenario where the incident is outside the snap distance.

Fixtures must be readable, versioned and independent of the final test set. Using the frozen test set as a debugging fixture would undermine the evaluation.

## 5. Evaluation design

| Element | Design |
|---|---|
| Development set | 100 cases with different seeds; used for tuning `λ`, thresholds, snap distance and generator parameters |
| Test set | 200 cases: 40 incident locations × 5 flood scenarios |
| Freezing | Case IDs, seeds and parameters recorded before the final runs |
| Primary comparison | P2 against B0, paired across the same cases |
| Ablation chain | B0 → B1 → P1 → P2 |
| Sensitivity | Assumed speeds ±20%; report-noise levels; risk-weight sensitivity |
| Ground truth | Hidden from the agent; used only by the outcome simulator |

### 5.1 Incident locations

The 40 test locations should cover:

- locations near and far from responder bases;
- flood-prone and less flood-prone parts of the graph;
- locations that require a detour under at least one scenario;
- locations near the edge of the study area, without deliberately making snapping impossible.

The selection procedure must be documented before the test set is frozen. Failure cases such as unsnappable locations are reported separately and do not inflate the primary metric.

### 5.2 Freezing procedure

1. Finalise the graph, generator version and parameter values using the development set.
2. Generate the case ID list and seeds for the test set.
3. Record the case list, seeds and configuration in a versioned manifest.
4. Do not tune on the test set.
5. Run all four methods on the frozen test set.
6. If a bug requires a change, document the change, re-freeze the test set and report both runs.

## 6. Metrics

| Metric | Definition | Unit | Role | Direction |
|---|---|---|---|---|
| Safe-arrival rate | Proportion of cases where the route reaches the incident without entering a truly closed road | Proportion | Primary | Higher is better |
| Mean travel time of safe arrivals | Average travel time among safe arrivals | Minutes | Secondary | Lower is better |
| Nodes expanded | Number of graph nodes expanded by the search | Count | Secondary | Lower is better |
| Replans per trip | Number of replans triggered during a trip | Count | Secondary | Context-dependent |
| Abstention rate | Proportion of all cases in which the agent abstains | Proportion | Secondary | Context-dependent |
| Correct-abstention rate | Among cases with no passable route, the proportion in which the agent abstains | Proportion | Secondary | Higher is better |
| Runtime | Wall-clock time per case | Seconds | Secondary | Lower is better |

Safe arrival is defined by the simulator's hidden ground truth. It is a proxy for operational safety, not a guarantee. The evaluation also reports unsafe recommendations and unnecessary abstentions separately.

## 7. Statistical analysis

The analysis plan is proposed and must be fixed before the final runs.

- Report means with 95% bootstrap confidence intervals.
- Use a paired test for the primary binary outcome; McNemar's test is the proposed default.
- Use the Wilcoxon signed-rank test for continuous secondary metrics where appropriate.
- Report effect sizes (for example, risk difference and rank-biserial correlation) alongside p-values.
- Apply a Holm–Bonferroni correction to the secondary metric family.
- Use a significance level of α = 0.05.
- Report the number of cases, exclusions and missing data.

With 200 cases, small effects may not be detected. The interpretation should emphasise confidence intervals and effect sizes, not statistical significance alone.

## 8. Ablations and sensitivity

| Analysis | What changes | What it tests |
|---|---|---|
| B0 → B1 | Add the heuristic | Effect on nodes expanded and runtime at equal cost |
| B1 → P1 | Add risk-aware costs | Effect on safe arrival and travel time |
| P1 → P2 | Add replanning | Effect when closures appear after dispatch |
| Speed sensitivity | Assumed speeds ±20% | Robustness to speed assumptions |
| Report-noise sensitivity | Vary miss, delay and false-positive rates | Robustness to information quality |
| Risk-weight sensitivity | Vary `λ` | Sensitivity to risk preference |

## 9. Leakage controls

| Threat | Control | Verification |
|---|---|---|
| Ground-truth leakage | Separate agent and evaluation interfaces | Code review; test that agent input has no truth fields |
| Test-set tuning | Tune on development set only | Log tuning runs; compare manifests |
| Seed overlap | Disjoint development and test seeds | Automated set-intersection check |
| Spatial leakage | Reserve test locations; document the split | Case-list review |
| Temporal leakage | Use only reports available at decision time | Unit test with a delayed report |
| Log leakage | Separate agent and evaluation logs | Interface review |
| Metric leakage | One-way flow from outcome to log, not to agent | Architecture review |

If leakage is found: stop the affected runs, fix the interface or procedure, re-freeze the test set if necessary, re-run, and report the incident and corrected results. No result from a run with known leakage may be reported.

## 10. Test classes

| Class | Examples | Expected behaviour |
|---|---|---|
| Normal | Clear incident; passable route; no conflicting reports | Recommend a unit and route |
| Ambiguous | Noisy location; conflicting reports; stale reports | Recommend with caution or abstain and refer |
| Failure | All routes blocked; location outside the map; likely false report | Abstain and refer with a reason |

## 11. Error analysis

At Milestone 3, the team will log at least five failures and group them by cause. Proposed categories:

- data and snapping errors;
- graph or cost-model errors;
- risk-estimation errors;
- replanning errors;
- abstention-rule errors;
- implementation or reproducibility errors.

Each record includes the case ID, seed, inputs, expected behaviour, observed behaviour and root cause. The analysis informs fixes and the final report.

## 12. CI and quality gates

Planned checks on every change:

1. `uv run ruff format --check .`
2. `uv run ruff check .`
3. `uv run pytest`
4. Internal documentation link and anchor check.
5. Mermaid syntax check where tooling permits.

Coverage may be reported but no arbitrary coverage threshold is fixed in this proposal. Safety and leakage tests are mandatory regardless of coverage.

## 13. Reproducibility and run manifests

Every run must record:

- code version or commit;
- graph version and extract date;
- generator version;
- configuration values (`λ`, thresholds, speeds, snap distance);
- development or test case manifest;
- seeds;
- method identifiers (B0, B1, P1, P2);
- runtime environment and dependency lockfile version;
- start and finish timestamps.

The decision log is append-only. Aggregate results are derived from the logs, not edited by hand.

## 14. Reporting

The final report will include:

- the frozen case counts and exclusion rules;
- per-method metric summaries with confidence intervals;
- paired comparisons and effect sizes;
- ablation and sensitivity tables;
- at least five logged failures with root causes;
- explicit threats to validity;
- a statement that results describe simulated conditions only.

No result table may be populated with illustrative or invented values.

## 15. Status

| Area | Status |
|---|---|
| Test plan | Complete as a draft |
| Test fixtures | Not created |
| Automated tests | Not started; only an environment smoke test exists after setup |
| Evaluation harness | Not started |
| Development set | Not generated |
| Test set | Not generated or frozen |
| Experiments | Not run |
| Error analysis | Not started |

The methodology is ready to guide implementation. Any change to metrics, test counts or the analysis plan must be documented before the test set is frozen.
