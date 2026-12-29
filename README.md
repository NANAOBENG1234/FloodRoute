# FloodRoute

**A human-in-the-loop route and unit recommender for dispatch officers during Accra floods.**

> **Project status:** Milestone 2 documentation is drafted, and a runnable prototype now exists on branch `feat/dispatch-console` (built on `feat/agent-core`) — **using synthetic fixtures only**. It includes a local offline request portal and human-in-the-loop dispatch console. There is no real OpenStreetMap extract, frozen study area, tuned development configuration or final 200-case result set yet. All alerts described here are simulated. FloodRoute is not a live emergency service, and the portal is not a real emergency channel.

FloodRoute is a DCIT 313 — Artificial Intelligence group project. It investigates whether A* search with flood-risk-aware costs and dynamic replanning can achieve a higher safe-arrival rate than distance-only uniform-cost search under simulated flood conditions on an OpenStreetMap road network of a small Accra study area.

The project is deliberately a **decision-support prototype**. The agent recommends a unit and route; a simulated dispatch officer confirms, rejects, or overrides. The project does not contact real emergency services, send real alerts, or claim to replace responder judgement.

## Start here

| Document | What it contains |
|---|---|
| [Milestone 2 Proposal](docs/DCIT313_Milestone_2_Proposal.md) | Full academic proposal and design: problem, literature, PEAS, architecture, algorithms, data, ethics, evaluation, and risks. |
| [Implemented Architecture](docs/ARCHITECTURE.md) | How the code maps to the visible agent loop, module responsibilities, search/risk/replanning semantics, leakage controls and CLI. |
| [Datasheet (DRAFT)](docs/DATASHEET_DRAFT.md) | What data/configs exist now (synthetic only), generator rules, untuned parameters and what the final datasheet still requires. |
| [Testing and Evaluation Notes](docs/TESTING_AND_EVALUATION.md) | Test suite, T1–T14 mapping, metrics/statistics, traced cases and what final evaluation still requires. |
| [Implementation Status](docs/IMPLEMENTATION_STATUS.md) | What is implemented, verified limitations, blockers and next steps. |
| [Fixture Smoke Artifacts](results/README.md) | Clearly labelled synthetic smoke/demo outputs; **not final results**. |
| [Project Pitch](docs/FloodRoute_Project_Pitch.md) | 30–45 second elevator pitch, 2–3 minute academic pitch, and 3–5 minute technical pitch with defence notes. |
| [Milestone 2 Submission Checklist](docs/MILESTONE_2_SUBMISSION_CHECKLIST.md) | Historical M2 draft checklist; outstanding evidence still applies to final delivery. |
| [AI-Use Log](ai_use_log.md) | Record of AI assistance in documentation and implementation, and verification responsibilities. |

## Quick start (synthetic fixture only)

Requirements: Python 3.11+ (developed with Python 3.13). Runtime code uses only the Python standard library; `pytest` is needed for tests. Everything runs offline; there is no network access, no paid API and no LLM in the decision loop.

```powershell
# From the repository root (PowerShell)
python -m pip install pytest

# Run all automated tests (260 tests on the synthetic fixtures)
python -m pytest -q

# Run the CLI directly from the source tree without installing
$env:PYTHONPATH = "src"
python -m floodroute validate-graph
python -m floodroute demo normal --no-log
python -m floodroute demo all --no-log
python -m floodroute evaluate --no-write --bootstrap-resamples 200

# Launch the local offline request portal + dispatch console (simulation only)
python -m floodroute serve
# ...or without opening a browser automatically:
python -m floodroute serve --no-open
```

