# FloodRoute — Implemented Architecture and Agent Loop

**Status:** implementation notes for the prototype on branch `feat/agent-core`.
All bundled graphs, units and scenarios are **synthetic test fixtures**, not
OpenStreetMap extracts, real Accra roads, real emergency units or real floods.
All alerts are simulated drafts. FloodRoute is not a live emergency service.

This document describes the code that exists in `src/floodroute/` and how it
maps to the Milestone 2 proposal. It does not claim final experimental results.

## 1. Visible agent loop

The required loop is visible in code and in the CLI trace (`results/demo/traces.txt`):

| Stage | What happens | Main code |
|---|---|---|
| 1. Input / observation | A distress report and the closure reports available at `decision_time_s`, plus the static graph, unit list and model config. | `reports.py`, `agent.py` (`AgentInput`), `engine.py` |
| 2. State / knowledge | Incident is snapped to a graph node; reports are filtered by time; per-segment risk is estimated; conflicts and stale/future reports are recorded. | `graph/model.py`, `risk.py` |
| 3. Decision policy | B0/B1 run travel-time search; P1/P2 run risk-aware A* from every available unit; candidates are ranked by `(cost, travel_time, unit_id)`; thresholds and abstention rules are applied. | `search.py`, `units.py`, `agent.py` |
| 4. Action / recommendation | Either a unit-and-route recommendation with rationale and risk summary, or a structured referral (`reason_code`, evidence, recommended human action). No alert is drafted here. | `agent.py` |
| 5. Human in the loop | A (simulated) dispatcher confirms, rejects or overrides the initial recommendation. Replan recommendations also require confirmation. | `human.py`, `engine.py` |
| 6. Execution, replanning, outcome | A simulated alert is drafted only after confirmation. P2 observes new reports at simulated node arrivals, replans from its current node when relevant, and asks for confirmation. The outcome simulator alone reads hidden ground truth. | `engine.py`, `simulator.py`, `evaluation.py` |

## 2. Component diagram

```mermaid
flowchart LR
    subgraph Sources["Data sources (offline local files)"]
        Graph["Road graph JSON<br/>(synthetic fixture now;<br/>local OSM-derived JSON later)"]
        Units["Unit list JSON<br/>(synthetic fixture now)"]
        Config["configs/*.json<br/>model, speeds, generator"]
        Gen["Scenario generator<br/>seeded RNG"]
    end

    subgraph Agent["FloodRoute agent (no truth access)"]
        Parse["Report validation and<br/>incident snapping"]
        Risk["Risk estimator<br/>(reports only)"]
        Search["Search from every<br/>available unit<br/>B0/B1/P1/P2"]
        Select["Unit selection and<br/>abstention rules"]
        Replan["P2 relevance check and<br/>replan from current node"]
    end

    subgraph Human["Human in the loop (simulated)"]
        Dispatch["Dispatcher policy<br/>confirm / reject / override"]
    end

    subgraph Eval["Evaluation side (hidden truth allowed)"]
        Engine["Trip execution engine"]
        Outcome["Outcome simulator"]
        Stats["Metrics and paired<br/>statistics"]
        Log["JSONL decision log<br/>(append-only)"]
    end

    Graph --> Parse
    Units --> Search
    Config --> Risk
    Config --> Search
    Gen -- "reports_for_agent / report stream only" .-> Parse
    Parse --> Risk
    Risk --> Search
    Search --> Select
    Select -- "recommendation or referral" --> Dispatch
    Select --> Engine
    Dispatch -- "human decision" --> Engine
    Engine -- "new reports at node arrival" --> Replan
    Replan --> Search
    Gen -- "ground_truth_for_evaluation only" .-> Outcome
    Engine -- "traversals" --> Outcome
    Outcome --> Stats
    Engine --> Log
    Outcome --> Log
    Stats --> Log
```

## 3. Modules

