# FloodRoute — Implementation Status

**Last updated:** 23 December 2026 (working tree date)
**Branch:** `feat/agent-core` (local; created from `docs/milestone-2` at `21649d1`)
**Scope of this status:** what the repository now contains and what is still
outstanding. This file does not claim final results, OSM data access, ethics
approval or team sign-off.

## 1. Summary

The software core of FloodRoute has been implemented on the **synthetic fixture**
and is covered by an automated test suite. It includes a visible human-in-the-loop
agent loop, the four compared methods (B0, B1, P1, P2), a seeded synthetic flood
generator with hidden ground truth, an outcome simulator, abstention/referral,
P2 replanning, an append-only JSONL decision log, statistics and a paired
evaluation harness, traced demos and a CLI.

The **final experiment has not been run** because the real Accra OSM extract,
study area, data-access evidence, real/final unit data, development-set tuning
and frozen 200-case test set are outstanding. Fixture outputs are smoke tests
only.

## 2. Implemented components

| Area | Status | Code / files |
|---|---|---|
| Local graph model, loader, validation, CRS/class/length checks, optional pruning | Implemented | `src/floodroute/graph/` |
| Strict report parsing and temporal filtering | Implemented | `src/floodroute/reports.py` |
| Report-based risk estimator (recency/reliability/conflict/stale/reopen/impassable) | Implemented | `src/floodroute/risk.py` |
| B0 uniform-cost, B1 A*, P1 risk-aware A*, P2 risk-aware A* + replanning | Implemented | `src/floodroute/search.py`, `agent.py` |
| Unit validation and deterministic ranking (cost, time, unit ID) | Implemented | `src/floodroute/units.py` |
| Abstention/referral conditions and structured referral objects | Implemented | `src/floodroute/agent.py` |
| Simulated dispatcher decisions and alert gate (no alert before confirmation) | Implemented | `src/floodroute/human.py`, `engine.py` |
| Mid-trip P2 replanning with relevance filtering, limits and confirmation | Implemented | `src/floodroute/agent.py`, `engine.py` |
| Seeded synthetic flood generator (S1–S5) with report/truth separation | Implemented | `src/floodroute/generator.py` |
| Outcome simulator and evaluation-side passable-route truth check | Implemented | `src/floodroute/simulator.py` |
| Case manifest schema, seed-split checks, frozen 200-case shape checker/builders | Implemented (no real-data manifest yet) | `src/floodroute/cases.py` |
| Metrics, bootstrap CIs, McNemar, Wilcoxon, Holm–Bonferroni, paired comparisons | Implemented | `src/floodroute/evaluation.py`, `stats.py` |
| Append-only versioned JSONL decision log with forbidden-key guard | Implemented | `src/floodroute/decision_log.py` |
| Traced demos (normal, replan, ambiguous, failure, blocked) and CLI | Implemented | `src/floodroute/demo.py`, `cli.py` |
| Synthetic fixture generator script and fixture smoke script | Implemented | `scripts/make_fixture_graph.py`, `scripts/run_fixture_smoke.py` |
| Automated test suite | 210 tests passing on synthetic fixtures | `tests/` |
| Datasheet draft | Draft written, pending real data/tuning | `docs/DATASHEET_DRAFT.md` |
| Architecture/implementation notes | Written | `docs/ARCHITECTURE.md` |
| Testing/evaluation notes | Written | `docs/TESTING_AND_EVALUATION.md` |
| Sample fixture smoke/demo artifacts | Written and labelled as smoke/demo | `results/` |
| OSM extract / study area / real graph statistics | **Not started / blocked** | — |
| Development-only tuning and frozen test set | **Not started / blocked** | — |
| Final experiment, sensitivity analysis, error analysis | **Not run** | — |
| Final report deliverables `01_Final_Report`..`08_Research_Summary` | **Not produced** | — |

## 3. Verification snapshot

Run from the repository root on 23 December 2026:

```powershell
python -m compileall -q src tests scripts
python -m pytest -q
python scripts/run_fixture_smoke.py
```

Results on the synthetic fixtures:

- Compilation succeeded.
- All **210** automated tests passed (normal, ambiguous, failure, integration,
  property-style randomized graph checks, leakage, log schema and performance
  smoke).
- Fixture smoke produced 5 demo log records and 44 evaluation log records
  (11 smoke cases × 4 methods). The CLI/evaluation output displays
  `FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS`.