`serve` starts a loopback-only server on `http://127.0.0.1:8765/`. It serves only bundled static files, uses synthetic fixture data and makes no outbound network calls. See [Local simulation app](#local-simulation-app-request-portal--dispatch-console) below.

Optional editable install (then `floodroute ...` works without `PYTHONPATH`):

```powershell
python -m pip install -e .
floodroute validate-graph
```

Regenerate the committed synthetic smoke/demo artifacts:

```powershell
python scripts/run_fixture_smoke.py
```

> **Read the banners.** Every demo prints `FLOODROUTE SIMULATED DEMO - NOT FOR REAL DISPATCH`. The default `evaluate` run uses the 11-case synthetic fixture manifest and prints `FIXTURE SMOKE EVALUATION - NOT FINAL RESULTS`. These outputs only exercise the pipeline; they are not experimental findings.

---

## Local simulation app (request portal + dispatch console)

> **Simulation only.** FloodRoute is a research prototype, **not** an operational emergency tool and **not** a real emergency channel. All graphs, units, localities, incidents, closures and alerts are synthetic. The portal sends nothing to real services, places no calls or messages and makes no external network requests.

The bundled local web app links two views on the same synthetic fixture graph:

1. **Request emergency (`#/request`, default).** A locality request form lets someone pick a synthetic fixture junction on a 5 × 6 grid map (or use the select fallback), choose an emergency type, severity, people affected, description and optional contact details. Submitting queues the request for the dispatch team and shows a requester tracker. The tracker reports only queue/dispatch status (received, dispatcher review, unit dispatched, simulated response, arrived — or referred/rejected); it never exposes hidden ground truth or the evaluator-only arrival verdict.
2. **Dispatch team (`#/dispatch`).** The dispatcher console lists incoming locality requests above the five scripted demo scenarios. Selecting a request or scenario opens a case with:
   - the case header, synthetic map and an incoming request/queue list (polled every 3 s);
   - a **route guidance** panel that turns the recommended route into turn-by-turn steps on the synthetic graph, with distance, travel time and simulated ETA computed locally from the agent-visible graph;
   - the agent decision brief and evidence, the explicit **confirm / reject / override** decision gate, simulated alert drafts (only after confirmation or override) and the evaluator-only outcome after completion.

Behaviour and limits:

- A locality request is placed on a node of the synthetic fixture grid with S1 fixture conditions; it is **not** real Accra geocoding or a real incident report.
- Human confirmation, rejection and override remain explicit. After an abstention, the dispatcher can attempt an override; the agent validates it and rejects it (with a logged failed attempt) when the unit is unavailable, the incident is beyond the snap distance or no finite-cost route exists. Mid-trip reassignment to another unit is not implemented.
- Routes shown in guidance meet the configured method conditions and are described as the lowest-cost route under the selected method; they are not described as risk-free or as the real-world shortest path. Guidance is not GPS, live tracking or real-world navigation.
- Changing the routing method for a request starts a fresh session (the previous request session is closed). A session left open with no decision can be rejected; requests are held in memory only and are cleared when the server stops.

---

## 1. Project description

FloodRoute is a search and planning agent for flood emergency dispatch. Given a simulated distress report, it:

1. Validates the distress report and snaps the incident to a road-graph node (or refers if unsnappable).
2. Filters closure reports to those available at decision time.
3. Estimates report-based risk on affected physical road segments.
4. Searches the road graph from each available responder unit.
5. Ranks unit-and-route candidates by total cost, travel time and unit ID.
6. Abstains and refers when no recommendable route exists.
7. Replans (P2 only) when a relevant new report affects the remaining route.
8. Requires simulated dispatcher confirmation before any alert is drafted.

**Research question.** Under simulated flood closures on an OpenStreetMap road graph of a small Accra area, does A* with flood-risk-aware costs and replanning achieve a higher safe-arrival rate than distance-only uniform-cost search?

**Primary hypothesis (H1).** The full method (P2) has a higher safe-arrival rate than the baseline (B0) on the frozen test set.

**Null hypothesis (H0).** There is no difference.

No final test has been run, so neither hypothesis is accepted or rejected here.

## 2. Problem overview

During heavy rain, flooding disrupts mobility in Accra and can make parts of the road network impassable. Emergency responders must reach incidents on a network whose passability changes during an event.

Two Accra studies frame the problem:

- A hydrological screening of part of the Greater Accra Metropolitan Area identified **163 flood-induced roadblocks** with depths of at least 0.3 m, impassable to normal vehicles (Balstrøm et al., 2024).
- A GIS study of four peripheral Accra sites computed fastest routes from responder bases to flood hotspots using OpenStreetMap, but interviews found those routes **unsuitable for emergency services** because of narrow passages and conditions during floods (Kofie et al., 2024).

Static, offline routes are therefore insufficient. Dispatch officers need recommendations that account for roads that close and reopen, and that acknowledge uncertainty about road passability. The problem is not only where water is deepest; it is that the set of passable roads changes while a unit is en route.

Ghana already operates a national 112 emergency call platform, and NADMO has announced a flood-reporting app. FloodRoute is positioned as **complementary route-planning support**, not as a replacement for those systems. The project makes no claim about how responder routes are chosen today.

## 3. Why FloodRoute matters

| Stakeholder | Why it matters |
|---|---|
| Dispatch officers | A ranked, explainable recommendation that accounts for reported closures and says when it cannot recommend a route. |
| Residents waiting for help | Potentially faster and safer arrival of responders under flood conditions. |
| Responder units | Reduced exposure to impassable or unsuitable roads. |
| Researchers and planners | A reproducible testbed for comparing routing strategies under simulated flood uncertainty. |

The project does **not** claim that it will reduce casualties or response times in the real world. The justified claim is narrower: it tests whether risk-aware A* with replanning produces a higher safe-arrival rate than distance-only uniform-cost search under a documented set of simulated conditions.

## 4. Project objectives and current status

| ID | Objective | Target | Status (23 December 2026) |
|---|---|---|---|
| O1 | Characterise the Accra flood-routing problem and review related work. | Milestone 2 | Documentation drafted; citation verification outstanding. |
| O2 | Select and validate a small Accra study area with adequate OpenStreetMap coverage. | Milestone 2–3 | **Outstanding.** No OSM extract, study area, counts or data-access evidence yet. |
| O3 | Build a synthetic flood scenario generator with hidden ground truth and noisy reports. | Milestone 3 | Implemented on synthetic fixtures, untuned; real-data calibration not applicable/not done. |
| O4 | Implement the distance-only baseline (B0) and the heuristic baseline (B1), with tests. | Milestone 3 | Implemented and tested on synthetic fixtures. |
| O5 | Implement risk-aware A* (P1) and dynamic replanning (P2). | Milestone 4 | Implemented and tested on synthetic fixtures; parameters untuned. |
| O6 | Implement unit selection, abstention, and human referral. | Milestone 4 | Implemented and tested on synthetic fixtures. |
| O7 | Evaluate the methods on a frozen test set with confidence intervals, paired tests, and ablations. | Milestone 4 | Harness and statistics implemented; fixture smoke only. **Final frozen-test evaluation not run.** |
| O8 | Document ethics, limitations, reproducibility, and AI use. | Milestone 4 | Drafts/status notes updated; ethics confirmation, final report and sign-off outstanding. |

Success is defined as delivering a working, reproducible comparison and a clear answer to the research question — whether or not H1 is supported. A negative result is a valid outcome.

## 5. Key capabilities

| Capability | Description | Current status |
|---|---|---|
| Incident location snapping | Map a simulated distress location to the nearest road-graph node; refer if beyond a threshold. | Implemented on synthetic fixtures |
| Report filtering | Use only reports available at decision time; record delay and reliability; ignore stale reports. | Implemented |
| Risk-aware edge costs | Penalise edges using a report-based risk estimate and risk-aversion weight. | Implemented with **untuned defaults** |
| A* route search | Search from each available unit with an admissible straight-line heuristic. | Implemented (B1, P1, P2) |
| Unit selection | Rank unit-and-route candidates by total cost, then travel time, then unit ID. | Implemented |
| Dynamic replanning | Re-run search from the unit's current position when a new relevant report arrives. | Implemented for P2 |
| Abstention and referral | Decline to recommend when no finite-cost route exists, location cannot be snapped, cost exceeds threshold, or reports conflict; include reason, evidence and recommended human action. | Implemented |
| Locality request portal | Synthetic locality emergency form (fixture junction, emergency type, severity, description, optional details) queued for the dispatch team. Not a real emergency channel; nothing leaves the local process. | Implemented on synthetic fixtures; local browser smoke checks |
| Request queue and requester tracker | Newest-first incoming queue with 3 s polling; requester tracker maps both arrival verdicts to the same status and never exposes hidden truth or the evaluator-only verdict. | Implemented on synthetic fixtures |
| Dispatch guidance console | Map, incoming queue, agent decision brief/evidence, decision gate (confirm/reject/override), replan review, simulated alert drafts, evaluator-only outcome and locally computed turn-by-turn guidance. | Implemented; guidance uses synthetic graph geometry, not GPS or live tracking |
| Human confirmation | Require the dispatcher to confirm, reject or override before a simulated alert is drafted. | Implemented with a simulated dispatcher; no real alerts |
| Decision log | Append-only JSONL record of agent inputs visible at decision time, recommendation/referral, human decision, replans, simulated outcome and metrics. | Implemented, schema `floodroute-decision-log/1.0`; sample fixture log committed |
| Synthetic flood generator | Generate closures and noisy reports with hidden ground truth and recorded seeds. | Implemented (`floodgen-0.1.0`), parameters untuned |
| Evaluation harness | Compute safe-arrival rate, safe travel time, nodes expanded, replans, abstention, correct abstention, runtime; paired statistics. | Implemented; fixture smoke only |
| Documentation set | Proposal, README, pitch, checklist, architecture, datasheet draft, testing notes, status, AI-use log. | Drafted; final report deliverables outstanding |
| Real OSM graph and study area | Local OSM-derived graph, validation counts, data-access evidence. | **Outstanding** |
| Development tuning and frozen test set | Tune on 100 dev cases only; freeze 200 test cases; final runs. | **Outstanding** |

## 6. How the intelligent agent works

FloodRoute is a goal-based planning agent with utility-based elements and a human supervisor. It has a goal (reach the incident safely), a utility function (risk-adjusted cost), a model of the environment (the road graph and report-based risk estimates), and a set of actions (recommend, replan, abstain).

The agent does **not** learn from data, does **not** use a large language model in the decision loop, and does **not** send real alerts. Given the same inputs and seed, its behaviour is deterministic.

### Agent workflow

```mermaid
flowchart TD
    A["Distress report<br/>location, severity, time"] --> B["Parse and snap location"]
    B --> C{"Within snap<br/>distance?"}
    C -- "No" --> R["Abstain and refer<br/>to dispatcher"]
    C -- "Yes" --> D["Filter closure reports<br/>and estimate risk"]
    D --> E["Run search from each<br/>available unit"]
    E --> F{"Finite route below<br/>cost threshold?"}
    F -- "No" --> R
    F -- "Yes" --> G["Rank unit and route"]
    G --> H["Present recommendation<br/>to dispatcher"]
    H --> I{"Dispatcher<br/>confirms?"}
    I -- "No (reject)" --> R2["Log rejection; no alert"]
    I -- "Yes or override" --> J["Draft simulated alert"]
    J --> K["Travel; P2 observes new<br/>reports at node arrival"]
    K --> M{"Relevant new report<br/>affects remaining route?"}
    M -- "No" --> O["Outcome simulator checks<br/>true closures"]
    M -- "Yes" --> N["P2 replans from current node<br/>and asks dispatcher to confirm"]
    N --> H
    O --> L["Log decision and outcome"]
```

The actual six-stage code path is: `input/observation -> state/knowledge -> decision policy -> action/recommendation -> logged outcome/evaluation`, with the human confirmation gate between action and execution. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and the rendered traces in [results/demo/traces.txt](results/demo/traces.txt).

### Decision rules

- **Finite-cost route exists and is below threshold:** recommend the lowest-cost unit-and-route pair (ties: lower travel time, then lower unit ID).
- **New relevant closure affects the current route:** P2 replans from the unit's current position and presents the revised recommendation for confirmation.
- **No available unit, no finite-cost route, cost above threshold, unsnappable location, or conflicting reports:** abstain and refer with a reason, evidence and recommended human action. No alert is drafted.
- **Human rejects:** log the decision; do not execute or send an alert.
- **Human overrides initial unit choice:** recompute a route for the chosen available unit, log the override and draft a simulated alert only after that decision.
- **Human rejects a replan:** halt at the current node, log the rejection and draft no replan alert.

## 7. System architecture

The architecture separates **hidden ground truth** from the **agent's information**. The synthetic generator produces both a true closure timeline and a stream of noisy reports. The agent sees only reports. The outcome simulator alone sees the truth.

```mermaid
flowchart LR
    subgraph Sources["Data sources (offline local files)"]
        Graph["Road graph JSON<br/>(synthetic fixture now)"]
        Units["Unit list JSON<br/>(synthetic fixture now)"]
        Config["Versioned configs"]
        Gen["Synthetic flood generator<br/>seeded RNG"]
    end

    subgraph Agent["FloodRoute agent"]
        Parse["Report parser and<br/>location snapper"]
        Risk["Risk estimator"]
        Search["Search from each<br/>available unit"]
        Select["Unit/route selection<br/>and abstention"]
        Replan["P2 replanning on<br/>relevant new report"]
    end

    subgraph Human["Human in the loop"]
        Dispatch["Simulated dispatch officer"]
    end

    subgraph Verification["Verification and storage"]
        Engine["Trip execution engine"]
        Outcome["Outcome simulator"]
        Stats["Metrics and statistics"]
        Log["JSONL decision log"]
    end

    Graph --> Parse
    Units --> Search
    Config --> Risk
    Config --> Search
    Gen -. "reports only" .-> Parse
    Parse --> Risk
    Risk --> Search
    Search --> Select
    Select --> Dispatch
    Select --> Engine
    Dispatch -- "confirm / reject / override" --> Engine
    Engine -- "reports at node arrival" --> Replan
    Replan --> Search
    Gen -. "hidden ground truth only" .-> Outcome
    Engine -- "traversals" --> Outcome
    Outcome --> Stats
    Engine --> Log
    Outcome --> Log
    Stats --> Log
```

| Layer | Components in code | Responsibility |
|---|---|---|
| Data sources | `configs/`, `data/fixtures/`, `generator.py` | Versioned local inputs, synthetic graph/units, simulated closures and reports. |
| Perception and input | `reports.py`, `graph/model.py`, `graph/loader.py` | Validate reports and graph, snap incident to a node. |
| Policy and algorithm | `risk.py`, `search.py`, `units.py`, `agent.py` | Estimate risk, run B0/B1/P1/P2, rank units, abstain/refer, replan. |
| Action and output | `agent.py`, `human.py`, `engine.py` | Present recommendation or referral; require human decision; draft simulated alert only after confirmation. |
| Verification and feedback | `engine.py`, `simulator.py`, `evaluation.py` | Execute simulated trip, check truth-based outcome, compute paired metrics. |
| Storage and logs | `decision_log.py` | Append-only JSONL records with schema version, reproducibility metadata, human decisions and labels; no secrets/personal data. |

**Data boundary and leakage controls (implemented and tested):**

- The agent boundary (`AgentInput`) accepts only the distress report, available closure reports, decision time, static graph, unit list, config and method. It never accepts generator seeds/parameters, ground truth or outcome results.
- Generator output is split: `reports_for_agent(...)` exposes reports only; `ground_truth_for_evaluation(...)` is used only by the outcome simulator and evaluation-side truth helpers.
- Reports with timestamps after a decision time are ignored; post-departure reports become visible only at the next simulated node arrival for P2.
- Baseline methods B0/B1 never read closure reports and never replan.
- Decision-log validation rejects forbidden key names, and truth-derived evaluation fields are kept out of the decision log.
- Development and test manifests are rejected if their seeds overlap; the frozen 200-case test set has not yet been created.

## 8. Search algorithms

Four methods are implemented and compared with a one-factor-at-a-time ablation:

| ID | Method | Risk-aware cost | Heuristic | Replanning | Status |
|---|---|---|---|---|---|
| **B0** | Uniform-cost search on travel time | No | None | No | Implemented |
| **B1** | A* on travel time | No | Straight-line distance / `v_max` | No | Implemented |
| **P1** | A* with risk-aware cost | Yes | Same | No | Implemented, untuned |
| **P2** | A* with risk-aware cost and replanning (FloodRoute) | Yes | Same | Yes, on relevant new reports | Implemented, untuned |

- **B0 → B1** isolates the heuristic.
- **B1 → P1** isolates risk-aware costs.
- **P1 → P2** isolates replanning.
- The **headline comparison** is B0 against P2.

### Uniform-cost search

Uniform-cost search (Dijkstra's algorithm for a single start–goal query) expands the lowest accumulated cost first, using `(g, node_id)` ordering. With non-negative edge costs, the first time the goal is expanded, the path is optimal. It ignores flood reports.

### A* search

A* orders the frontier by `f(n) = g(n) + h(n)`, with deterministic tie-breaking `(f, h, node_id)`. The heuristic is:

```text
h(n) = haversine(n, goal) / v_max
```

With an admissible heuristic, A* is optimal on a fixed graph. Because risk only increases edge costs and travel time already obeys the straight-line bound, the heuristic remains admissible and consistent for the risk-aware cost. The code includes the length plausibility validation and randomized graph tests for admissibility/consistency.

### Risk-aware route planning

The risk-aware edge cost is:

```text
c(e) = t(e) × (1 + λ × r(e))
t(e) = length_m / speed_mps(road_class)
```

where `r(e)` is a report-based risk estimate in `[0, 1]` and `λ ≥ 0` is a risk-aversion weight. A road segment reported freshly closed has infinite cost. `r(e)` is a **cost penalty**, not a calibrated flood probability.

Risk estimation (`risk.py`) uses recency- and reliability-weighted noisy-OR (`w_i = reliability_i × exp(-age/τ)`), treats stale reports (older than `report_stale_after_s`) and future reports as ignored, keeps closures beyond the hard window as finite residual risk, discounts prior closure evidence after a reopening report, and treats opposing reports within `conflict_window_s` as an unresolved conflict that triggers abstention. Both directions of a physical segment share the same closure/risk state.

`λ` (currently 4.0, an **untuned default**) and thresholds must be tuned on the development set only. No tuning has been done yet.

### Dynamic replanning

Only P2 acts on new reports after departure. When a fresh closure report (or a reopening report that conflicts with an active closure report) affects a remaining segment of the current route, P2 updates risk with the full available report set and runs A* again from the current node. It does not silently switch routes: the dispatcher must confirm the revised route before a simulated replan alert is drafted. Up to `max_replans` (3, untuned) are allowed; exceeding the limit, finding no finite route, a route above threshold, or an active conflict causes abstention/referral. Report relevance, observation timing, human rejection and replan-limit behaviour are covered by tests.

### Abstention and human referral

The implemented referral reason codes are:

- `malformed_distress_report`
- `snap_distance_exceeded`
- `conflicting_reports`
- `no_available_units`
- `no_route`
- `cost_threshold_exceeded`
- `replan_limit_reached`
- `replan_no_route`
- `replan_cost_threshold_exceeded`

Every referral includes the reason code, human-readable message, evidence mapping, optional best-available candidate and a recommended human action. An abstention produces no human confirmation prompt and drafts no alert.

## 9. Technology stack

| Layer | Technology used | Purpose / status |
|---|---|---|
| Language | Python 3.11+ (standard library only for runtime) | Implemented; tested on Python 3.13 |
| Core graph/search/risk | Custom code in `src/floodroute/` | Implemented offline; no NetworkX needed |
| Tests | pytest | 260 automated tests on synthetic fixtures (including 50 web app tests) |
| Interface | Command-line interface (`python -m floodroute`) | Implemented (`validate-graph`, `demo`, `evaluate`, `serve`) |
| Local web app | Bundled HTML/CSS/JS served by a Python standard-library loopback HTTP server | Implemented (`python -m floodroute serve`); simulation only, synthetic fixtures only, no CDNs or external calls |
| Logging | JSON Lines, schema `floodroute-decision-log/1.0` | Append-only with fsync and validation |
| Statistics | Standard-library implementations | Bootstrap CI, exact McNemar, Wilcoxon signed-rank with ties, Holm–Bonferroni |
| Data format | Local JSON graph, unit, susceptibility and manifest files | Synthetic fixtures only today |
| OSM preprocessing | Not yet built/run | Needed for real study area; must be offline/local, no runtime OSMnx download helpers |
| Git and GitHub | Git repo; `feat/agent-core` holds the core prototype, `feat/dispatch-console` adds the local web app for issue #39 | `feat/dispatch-console` pushed for team review via PR; no merge yet |

No large language model, paid API, or production cloud service is part of the decision loop. No external service is contacted at runtime.

## 10. Data sources

| Data | Planned source | Licence | Current status |
|---|---|---|---|
| Road network | OpenStreetMap extract, driveable roads | ODbL 1.0 | **Not yet obtained.** Only a synthetic 5 × 6 grid fixture exists. |
| Stations and hospitals | OSM points of interest with documented gaps, or documented synthetic units | ODbL 1.0 / synthetic | **Not yet compiled.** Fixture uses 4 synthetic units (one unavailable). |
| Travel speeds | Assumed by road class | Project assumption | Config contains initial assumptions; **not measured**, untuned, ±20% sensitivity planned. |
| Flood closures and reports | Synthetic generator | Project-generated | Implemented (`floodgen-0.1.0`), parameters untuned. |
| Susceptibility proxy | Distance to global drains/waterways or documented synthetic proxy | To be documented | Fixture uses a synthetic drain polyline; real proxy outstanding. |

**Study area.** A small area within the Open Cities Accra neighbourhoods of Alogboshie, Nima, Akweteman, and Alajo is proposed. The final area will be selected after a road-completeness check. The exact OSM download date, node count, edge count, study-area extent and data-access evidence are **not yet available** and must be recorded.

**OpenStreetMap attribution.** © OpenStreetMap contributors. OpenStreetMap data are available under the [Open Database License (ODbL) 1.0](https://www.openstreetmap.org/copyright). Any shared derived database is intended to be released under the same licence, subject to confirmation. The current synthetic fixtures are **not** OSM data and are labelled as synthetic everywhere.

## 11. Project boundaries and limitations

**Out of scope**

- Live operational use or integration with 112, NADMO, or any real dispatch centre.
- Real alerts, messages, or emergency notifications.
- Real-time weather or flood monitoring.
- Hydrodynamic flood modelling.
- All-hazard routing; multi-incident fleet assignment; production hosting, accounts/authentication, real geocoding or mobile apps (only the bundled offline local simulation web app exists).
- Autonomous dispatch or replacement of responder judgement.
- Personal data, interviews, or human-subject research without approved procedures.
- Large language models or paid APIs in the decision loop.

**Key limitations**

- Synthetic closures are not real flood events. The generator is a stress-testing tool, not a hydrological model.
- OpenStreetMap coverage and positional accuracy vary. The graph does not capture narrow passages or temporary obstructions fully.
- Assumed travel speeds are not measured traffic data.
- The study area is small, so results are not generalisable to all of Accra.
- Safe arrival is a proxy for operational safety, not a guarantee.
- The project makes no claim about current dispatch practice.
- The prototype is not production-ready and must not be used operationally.
- The local web app is simulation-only: locality requests sit on synthetic fixture junctions (no address lookup or geocoding), guidance is computed client-side from synthetic graph geometry (not GPS or live tracking), and requests/sessions live in memory only.
- The current implementation has disclosed simplifications (conservative conflict abstention, replan-alert timing at node arrivals, no mid-trip unit reassignment, override validation limits after a referral); see [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md).

## 12. Repository structure

```text
FloodRoute/
├── README.md
├── ai_use_log.md
├── pyproject.toml
├── requirements.txt
├── configs/
│   ├── model.json               # untuned model/risk/threshold defaults
│   ├── speeds.json              # assumed speeds by road class
│   └── generator.json           # seeded generator and S1-S5 profile parameters
├── data/fixtures/               # SYNTHETIC fixture only (not OSM data)
│   ├── fixture_graph.json
│   ├── fixture_units.json
│   ├── fixture_susceptibility.json
│   └── fixture_manifest.json
├── docs/
│   ├── DCIT313_Milestone_2_Proposal.md
│   ├── FloodRoute_Project_Pitch.md
│   ├── MILESTONE_2_SUBMISSION_CHECKLIST.md
│   ├── ARCHITECTURE.md
│   ├── DATASHEET_DRAFT.md
│   ├── TESTING_AND_EVALUATION.md
│   └── IMPLEMENTATION_STATUS.md
├── results/                     # synthetic smoke/demo artifacts only
│   ├── README.md
│   ├── demo/
│   └── fixture_smoke/
├── scripts/
│   ├── make_fixture_graph.py    # builds synthetic fixture graph/units/manifest
│   └── run_fixture_smoke.py     # regenerates labelled smoke/demo artifacts
├── src/floodroute/
│   ├── graph/                   # model, loader, validation
│   ├── config.py, reports.py, risk.py, search.py, units.py
│   ├── generator.py, simulator.py, cases.py
│   ├── agent.py, engine.py, human.py
│   ├── decision_log.py, stats.py, evaluation.py
│   ├── demo.py, cli.py, webapp.py, __main__.py
│   └── web/                     # bundled offline request portal + dispatch console (HTML/CSS/JS)
└── tests/                       # 260 pytest tests on synthetic fixtures
```

There are no notebooks or real OSM data files yet.

## 13. Development roadmap and status

| Period | Planned deliverable | Status as of 23 December 2026 |
|---|---|---|
| 26 November 2026 | Milestone 2: proposal, repository, evidence of data access | Documentation drafted; **data-access evidence still outstanding**. |
| 27 November – 3 December 2026 | Final OSM area; generator v1; B0/B1 implemented; first unit tests | Generator, B0/B1, tests done on synthetic fixtures; **final OSM area not done**. |
| 4 – 10 December 2026 | Dev/test cases generated and frozen; B0/B1 runs; datasheet draft; leakage checks | Leakage checks and datasheet draft done; **dev/test real cases and runs not done**. |
| By 17 December 2026 | Milestone 3: baseline code, datasheet, frozen case list, first results, logged failures | Code/tests exist on synthetic fixture; **real frozen cases, first real-data results and M3 package outstanding**. |
| 18 December 2026 – 1 January 2027 | P1/P2, ablations, abstention logic | P1/P2/abstention implemented and tested on synthetic fixtures; tuning/final ablation runs pending. |
| By 8 January 2027 | Milestone 4: working prototype, demo recording, passing tests, safety/abstention demo | Core prototype and tests exist; recorded demo, final integration and feedback requirements pending. |
| 9 – 13 January 2027 | Report, system card, datasheet, contribution and AI-use log, viva rehearsal | Not started / drafts incomplete. |
| 14 – 15 January 2027 | Final demonstration and individual viva | Future. |

## 14. Team members and responsibilities

| Member | Student ID | Proposed main role | Proposed supporting role |
|---|---|---|---|
| Akuffo Samuel | 22324067 | Agent and System Lead | Checks that the agent never sees generator rules |
| Eugene Eduful | 22383968 | Data and Evaluation Lead | Builds the baseline and runs the ablations |
| Henry Jagoi | 22394283 | Software and Testing Lead | Demo and code review of the planner |
| Francis Akuamoah | 22301634 | Research and Reporting Lead | Error analysis |
| Agyeman Benedict Nana Obeng | 22395054 | Problem and Ethics Lead | Writes the ambiguous and failure test cases |

Roles are proposed and remain subject to confirmation by the team. Every member must be able to explain A* and the flood generator.

## 15. Testing and evaluation strategy

See [docs/TESTING_AND_EVALUATION.md](docs/TESTING_AND_EVALUATION.md) for the full T1–T14 mapping and evaluation details.

### Evaluation design

- **Test set (planned/final):** 200 cases (40 incident locations × 5 flood scenarios S1–S5).
- **Development set (planned/final):** 100 cases with different seeds, used for tuning.
- **Frozen test set:** case IDs and seeds recorded before final runs; never tuned on. Builders/checkers exist; **real manifests not yet created**.
- **Primary comparison:** P2 against B0, paired across cases.
- **Ablation chain:** B0 → B1 → P1 → P2.
- **Sensitivity (planned):** assumed speeds ±20%; report-noise and risk-weight sensitivity.

### Metrics

| Metric | Definition | Role |
|---|---|---|
| Safe-arrival rate | Proportion of cases where the route reaches the incident without entering a truly closed road. Abstentions and rejections count as not safe-arrived. | Primary |
| Mean travel time of safe arrivals | Average travel time among safe arrivals (reported in minutes). | Secondary |
| Nodes expanded | Number of graph nodes expanded across searches for the case. | Secondary |
| Replans per trip | Number of replans triggered during a trip. | Secondary |
| Abstention rate | Proportion of all cases in which the agent abstains (initial or mid-trip). | Secondary |
| Correct-abstention rate | Among cases with no truth-passable route at dispatch, proportion in which the agent abstains. | Secondary |
| Runtime | Wall-clock time per case. | Secondary |

### Statistical analysis

The harness reports means with 95% bootstrap confidence intervals (fixed bootstrap seed, default 2000 resamples), paired risk difference with bootstrap CI and exact McNemar test for safe arrival, Wilcoxon signed-rank tests with rank-biserial effect size for continuous secondary metrics, and Holm–Bonferroni correction across the secondary metric family at α = 0.05. Pairing requires identical case IDs. Runtime does not have deterministic equality across runs.

### Automated tests

The suite now has **260 passing tests** on synthetic fixtures, covering the proposal's T1–T14 requirements:

1. Graph loads with expected fixture counts (T1) and validation checks (T13).
2. UCS and A* return equal cost on a static graph (T2).
3. A* expands no more nodes than UCS with an admissible heuristic (T3).
4. A closed road never appears in a route (T4).
5. Feasible finite-cost routes produce recommendations and unpassable cases produce referral/abstention (T5–T6).
6. The same seed gives identical scenario, trip and outcome (T7).
7. Non-negative costs (T8); heuristic admissibility and consistency on random small graphs (T9).
8. Replanning triggers only on relevant reports (T10).
9. Unit selection is deterministic with documented tie-breaks (T11).
10. The JSONL decision log matches the versioned schema (T12).
11. Performance smoke test stays within the documented 15 s fixture budget (T14).

Additional tests cover risk semantics, the human confirmation/alert gate, generator invariants, leakage boundaries and CLI behaviour. Fifty web app tests (`tests/test_webapp.py`) cover request validation and sanitisation, queue/tracker privacy (no hidden truth or evaluator verdict), method switching, confirm/reject/override/referral/replan flows, loopback HTTP routes and headers, and static-asset simulation disclaimers. Test classes:

- **Normal:** clear incident, passable route.
- **Ambiguous:** noisy location, conflicting reports.
- **Failure:** all routes blocked, location outside the map, likely false report, malformed input.

### Traced cases (synthetic demos)

Five labelled traces are committed under [results/demo/traces.txt](results/demo/traces.txt): `normal` (clear route), `replan` (sudden-onset closure, mid-trip P2 replan and confirmation), `ambiguous` (conflicting reports, abstention), `failure` (unsnappable location) and `blocked` (no finite route). Run them with:

```powershell
$env:PYTHONPATH = "src"
python -m floodroute demo all --no-log
```

**No final experimental results exist yet.**

## 16. Research references

All references below were supplied in the team brief. The team must verify each entry against its original source before final submission.

Balstrøm, T., Hasholt, B., Allotey, A. N. M., & Gyekye, P. M. (2024). The identification of flood-prone areas in Accra, Ghana using a hydrological screening method. *GeoHazards, 5*(3), 755–779. https://doi.org/10.3390/geohazards5030038

Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems, 65*, 126–139.

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271.

Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics, 4*(2), 100–107.

Koenig, S., & Likhachev, M. (2002). D* Lite. In *Proceedings of the 18th National Conference on Artificial Intelligence (AAAI-02)* (pp. 476–483). AAAI Press.

Kofie, R. Y., Allotey, A. N.-M., Møller-Jensen, L., & Yiran, G. A. B. (2024). A geospatial perspective of flood risk hotspots, transport networks and emergency response services in Accra, Ghana. *Danish Journal of Geography*. https://doi.org/10.1080/00167223.2024.2354352

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.

Yiran, G. A. B., Oteng Ababio, M., Allotey, A. N. M., Kofie, R. Y., & Møller-Jensen, L. (2024). Spatial analysis of exposure of roads to flooding and its implications for mobility in urban/peri-urban Accra. *ISPRS International Journal of Geo-Information, 13*(4), 111. https://doi.org/10.3390/ijgi13040111

## 17. AI-use declaration

The Milestone 2 documentation pass recorded in the proposal and AI-use log was assisted by Claude (Anthropic, via the team brief) and OpenCode with a DeepSeek model for restructuring, consistency/link checking and drafting. That documentation pass did not generate experimental results or invent citations.

**Implementation pass (23 December 2026):** OpenCode with DeepSeek V4.1 Flash Free also assisted in writing the Python package, configuration files, synthetic fixture script, synthetic fixture data, automated tests, smoke script, sample fixture artifacts and draft implementation documentation under the user's direction. It did not obtain or invent real OSM data, data-access evidence, ethics approval, citations, human decisions or final experimental results. All smoke/demo outputs are explicitly labelled synthetic and non-final. The team remains responsible for reviewing, understanding, testing and approving every line of code, parameter choice, test and document, and for updating the AI-use declaration to match course policy. See [ai_use_log.md](ai_use_log.md).

**Web app pass (29 December 2026):** OpenCode with DeepSeek V4.1 Flash Free assisted, under the user's direction, in building the offline local request portal and dispatch console (`src/floodroute/webapp.py`, `src/floodroute/web/`, the `serve` subcommand, the `referral_override` engine hook and `tests/test_webapp.py`) and updating this README and `docs/IMPLEMENTATION_STATUS.md`. It used synthetic fixtures only, did not add real geocoding, real alerts, external network calls or new data, and did not produce final experimental results. The team must review the app, its wording and its tests before submission.

## 18. Current development status

| Area | Status |
|---|---|
| Milestone 2 documentation | Drafted; team review, citation verification and placeholders outstanding |
| Repository | `feat/agent-core` (core prototype, built from `docs/milestone-2`) and `feat/dispatch-console` (adds the local web app for issue #39; pushed for team review, not merged) |
| Search algorithms (B0, B1, P1, P2) | Implemented and tested on synthetic fixtures; P1/P2 parameters untuned |
| Flood scenario generator | Implemented (`floodgen-0.1.0`) on synthetic fixtures; parameters untuned |
| Outcome simulator | Implemented and tested |
| Unit selection and abstention | Implemented and tested on synthetic fixtures |
| Human confirmation gate and simulated alert drafts | Implemented and tested; no real alerts |
| Offline request portal and dispatch console | Implemented on synthetic fixtures (`python -m floodroute serve`); simulation only, loopback only, no real emergency channel |
| Decision log | Implemented schema `1.0`; sample fixture logs committed; no secrets/personal data |
| Evaluation harness and statistics | Implemented; fixture smoke run only (11 cases × 4 methods) |
| Automated tests | **260 passing** on synthetic fixtures (including 50 web app tests) |
| OSM data, final study area and data-access evidence | **Outstanding** |
| Dev tuning and frozen 200-case test set | **Not started** |
| Final experimental results | **None** |
| Ethics confirmation | **Outstanding** — lecturer confirmation required |
| Citation verification | **Outstanding** — every reference must be checked |
| Team ID and repository URL | **Placeholders** |
| Final report deliverables (`01_Final_Report` … `08_Research_Summary`) | **Not produced** |

### What exists today

- The Milestone 2 proposal, pitch, historical checklist, this README and AI-use log.
- Architecture, datasheet draft, testing/evaluation notes and implementation status docs.
- A working offline Python package on a synthetic fixture graph, generator, outcome simulator, agent, human gate, decision log, statistics, evaluation harness and CLI.
- 260 automated tests, all passing on synthetic fixtures.
- Five labelled traced demos and a labelled fixture smoke evaluation in `results/`.
- An offline local web app (`python -m floodroute serve`): resident request portal, incoming request queue and human-in-the-loop dispatch console with locally computed route guidance on the synthetic fixture graph.

### What does not exist yet

- Any real OSM extract, real Accra graph statistics, study area freeze or data-access evidence.
- Any development-set tuning or frozen 200-case test set.
- Any final experimental result, sensitivity analysis or error analysis on real data.
- Any ethics confirmation or lecturer approval.
- Any recorded final demo, handbook final report package, system card, or team sign-off.
- Any merge of the implementation branches, real-data run or final release.

**Submission readiness:** not yet ready. The core software and draft documentation exist, but the final experiment and course deliverables depend on the outstanding data, ethics and team items listed in [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md).

## Licence and attribution

- **OpenStreetMap data (when added):** © OpenStreetMap contributors, licensed under the [Open Database License (ODbL) 1.0](https://www.openstreetmap.org/copyright). Any shared derived database is intended to be released under the same licence, subject to confirmation.
- **Project code:** licence to be confirmed by the team. No licence file has been added yet.
- **Synthetic scenarios, fixture data and documentation:** project-generated; cite the project if reused. Synthetic fixtures are not OSM data.

## Contact

This is a course project. The team ID, repository URL, and contact details will be added when confirmed.