| Module | Responsibility |
|---|---|
| `config.py` | Loads and validates `configs/model.json`, `configs/speeds.json`, `configs/generator.json`; typed `ModelConfig`, `SpeedTable`, `GeneratorConfig`, `ScenarioProfile`. |
| `graph/model.py` | Immutable graph/node/edge model, canonical undirected `segment_id`, haversine distance, nearest-node snapping, travel time from the speed table. |
| `graph/loader.py` | Local JSON graph validation: CRS `EPSG:4326`, unique nodes/edges, endpoints exist, positive finite lengths, known driveable road classes, geometry endpoint consistency, length plausibility check, optional pruning of disconnected components with reporting. No network access. |
| `reports.py` | Strict `DistressReport` and `ClosureReport` dataclasses and parsers; unknown fields are rejected; temporal filtering (`report_time_s <= decision_time_s`). |
| `risk.py` | Report-based risk estimator. Canonicalises reversed segment endpoint order. Produces per-segment `EdgeRisk` and `Conflict` records. |
| `search.py` | Deterministic B0 uniform-cost search, B1 travel-time A*, P1/P2 risk-aware A*. |
| `units.py` | Unit validation/loading and deterministic unit-and-route selection. |
| `generator.py` | Seeded synthetic flood scenario generator with strictly separated report and ground-truth accessors. |
| `human.py` | Simulated dispatcher decisions and the simulated-alert gate. |
| `agent.py` | Stateless decision policy: initial decision, referrals, override route builder, mid-trip replan. |
| `engine.py` | Simulated trip execution: observation, human gate, alert draft, travel, report observation at node arrival, replan flow, outcome handoff. |
| `simulator.py` | Outcome simulator and evaluation-side truth helpers (`has_passable_route_at_dispatch`, `truly_closed_segments_at`). |
| `cases.py` | Strict case manifest schema, split/seed checks, deterministic manifest builders, frozen 200-case shape checker. |
| `evaluation.py` | Paired method comparison harness, per-method metrics, bootstrap intervals, McNemar/Wilcoxon/Holm comparisons, report formatting. |
| `stats.py` | Standard-library statistical helpers. |
| `decision_log.py` | Versioned append-only JSONL records, validation, forbidden-key guard, metadata helpers. |
| `demo.py` | Five traced synthetic demo cases and the visible-loop trace formatter. |
| `cli.py` | `validate-graph`, `demo` and `evaluate` commands. |

## 4. Search and cost semantics

Internal units are metres, metres per second and seconds. Display travel times in
evaluation reports are converted to minutes.

| Method | Cost | Heuristic | Reports | Replans |
|---|---|---|---|---|
| B0 | `t(e)` (travel time) | none (uniform-cost) | never read | no |
| B1 | `t(e)` | `haversine(n, goal) / v_max` | never read | no |
| P1 | `t(e) * (1 + lambda * r(e))`; reported closed = infinity | same | read at decision time | no |
| P2 | same as P1 | same | read at decision time and at node arrivals | yes, on relevant new reports |

- `t(e) = length_m / speed_mps(road_class)`.
- `r(e) in [0, 1]` is a bounded **cost penalty**, not a flood probability.
- `v_max` is the largest assumed speed in `configs/speeds.json` (13.9 m/s on the fixture).
- A* tie-break order is `(f, h, node_id)`; B0 uses `(g, node_id)`.
- The heuristic is admissible and consistent for both travel-time and risk-aware
  costs because risk only increases edge cost and travel time already satisfies
  the straight-line/v_max bound.

## 5. Risk estimator semantics

`risk.assess_risk(reports, decision_time_s, config)`:

1. Reports with `report_time_s > decision_time_s` are excluded (future reports
   are recorded as ignored). They cannot affect any decision.
2. Reports older than `report_stale_after_s` are stale and ignored.
3. Reports on the same physical segment are grouped after canonicalising endpoint
   order (`"Y--G"` and `"G--Y"` are the same segment).
4. An unresolved conflict exists when a `closed` and a `reopened` report for the
   same segment are within `conflict_window_s` of each other. That segment is
   marked impassable, and the agent abstains with `conflicting_reports`. The
   prototype uses the conservative rule that **any active conflict** in the
   available report set triggers abstention, even if it is not on the best route.
5. A fresh closure (latest report is `closed`, age <= `hard_closure_max_age_s`)
   makes the segment impassable (`infinity` cost).
6. A closure older than the hard window but not stale leaves finite residual
   risk.
7. A latest `reopened` report discounts earlier closure evidence by
   `(1 - reliability_of_reopening)`.
