# FloodRoute — Implementation Status

**Last updated:** 29 December 2026
**Branch:** `feat/dispatch-console` (created from `feat/agent-core` at `ef8f75c`; adds the local web app for issue #39)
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

`feat/dispatch-console` adds a **simulation-only local web app** (`python -m
floodroute serve`, loopback only): a resident-style locality request portal feeds
an incoming request queue, and a dispatch console guides a human dispatcher
through the proposed route (map, locally computed turn-by-turn steps, decision
gate, simulated alert drafts and an evaluator-only outcome). Locality requests
are placed on synthetic fixture junctions only; there is no real geocoding, no
real emergency channel and no external network access. The requester/queue
projection never exposes hidden truth or the evaluator-only arrival verdict.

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
| Traced demos (normal, replan, ambiguous, failure, blocked) and CLI | Implemented (`serve` subcommand added for the local web app) | `src/floodroute/demo.py`, `cli.py` |
| Offline local web app: request portal → incoming queue → dispatch console with map, locally computed route guidance, decision gate, simulated alert drafts and evaluator-only outcome | Implemented on synthetic fixtures; loopback only; simulation only; not a real emergency channel | `src/floodroute/webapp.py`, `src/floodroute/web/` |
| Engine hook for an explicit override after pre-dispatch abstention | Implemented and tested (override is re-validated by the agent; without it abstention still returns immediately) | `src/floodroute/engine.py` (`referral_override`) |
| Synthetic fixture generator script and fixture smoke script | Implemented | `scripts/make_fixture_graph.py`, `scripts/run_fixture_smoke.py` |
| Automated test suite | 260 tests passing on synthetic fixtures (including 50 web app tests) | `tests/` |
| Datasheet draft | Draft written, pending real data/tuning | `docs/DATASHEET_DRAFT.md` |
| Architecture/implementation notes | Written | `docs/ARCHITECTURE.md` |
| Testing/evaluation notes | Written | `docs/TESTING_AND_EVALUATION.md` |
| Sample fixture smoke/demo artifacts | Written and labelled as smoke/demo | `results/` |
| OSM extract / study area / real graph statistics | **Not started / blocked** | — |
| Development-only tuning and frozen test set | **Not started / blocked** | — |
| Final experiment, sensitivity analysis, error analysis | **Not run** | — |
| Final report deliverables `01_Final_Report`..`08_Research_Summary` | **Not produced** | — |

## 3. Verification snapshot

Core pass (23 December 2026), run from the repository root:

```powershell
python -m compileall -q src tests scripts
python -m pytest -q
python scripts/run_fixture_smoke.py
```

Web app pass (29 December 2026), run from the repository root:

```powershell
python -m compileall -q src tests scripts
python -m pytest -q
python -m floodroute serve --no-open
```

Results on the synthetic fixtures:

- Compilation succeeded.
- All **260** automated tests passed on 29 December 2026 (the original 210 core
  tests plus 50 web app tests: request validation/sanitisation, queue and
  tracker privacy, method switching, decision flows, override/referral and replan
  handling, loopback HTTP routes/headers, and static-asset disclaimers).
- The local web app was also smoke-checked manually in a local browser against
  the synthetic fixtures: portal default view and form validation, request
  submission and tracker updates, dispatch queue, route guidance steps before
  and after confirmation, confirm/reject/override/referral/replan scenarios and
  method switching. This was a manual check only (no browser automation suite is
  committed).
- Fixture smoke on 23 December 2026 produced 5 demo log records and 44 evaluation
  log records (11 smoke cases × 4 methods); those committed artifacts were not
  regenerated by the web app pass. The CLI/evaluation output displays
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
11. **Web app scope and state.** The request portal and dispatch console are a
    local simulation-only demonstration. A locality request selects one of the
    30 synthetic fixture junctions (no address lookup or real Accra geocoding)
    and reuses the S1 fixture conditions; emergency type, severity, people
    affected, description and contact are metadata shown to the dispatcher and
    do not change the synthetic report stream or hidden truth. Requests and
    sessions are held in memory only: restarting the server clears them, and the
    queue/tracker polling stops when the page is closed. No accounts,
    authentication or persistence exist.
12. **Web app guidance is illustrative.** Turn-by-turn steps, distance, travel
    time and simulated ETA are computed client-side from the agent-visible
    synthetic graph and its link geometry. They are not GPS, live tracking,
    real-world navigation or traffic-aware directions, and the synthetic grid
    geometry is not real Accra geography.
13. **Override limits after referral.** After a pre-dispatch abstention the
    console can submit an override attempt, which the agent re-validates. It is
    rejected (and logged as a failed attempt) for unavailable units, unknown
    units, incidents beyond the snap distance or units without a finite-cost
    route; a mid-trip override or a second override during replan review remains
    unsupported. The core `HumanDecision` still carries no wall-clock timestamp;
    the console adds its own UTC audit timestamp to recorded actions.
14. **Older guideline debt flagged, not silently rewritten.** Pre-existing
    wording, workflow, dependency-pinning and documentation gaps recorded in the
    team's guideline audit are outside this branch's scope; this branch avoids
    the prohibited claim wording in all new code, UI text, tests and updated
    documentation sections and flags the remaining remediation in the pull
    request rather than rewriting unrelated material.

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
   off-map, blocked/no-route, false report), update the demo evidence and
   feedback log as applicable under the ethics rules. The local web app
   (`python -m floodroute serve`) can support the demonstration but does not
   replace the recorded demo deliverable.
7. Produce final report deliverables, final datasheet/system card, updated
   AI-use log/contribution statement, and team review/sign-off. Do not commit
   or present fixture smoke numbers as final results.
