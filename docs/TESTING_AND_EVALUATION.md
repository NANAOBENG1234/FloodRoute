# FloodRoute — Testing and Evaluation Notes

**Status:** automated test suite implemented and passing on the synthetic
fixtures. Evaluation harness implemented. **No final experimental results exist
yet:** the final 200-case frozen test set requires the real OpenStreetMap
extract, frozen study area and development-set tuning, which are outstanding.

## 1. Running the tests

Requirements: Python >= 3.11 (developed with Python 3.13), standard library for
runtime, `pytest` for tests. No network access is used by the test suite.

```powershell
python -m pip install pytest
python -m pytest -q
```

`pyproject.toml` sets `pythonpath = ["src"]`, so tests run from a source
checkout without installing the package. All tests use local synthetic
fixtures or small hand-built graphs.

The suite currently contains **210 test functions** across nine files:

| Test file | Focus |
|---|---|
| `tests/test_graph_and_search.py` | Graph loading/validation, T1–T4, T8–T9, T13 |
| `tests/test_risk_and_reports.py` | Strict report parsing, filtering, recency/reliability, stale/future, conflict, reopening, noisy-OR, canonical segment IDs |
| `tests/test_agent_and_units.py` | Unit ranking/tie-break/availability, T5–T6, referrals, cost threshold, override |
| `tests/test_replanning.py` | Agent-level relevance rules and engine-level P2 replanning, limits, conflict, human rejection, observation timing |
| `tests/test_human_and_engine.py` | Simulated dispatcher validation, alert gate ordering, rejection/override, baseline invariance to reports |
| `tests/test_generator_and_simulator.py` | Determinism (T7), generator invariants and separation, S1–S5, truth-based outcome checks |
| `tests/test_decision_log_and_leakage.py` | T12 schema/append-only/forbidden keys, agent-input whitelist, leakage invariance |
| `tests/test_cases_stats_evaluation.py` | Manifest validation/builders/frozen shape, statistical helpers, metrics and paired comparisons |
| `tests/test_demo_and_cli.py` | Traced normal/replan/ambiguous/failure/blocked demos, CLI paths and errors, T14 performance/determinism |

Tests must not be reported as final experimental evidence. In particular,
expected route lengths, costs and outcomes on the synthetic fixture say nothing
about Accra.

## 2. Required automated tests T1–T14

Mapping to Milestone 2 proposal §22.2:

| ID | Requirement | Implemented coverage (representative test names) | Status |
|---|---|---|---|
| T1 | Graph loads with expected node/edge counts | `test_t1_fixture_graph_loads_with_expected_counts` (30 nodes / 98 directed edges / 49 segments on the synthetic fixture only), `test_fixture_files_are_labelled_synthetic` | Passing on synthetic fixture; real OSM counts outstanding |
| T2 | UCS and A* return equal cost on a static graph | `test_t2_ucs_and_astar_equal_cost_on_fixture`, `test_t2_t3_random_graphs_ucs_equals_astar_and_astar_expands_no_more` | Passing |
| T3 | A* expands no more nodes than UCS with an admissible heuristic | `test_t2_t3_random_graphs_ucs_equals_astar_and_astar_expands_no_more` | Passing |
| T4 | A closed road never appears in a route | `test_t4_reported_closed_edge_is_infinite_cost_and_excluded`, `test_t4_no_risk_route_when_all_routes_closed`, `test_closed_report_blocks_both_directions_including_reversed_report` | Passing |
| T5 | A finite safe route yields a recommendation (proposal wording also references no-passable-route abstention) | `test_t5_finite_safe_route_recommends_risk_aware_detour`, `test_t5_baselines_do_not_read_closure_reports`, `test_no_finite_route_produces_no_route_referral`, `test_b1_with_no_physical_path_produces_no_route` | Passing |
| T6 | Location outside the map produces referral | `test_t6_location_outside_map_produces_snap_referral`, demo failure test | Passing |
| T7 | Same seed gives identical results | `test_t7_same_seed_gives_identical_scenario`, `test_t7_same_seed_gives_identical_trip_and_outcome`, `test_evaluate_manifest_is_deterministic_in_metrics` | Passing |
| T8 | Edge costs are non-negative | `test_t8_edge_costs_non_negative_or_infinity` | Passing |
| T9 | Heuristic is admissible and consistent on random small graphs | `test_t9_heuristic_admissible_and_consistent_random_graphs`, `test_t9_heuristic_consistent_with_random_risk_aware_costs` | Passing |
| T10 | Replanning is triggered only by a relevant closure | 27 tests in `test_replanning.py`, including off-route, already-traversed, future, stale, reopening-only, stale-conflict, reversed IDs, limit, no-route, threshold, conflict, human rejection and P1/B0/B1 no-replan cases | Passing |
| T11 | Unit selection is deterministic | `test_t11_unit_ranking_tie_breaks_by_cost_then_time_then_unit_id`, `test_t11_select_unit_is_deterministic_and_ignores_unavailable` | Passing |
| T12 | JSONL decision log has the required schema | `test_t12_built_record_matches_schema`, abstention/rejected shapes, append-only roundtrip, invalid/malformed records, forbidden keys, no truth tokens | Passing |
| T13 | Graph data pass validation checks | `test_t13_*` (minimal valid graph, CRS, duplicates/self-loops, lengths/classes, missing fields/endpoints, disconnected-component pruning) | Passing on synthetic graphs; real extract validation outstanding |
| T14 | Performance smoke test completes within a documented budget | `test_t14_fixture_smoke_performance_budget_and_determinism`: 11 fixture cases × 4 methods plus bootstrap must complete in **< 15 s** on the test machine, and a repeated run must match on all algorithmic fields | Passing (see note below) |