8. Risk is a recency-weighted noisy-OR: `w_i = reliability_i * exp(-age / tau)`,
   `r = 1 - product_i(1 - w_i)`, clipped to `[0, 1]`.

These parameter values are **initial untuned defaults** (`configs/model.json`).
They must be tuned on the development set only before final evaluation.

## 6. Unit selection, abstention and human decisions

- Every available unit is searched to the incident node. Unavailable units are
  listed but never searched or recommended.
- Ranking is ascending `(total cost, travel time, unit_id)`.
- Abstention/referral reason codes currently implemented:
  `malformed_distress_report`, `snap_distance_exceeded`, `conflicting_reports`,
  `no_available_units`, `no_route`, `cost_threshold_exceeded`,
  `replan_limit_reached`, `replan_no_route`, `replan_cost_threshold_exceeded`.
- Every referral carries `reason_code`, `message`, `evidence`,
  `best_available` (nullable) and `recommended_human_action`.
- No simulated alert is drafted until a human decision exists. `human.py` raises
  if an alert is requested without confirmation/valid override.
- Initial dispatcher actions: `confirm`, `reject`, `override` (override names an
  available unit and optional reason; the override route is recomputed and
  logged).
- Replan dispatcher actions: `confirm` adopts the revised route and drafts a
  simulated replan alert after confirmation; any non-confirm action (including a
  rejected override) halts the trip at the current node and is logged as a human
  rejection. This is a documented prototype simplification: there is no mid-trip
  override to a different unit. The safety behaviour (no silent switch, no alert
  without confirmation) is preserved.

## 7. Replanning semantics

- Only P2 acts on new reports after departure.
- Reports are visible to the engine's P2 path only at the next simulated node
  arrival at or after the report timestamp. A report already present at
  `decision_time_s` is an initial-decision input, not a replan trigger.
- A fresh `closed` report on a remaining route segment triggers replanning.
  A `reopened` report triggers only when it conflicts with an active closure
  report on a remaining route segment.
- Reports on off-route segments, already-traversed segments, future reports, and
  stale reports do not trigger replanning.
- Replanning re-runs P2 A* from the current node and updates risk from the full
  available report set, then presents the revised route for confirmation.
- If the replan count is already at `max_replans`, or the replan finds no finite
  route or a route above threshold, the agent abstains and refers. A conflict in
  the active report set also causes abstention at replan time.
- Each replan record logs trigger report IDs, time, node, old route, new route,
  risk summary, human decision, alert draft (if confirmed) and replan count.

## 8. Leakage controls

- `AgentInput` contains only distress report, closure reports, decision time,
  graph, units, config, method and input error text. It has no truth, seed or
  generator-parameter field.
- `GeneratorOutput` is never passed to agent code. Agent code receives only
  `ClosureReport` objects. Unknown fields on raw report mappings are rejected.
- `engine.run_trip` passes only reports with `report_time_s <= decision_time_s`
  initially; later reports are exposed only at node arrival.
- Baselines B0/B1 never call the risk estimator and never trigger replanning.
- The generator exposes separate `reports_for_agent(...)`,
  `all_reports(...)` (for the trip simulator stream) and
  `ground_truth_for_evaluation(...)`.
- Only the outcome simulator and evaluation-side helpers use hidden truth.
- The decision log has a forbidden-key guard and does not receive
  `has_passable_route_at_dispatch` or true closure intervals; those stay in the
  evaluation JSON.
- Development and test splits are rejected if their seeds overlap; manifest
  checks exist for the frozen 200-case test shape, but the real frozen test set
  has not yet been built.

## 9. Command-line interface

From the repository root:

```powershell
# Option A: use the source tree without installing
$env:PYTHONPATH = "src"

# Option B: editable install (optional)
python -m pip install -e .

python -m floodroute validate-graph
python -m floodroute demo normal --no-log
python -m floodroute demo all --no-log
python -m floodroute evaluate --no-write --bootstrap-resamples 200
python scripts/run_fixture_smoke.py
```

`evaluate` with default arguments uses the synthetic fixture manifest and prints
a `FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS` banner. Any custom
`--manifest`/`--graph` run must carry its own accurate `--data-label` and
`--graph-source`; the CLI defaults to `LOCAL GRAPH RUN - CHECK DATA LABEL` for
non-default paths.
