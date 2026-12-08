# FloodRoute — Algorithms and Decision Logic

**Status:** Designed only. No search, risk, replanning or unit-selection code is implemented.  
**Last updated:** 8 December 2026  
**Related:** [Project Specification](PROJECT_SPECIFICATION.md) · [Architecture](ARCHITECTURE.md) · [Data and Simulation](DATA_AND_SIMULATION.md) · [Testing and Evaluation](TESTING_AND_EVALUATION.md) · [Proposal §13–§16](DCIT313_Milestone_2_Proposal.md#13-baseline-and-proposed-search-algorithms)

---

## 1. Method matrix

FloodRoute compares four methods. The design changes one factor at a time so that a difference can be attributed to a mechanism rather than to a bundle of changes.

| ID | Method | Risk-aware cost | Heuristic | Replanning | What it isolates | Status |
|---|---|---|---|---|---|---|
| **B0** | Uniform-cost search on distance or travel time | No | None | No | Conventional distance-only baseline | Not implemented |
| **B1** | A* on distance or travel time | No | Straight-line distance divided by maximum speed | No | Effect of the heuristic | Not implemented |
| **P1** | A* with risk-aware cost | Yes | Same admissible heuristic | No | Effect of risk-aware costs | Not implemented |
| **P2** | A* with risk-aware cost and replanning | Yes | Same admissible heuristic | Yes, on a relevant new report | Effect of replanning | Not implemented |

- **B0 → B1** isolates the heuristic.
- **B1 → P1** isolates risk-aware costs.
- **P1 → P2** isolates replanning.
- The **headline comparison** is B0 against P2 on the frozen test set.

B0 and B1 deliberately ignore closure reports. They represent a conventional shortest-path tool. P1 and P2 consume the reports available at decision time. This difference is the intervention under test, not an implementation detail.

## 2. Shared definitions

| Symbol | Meaning |
|---|---|
| `G = (V, E)` | Directed road graph with non-negative edge costs |
| `t(e)` | Travel time for edge `e`, computed from length and an assumed speed by road class |
| `r(e)` | Agent's risk estimate for edge `e`, in `[0, 1]`; a cost penalty, not a probability |
| `λ` | Risk-aversion weight, `λ ≥ 0`, tuned on the development set only |
| `c(e)` | Risk-aware edge cost |
| `h(n)` | Heuristic estimate of remaining cost from node `n` to the goal |
| `v_max` | Maximum assumed speed across all road classes |
| Safe arrival | The route reaches the incident without entering an edge that is truly closed in the simulator's hidden ground truth |

The risk-aware cost is:

```text
c(e) = t(e) × (1 + λ × r(e))
```

A road **reported closed** costs infinity. This is a conservative rule: the agent will not route through a road that has been reported closed, even if the report later proves false. The cost of that conservatism is measured through abstention, travel time and error analysis.

The heuristic is:

```text
h(n) = haversine(n, goal) / v_max
```

The full admissibility and consistency arguments are in [Proposal §14.5–§14.6](DCIT313_Milestone_2_Proposal.md#145-admissibility). In summary: every edge cost is at least its length divided by `v_max`, and risk only increases cost, so the straight-line lower bound never overestimates the true remaining cost.

## 3. B0 — Uniform-cost search

**Purpose.** Establish what a conventional distance-only tool achieves. B0 is Dijkstra's algorithm applied to a single start–goal query.

**Behaviour.**

- Frontier ordered by accumulated cost `g(n)`.
- Expands the lowest-cost node first.
- Stops when the goal is expanded.
- With non-negative costs, the first expansion of the goal is optimal.
- Does not read closure reports and does not use a heuristic.

**Deterministic tie-breaking.** Equal `g` values are resolved by a documented secondary key, such as lower travel time and then lower node identifier, so repeated runs agree.

**Pseudocode.** [Proposal §13.3](DCIT313_Milestone_2_Proposal.md#133-uniform-cost-search-b0).

**Acceptance criteria.**

- Matches a reference shortest-path implementation on hand-built fixtures.
- Returns the same optimal cost as B1 on a static graph with no closures.
- Never returns a negative-cost path.
- Returns no path when the goal is unreachable.

## 4. B1 — A* with an admissible heuristic

**Purpose.** Isolate the effect of goal-directed search without changing the cost model.

**Behaviour.**

- Frontier ordered by `f(n) = g(n) + h(n)`.
- Uses the straight-line heuristic in §2.
- Cost is travel time only; closure reports are ignored.
- With an admissible and consistent heuristic, A* is optimal on a fixed graph and does not need to reopen nodes.

**Pseudocode.** [Proposal §13.4](DCIT313_Milestone_2_Proposal.md#134-a-search-b1-p1-p2).

**Acceptance criteria.**

- Optimal route cost equals B0 on static fixtures.
- Nodes expanded do not exceed B0 on the test fixtures with the consistent heuristic.
- The heuristic never exceeds the true remaining cost on random small graphs.
- The consistency inequality holds for every edge on those graphs.

## 5. P1 — Risk-aware A*

**Purpose.** Isolate the effect of risk-aware costs, without replanning.

**Behaviour.**

- Same A* frontier and heuristic as B1.
- Edge cost is `c(e) = t(e)(1 + λ r(e))`; a reported closure costs infinity.
- The risk estimate is built only from reports available at the decision time.
- The heuristic remains admissible because `c(e) ≥ t(e) ≥ length(e)/v_max`.

**Risk estimator requirements.** The estimator must be report-based, time-aware, reliability-aware, bounded in `[0, 1]`, monotone in credible evidence and conflict-aware. A recency-weighted noisy-OR clipped to `[0, 1]` is the proposed starting point; the exact formula, decay constant and reliability mapping must be documented in the datasheet and tested.

**Acceptance criteria.**

- A reported-closed edge never appears in a recommended route.
- Increasing `λ` never reduces the penalty applied to a risky edge.
- The heuristic remains admissible and consistent on generated graphs.
- The method does not read ground truth, generator parameters or future reports.

## 6. P2 — Risk-aware A* with replanning

**Purpose.** Test whether replanning after dispatch improves safe arrival when closures appear or are reported during a trip.

**Trigger.** A new closure report that affects the current route. A report on an unrelated edge is logged but does not trigger a new search.

**Behaviour.**

1. Update the risk estimates with the new report.
2. Re-run A* from the unit's current position to the incident.
3. Compare the revised route with the current route.
4. Present a revised recommendation to the dispatcher if the route changes or no safe route remains.
5. Log the trigger, old route, new route and human decision.
6. Never switch routes silently.

**Replanning pseudocode.** [Proposal §16.2](DCIT313_Milestone_2_Proposal.md#162-replanning-algorithm).

**Acceptance criteria.**

- An irrelevant report does not change the route.
- A relevant report triggers exactly one replan for that event.
- Replanning starts from the unit's current position, not the original start.
- A replan that finds no safe route produces a referral, not a stale recommendation.
- The human confirms the revised route before a simulated alert is drafted.

D* Lite is an optional extension, not a core requirement. Full replanning is simpler to implement, easier to test and adequate for a small graph.

## 7. Unit selection

For each available unit `u`, run the selected search method to the incident node. Choose:

```text
(unit*, route*) = argmin over available units u of cost(route_u)
```

Tie-breaking is deterministic:

1. Lower total cost.
2. Lower travel time.
3. Lower unit identifier.

Only available units are considered. Units are homogeneous in the core experiment; detailed capability, fuel, crew and equipment modelling is out of scope. The dispatcher may override the recommended unit; the override and reason are logged.

**Acceptance criteria.**

- The selected unit is feasible and available.
- Ties resolve by the documented rule.
- The same inputs produce the same recommendation.
- An override is recorded and does not silently alter the agent's rationale.

## 8. Abstention and referral

The agent abstains and refers when:

1. No finite-cost route exists from any available unit.
2. The best route cost exceeds the configured threshold.
3. The incident location cannot be snapped within the configured distance.
4. Available reports conflict irreconcilably.

An abstention is a structured output, not an empty result. It contains the reason, the evidence considered, the best available information and a recommended human action. A simulated alert is never drafted from an abstention.

**Metrics.** Abstention rate is the proportion of all cases in which the agent declines to recommend. Correct-abstention rate is the proportion of cases with no passable route in which the agent abstains. Both are reported; maximising abstention is not a goal.

**Acceptance criteria.**

- Each condition produces a distinct, documented reason.
- A case with a finite safe route does not abstain because of a missing optional field.
- An unsnappable location is referred, not snapped to an arbitrary distant node.
- Unnecessary abstentions are counted in the evaluation.

## 9. Comparison and ablations

| Comparison | What changes | What it tests | Role |
|---|---|---|---|
| B0 vs B1 | Add heuristic | Nodes expanded and runtime at equal cost | Secondary hypothesis (a) |
| B1 vs P1 | Add risk-aware cost | Safe arrival and travel time under risk | Ablation |
| P1 vs P2 | Add replanning | Safe arrival when closures appear after dispatch | Secondary hypothesis (b) |
| B0 vs P2 | Full method vs baseline | Primary hypothesis H1 | Headline |

Secondary hypotheses, reproduced from the brief:

> **a.** An admissible heuristic reduces nodes expanded without changing route cost on a fixed graph.

> **b.** Replanning raises safe arrivals most when closures appear after dispatch.

## 10. Parameter tuning and sensitivity

- `λ` is tuned on the development set only.
- The abstention threshold and snap distance are tuned on the development set only.
- Assumed speeds are varied by ±20% in a sensitivity analysis.
- Report-noise levels are varied in a sensitivity analysis.
- The test set is frozen before the final runs.
- Tuning runs are logged and kept separate from test runs.

No parameter value is fixed in this document. Values must be recorded in the datasheet before the test set is frozen. The test set must never be used to choose a parameter.

## 11. Complexity and determinism

For a graph with `V` nodes and `E` edges, UCS and A* are `O((V + E) log V)` with a binary heap in the worst case. The study area is deliberately small, so running a search from each available unit is feasible. The evaluation records nodes expanded and runtime rather than assuming efficiency.

Determinism requirements:

- A seeded random number generator for scenarios and report noise.
- A deterministic priority queue with a documented tie-breaker.
- Stable ordering of units and candidate routes.
- Versioned graph, configuration and generator.
- The same seed must reproduce the same truth, reports, routes and metrics.

## 12. Open implementation questions

| Question | Current position | Resolution owner |
|---|---|---|
| Exact risk aggregation formula | Recency-weighted noisy-OR proposed; not fixed | Agent and System Lead |
| Treatment of reopening reports | Time decay proposed; explicit reopening evidence undecided | Agent and System Lead |
| Report reliability mapping | Not fixed | Agent and System Lead |
| Risk weight `λ` | Tune on development set | Agent and System Lead |
| Abstention threshold and snap distance | Tune on development set | Agent and System Lead |
| Travel speeds by road class | Assumption to be documented | Data and Evaluation Lead |
| Whether B0/B1 use travel time or raw length | Travel time preferred for comparability | Agent and System Lead |
| D* Lite extension | Optional; only after P2 works | Agent and System Lead |

## 13. Status

| Algorithm | Design | Implementation | Tests |
|---|---|---|---|
| B0 UCS | Complete | Not started | Not started |
| B1 A* | Complete | Not started | Not started |
| P1 risk-aware A* | Complete | Not started | Not started |
| P2 replanning | Complete | Not started | Not started |
| Unit selection | Complete | Not started | Not started |
| Abstention | Complete | Not started | Not started |

The design is complete enough to begin implementation. Any change to the cost model, heuristic or abstention conditions must update this document and the [Project Specification](PROJECT_SPECIFICATION.md).