Additional tests beyond T1–T14 cover the visible human gate, generator
invariants and report/truth separation, leakage boundaries and the CLI.

**T14 note:** the budget applies to the small synthetic fixture. It does not
predict runtime on the real Accra OSM graph, which has not been acquired. The
performance smoke does not assert wall-clock runtime equality between runs,
because runtime is inherently noisy; all deterministic metrics and outcomes
must match.

### 2.1 Test classes (normal / ambiguous / failure)

- **Normal:** clear-route demo (`normal`), finite-route tests, generator S1/S2
  cases.
- **Ambiguous:** conflicting reports demo (`ambiguous`) and conflict/reopening
  tests; S5 conflict generation tests; report-noise tests.
- **Failure:** off-map snapping demo (`failure`), blocked-route demo (`blocked`),
  no-available-unit, no-route, cost-threshold, replan-limit, malformed distress
  and rejected/override tests.

## 3. Evaluation harness

Code: `src/floodroute/evaluation.py`, `src/floodroute/stats.py`,
`src/floodroute/cases.py`.

### 3.1 Design

- Each case scenario is generated once from its manifest seed. Every method
  (`B0`, `B1`, `P1`, `P2`) runs on the same generated scenario, graph, units,
  incident and dispatch time.
- The scripted `ConfirmingDispatcher` confirms recommendations in evaluation
  runs. It is explicitly a simulated dispatcher, not a real dispatch officer.
- The test set is paired across methods: comparisons require identical case IDs.
- The planned final matrices are **200 test cases** (40 incident locations × 5
  profiles) and **100 development cases** with disjoint seeds. Builders and
  shape checks exist; the actual real-data manifests are **not yet built**.

### 3.2 Metrics

| Metric | Definition in code | Role |
|---|---|---|
| Safe-arrival rate | Fraction of all runs with outcome `arrived_safe`. An abstention, rejection, unsafe arrival or incomplete trip counts as not safe-arrived. | Primary |
| Mean travel time of safe arrivals (minutes) | Mean `travel_time_s / 60` over `arrived_safe` runs only. | Secondary |
| Nodes expanded | Mean `trip.nodes_expanded_total`; includes searches from every available unit and replan searches. Unavailable units are not searched. | Secondary |
| Replans per trip | Mean `trip.replan_count` over all runs. | Secondary |
| Abstention rate | Fraction of runs where `trip.abstained` is true (initial or mid-trip). Human rejection is tracked separately and is not counted as abstention. | Secondary |
| Correct-abstention rate | Among runs where `has_passable_route_at_dispatch` is false, fraction where the agent abstained. `has_passable_route_at_dispatch` is truth-derived and is computed only on the evaluation side. | Secondary |
| Runtime | Wall-clock seconds per run (mean over runs). | Secondary |

Additional reported fields include unsafe arrivals, initial vs mid-trip
abstentions, human rejections, unnecessary abstention rate among cases with a
passable route at dispatch, and 95% bootstrap confidence intervals for the mean
metrics (fixed bootstrap seed `20260101`, default 2000 resamples).

Caveat: `has_passable_route_at_dispatch` checks truth closures at the dispatch
time. A mid-trip no-route abstention caused by later closures is not counted as
a correct abstention under this definition, and mid-trip closures are evaluated
separately via the outcome simulator.

### 3.3 Statistical analysis

`evaluate_manifest` reports these paired comparisons when both methods are
present: `B0_vs_B1` (heuristic), `B1_vs_P1` (risk-aware cost),
`P1_vs_P2` (replanning) and `B0_vs_P2` (headline).

