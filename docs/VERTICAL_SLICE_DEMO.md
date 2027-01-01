# FloodRoute Synthetic Vertical Slice (Milestone 1 Demo)

**Status:** Local synthetic prototype demo (non-authoritative). Not a real emergency dispatch system.  
**Branch:** `feat/synthetic-floodroute-vertical-slice` (local)  
**Scope:** Deterministic end-to-end workflow on the existing synthetic fixture graph.

## What this demonstrates
1. Load a small local synthetic road graph (`data/fixtures/fixture_graph.json`, 30 nodes, 98 directed edges).
2. Create a simulated flood incident (`INC-VS-001`).
3. Apply flood closure as closure report(s) (graph fixture is not mutated).
4. Register/list simulated responder units (`data/fixtures/fixture_units.json`; 4 units, 1 unavailable).
5. Calculate route respecting closure (P1 risk-aware A* excludes closed segment).
6. Recommend responder unit (nearest feasible unit by travel-time/cost via existing agent).
7. Explain recommendation (agent rationale).
8. Present recommendation to simulated dispatcher (CLI).
9. Dispatcher confirms/rejects/overrides (deterministic CLI action).
10. Record decision/outcome (trip result / decision fields; reset demonstrated).

## Synthetic graph structure
- Source: `data/fixtures/fixture_graph.json` (synthetic, not OSM, not real Accra coordinates).
- Nodes: named intersections (`A0`-`E5` grid-like synthetic labels) with lat/lon in a local synthetic coordinate space.
- Edges: directed, with `length_m`, `road_class`, `travel_time_s`, `segment_id` (undirected physical segment id). Opposite directions share segment id.
- Units: `data/fixtures/fixture_units.json` (simulated responder units; no real Ghanaian service represented).

## Scenario setup / flood closure behavior
- Scenario builder: `src/floodroute/vertical_slice.py` (`default_scenario`).
- Incident model: `src/floodroute/incident.py` (`FloodIncident`, `ScenarioState`).
- A closure is applied by converting the incident into `ClosureReport`(s) (`status=closed`, `reliability=1.0`) passed to the agent/engine.
- The original graph fixture is never mutated; reset clears applied reports/state.

## Search algorithm used
- Route planning uses existing search implementation (`src/floodroute/search.py`).
- Vertical slice uses **P1** by default: A* with risk-aware cost `c(e)=t(e)*(1+lambda*r(e))` and admissible straight-line heuristic `h(n)=haversine(n,goal)/v_max`.
- Baseline before-closure reference shown with B1 (A* on travel time). B0/B1/P2 remain available in codebase.
- Heuristic admissibility is preserved by graph validation (edge length >= straight-line distance check) and `v_max` from speed table.

## Unit recommendation logic
- Existing `FloodRouteAgent` (`src/floodroute/agent.py`) selects among available units using graph search/cost (and risk for P1/P2), returning recommendation + rationale or abstain/referral.
- Recommendation includes selected unit, route, travel time/cost, and explanation.

## Human confirmation workflow
- Dispatcher actions: `confirm`, `reject`, `override` (`src/floodroute/human.py`).
- Confirm/override records decision and allows simulated alert drafting; reject records no dispatch/alert.
- Engine (`src/floodroute/engine.py`) records initial decision, human action, executed unit/route, outcome.

## Interface / how to run locally
From repo root (with `src` on PYTHONPATH / installed package):

```powershell
$env:PYTHONPATH='src'
python -m floodroute vertical-slice --action confirm
python -m floodroute vertical-slice --action reject --reason unsafe
python -m floodroute vertical-slice --action override --override-unit U1 --reason dispatcher_preference
python -m floodroute vertical-slice --action confirm --json
```

## Tests
Focused tests: `tests/test_vertical_slice.py` (graph load, directed edges, closure apply/reset, route before/after closure, unreachable, confirm/reject/override recording).

## Known limitations
- Synthetic fixture only; coordinates/names are not real Accra roads or facilities.
- No real OSM routing readiness claim (one-way/turn restrictions/conditional access not fully modeled as real-OSM import pipeline).
- No live flood feeds/weather APIs/external services.
- No web frontend; CLI is the minimal usable interface.
- Unit capacities/ETAs are simulated/simple; no real emergency-service claims.
- Pytest may not be installed in this environment; tests were also runnable via a small direct script.