- Fixture manifest has 30 nodes, 98 directed edges, 49 physical segments and 11
  smoke cases. These are **synthetic fixture counts**, not OSM statistics.

Test outputs are summarized in `docs/TESTING_AND_EVALUATION.md`; exact console
output depends on the machine's runtime for the runtime metric.

## 4. Known prototype limitations / simplifications

These are disclosed so they are not mistaken for finished research:

1. **Synthetic fixtures only.** No real OSM road graph, no real Accra incident
   locations, no real unit bases, no real drain/waterway geometry. The fixture
   grid is arbitrary.
2. **Untuned parameters.** `configs/model.json` and `configs/generator.json`
   contain documented initial assumptions. No development-set tuning has been
   performed. Assumed speeds are not measured traffic data.
3. **Replan override simplification.** Initial dispatcher decisions support
   confirm, reject and override. At replan time, confirming adopts the revised
   route; any non-confirm action (including an override request) halts the trip
   at the current node and is logged as rejection. No mid-trip reassignment to a
   different unit is implemented.
4. **Conservative conflict rule.** Any active unresolved conflict in the report
   set triggers abstention, even if the conflicting segment is off the remaining
   route. This is deliberately conservative and tested.
5. **Observation timing.** Post-departure reports are processed at the next
   simulated node arrival, not continuously during edge traversal. Reports are
   not observed while a human decision is pending.
6. **Correct-abstention definition.** Ground-truth passability is checked at
   dispatch time only; later closures that block a route mid-trip are judged via
   the outcome simulator, not counted as dispatch-time no-passable-route cases.
   Unsnappable failure cases are intended to be reported separately in final
   analysis; the fixture smoke manifest mixes one unsnappable case into its 11
   smoke cases, which is acceptable only for smoke testing.
7. **Paired travel-time comparison.** Uses only cases where both methods have a
   travel time (both safely arrived), not all cases.
8. **Single incident, single unit.** No multi-incident assignment, no dynamic
   fleet dispatch beyond the selected unit.
9. **No network, no real alerting, no LLM.** The core uses only the Python
   standard library and local files. All alerts are simulated draft payloads.
10. **Final deliverables not produced.** Handbook-format final report, system
    card, datasheet final, final results tables/figures, recorded demo, feedback
    log, contribution table and team sign-off remain outstanding.

## 5. Blocked on external inputs / team decisions

| Blocker | Needed before |
|---|---|
| Real OSM extract of final Accra study area, with local-only preprocessing and documented provenance | Real graph validation, data-access evidence, final datasheet |
| Data-access evidence (source/query, dates, actual counts, snapshot) | M3/final evidence; data-access checklist |
| Confirmation of study area and road-class/unit/hospital assumptions | Final graph and unit data |
| Development set (100 cases) and dev-only tuning of lambda/thresholds/report handling | Freezing final configs |
| Frozen test manifest (200 cases: 40 locations × 5 profiles), disjoint seeds, hash/commit | Final experiment; no tuning on it |
| Ethics/lecturer confirmation (even if no human participants) | Any human-participant feedback activity; final compliance record |
| Team ID, final roles, repository URL and citation verification | Final report/submission |
| Final report package and handbook page constraints | Final submission |

## 6. Suggested next steps (after blockers are cleared)

1. Build/validate the real local OSM-derived graph with a script that records
   provenance and validation summary; commit data-access evidence (or point to
   its approved location) without inventing counts.
2. Define real study-area incident locations and unit locations; prepare a
   susceptibility proxy from documented drainage/waterway/lower-ground source
   data or explicitly label a synthetic exposure layer.
3. Build the 100-case dev manifest and tune `lambda`, thresholds and risk
   parameters on dev only; freeze the winning configuration and record tuning
   runs.
4. Build and freeze the 200-case test manifest; verify split seed disjointness
   and frozen shape; commit its manifest/hash.
5. Run the full paired evaluation (B0, B1, P1, P2) with bootstrap 2000,
   McNemar/Wilcoxon/Holm statistics, error analysis, speed ±20% sensitivity and
   risk-weight sensitivity; regenerate all final tables/figures from scripts.
6. Record the manual demo (clear route, closure/replan, ambiguous conflict,
   off-map, blocked/no-safe-route, false report), update the demo evidence and
   feedback log as applicable under the ethics rules.
7. Produce final report deliverables, final datasheet/system card, updated
   AI-use log/contribution statement, and team review/sign-off. Do not commit
   or present fixture smoke numbers as final results.