- **Primary binary outcome (safe arrival):** risk difference `B - A` with a
  paired bootstrap 95% confidence interval and exact McNemar test on discordant
  pairs. Effect size reported as the risk difference; discordant counts `b`
  (A-only safe) and `c` (B-only safe) are included.
- **Continuous secondary metrics** (nodes expanded, runtime, replans per trip,
  paired travel time): paired mean difference with bootstrap 95% CI, two-sided
  Wilcoxon signed-rank test, rank-biserial effect size.
- **Family-wise correction:** Holm–Bonferroni across the four secondary metric
  p-values within each comparison. `alpha = 0.05` is recorded in the output.
- **Paired travel-time comparison caveat:** the current comparison includes only
  cases where both methods produced a travel time (safe arrivals for both), so
  it is a complete-pair subset, not all cases. This must be stated in the final
  report.
- Bootstrap resampling is deterministic for a fixed seed. Runtimes differ
  naturally between runs; do not compare runtime across separately timed
  experiments.

### 3.4 Manifest and frozen-set checks

- `load_manifest` validates required fields, unknown fields, duplicate case IDs,
  coordinates, valid split/class/severity/profile names, and rejects seed
  overlap between splits.
- `build_manifest` builds deterministic location × profile cases from explicit
  seed ranges, keeping dev and test seeds disjoint by construction.
- `check_frozen_test_set` checks `frozen is true`, exactly 200 test cases,
  40 distinct locations, one case per required profile per location, and no
  non-test cases in the frozen test manifest.
- The current fixture manifest is `frozen: false`, has 11 smoke cases and is
  labelled `fixture_smoke`.

### 3.5 Current fixture smoke output (not findings)

`results/fixture_smoke/` contains a sample run from `scripts/run_fixture_smoke.py`
on the 11-case synthetic fixture with the four methods. It is a pipeline smoke
test. On that small fixture the aggregate safe-arrival rates are identical
(0.636 for all four methods), there are zero no-passable-route cases, and the
manifest contains an unsnappable failure case that is not representative of the
final test set. **These numbers must never be presented as experimental
results, evidence for or against H1, or as Accra findings.**

Regenerate with:

```powershell
python scripts/run_fixture_smoke.py
```

Outputs: `results/fixture_smoke/{report.txt,evaluation.json,decision_log.jsonl,graph_validation.json}`
and `results/demo/{traces.txt,decision_log.jsonl}`. The decision logs include
reproducibility metadata and simulated/non-authoritative labels; evaluation-only
truth fields (`has_passable_route_at_dispatch`, true closure segments) are kept
in `evaluation.json`, not in the decision log.

## 4. Traced cases

`results/demo/traces.txt` contains five traced synthetic demos, each showing the
six agent-loop stages, the human decision, the post-confirmation simulated alert
and the evaluation-side outcome check:

| Demo | Scenario | Expected visible behaviour |
|---|---|---|
| `normal` | S1, seed 2000, L1 → E4 | U2 recommended from E5, confirmed, alert drafted after confirmation, arrives safe |
| `replan` | S4, seed 3059, L3 → A5 | Initial route confirmed; new closure report observed at A3; P2 replans from A3; revised route confirmed; simulated replan alert drafted; arrives safe |
| `ambiguous` | S5, seed 4002, L1 → E4 | Active conflict on E1–E2; abstains with `conflicting_reports`; no human confirmation and no alert |
| `failure` | S2, seed 1099, off-map location | Snapping distance exceeds threshold; abstains with `snap_distance_exceeded`; no alert |
| `blocked` | hand-built 3-node line graph, `X1--X2` closed | No finite-cost route; abstains with `no_route`; no alert |

The normal, ambiguous and failure demos cover the three handbook-required trace
classes; the replan and blocked demos additionally demonstrate replanning and
no-route/unpassable handling. All are synthetic fixture demonstrations, not
final evidence.

## 5. Still required before final evaluation claims

1. Real OSM extract and frozen Accra study area with data-access evidence and
   real graph validation/counts.
2. Development set (100 cases) and tuning of `lambda`, thresholds and report
   handling on dev only; freeze selected configs.
3. Frozen test manifest (40 locations × 5 scenarios = 200 cases) with disjoint
   seeds and a recorded hash/commit; verify no tuning touched it.
4. Full final runs (all four methods, bootstrap 2000), speed ±20% sensitivity
   and any risk-weight sensitivity, error analysis, and figures/tables generated
   by scripts from those outputs.
5. Manual acceptance/demo recording, final report/datasheet/system card/AI-use
   log updates and team sign-off.
