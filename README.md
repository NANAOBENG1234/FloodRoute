# FloodRoute

**A human-in-the-loop route and unit recommender for dispatch officers during Accra floods.**

> **Project status:** Milestone 2 documentation complete as a draft; development foundation initialized. No search algorithm, flood simulator, evaluation run or application has been implemented yet. All alerts described here are simulated. FloodRoute is not a live emergency service.

**Repository:** <https://github.com/NANAOBENG1234/FloodRoute>

FloodRoute is a DCIT 313 — Artificial Intelligence group project. It investigates whether A* search with flood-risk-aware costs and dynamic replanning can achieve a higher safe-arrival rate than distance-only uniform-cost search under simulated flood conditions on an OpenStreetMap road network of a small Accra study area.

The project is deliberately a **decision-support prototype**. The agent recommends a unit and route; a simulated dispatch officer confirms, rejects, or overrides. The project does not contact real emergency services, send real alerts, or claim to replace responder judgement.

## Start here

| Document | What it contains |
|---|---|
| [Project Specification](docs/PROJECT_SPECIFICATION.md) | Implementation-facing requirements: users, inputs, outputs, success conditions, human oversight, abstention and open decisions. |
| [System Architecture](docs/ARCHITECTURE.md) | Proposed components, data boundary, interfaces, runtime sequences and technology posture. |
| [Algorithms and Decision Logic](docs/ALGORITHMS.md) | B0, B1, P1 and P2, the cost model, heuristic, unit selection, replanning and abstention. |
| [Data and Simulation](docs/DATA_AND_SIMULATION.md) | Study-area requirements, OSM acquisition, graph schema, flood generator, noisy reports and hidden ground truth. |
| [Testing and Evaluation](docs/TESTING_AND_EVALUATION.md) | Test plan, 200-case evaluation design, metrics, statistics, leakage controls and quality gates. |
| [Milestone 2 Proposal](docs/DCIT313_Milestone_2_Proposal.md) | Full academic proposal and design report: problem, literature, PEAS, architecture, algorithms, data, ethics, evaluation, and risks. |
| [Project Pitch](docs/FloodRoute_Project_Pitch.md) | Three presentation versions: 30–45 second elevator pitch, 2–3 minute academic pitch, and 3–5 minute technical pitch, with defence notes. |
| [Submission Checklist](docs/MILESTONE_2_SUBMISSION_CHECKLIST.md) | Completed items, outstanding information, evidence still required, and lecturer confirmations. |
| [AI-Use Log](ai_use_log.md) | Record of AI assistance, scope, and verification responsibilities. |

---

## 1. Project description

FloodRoute is a proposed search and planning agent for flood emergency dispatch. Given a simulated distress report, it:

1. Locates the incident and snaps it to a road-graph node.
2. Filters the closure reports available at decision time.
3. Estimates flood risk on affected road segments.
4. Searches the road graph from each available responder unit.
5. Recommends the unit and route with the best expected safe arrival.
6. Replans when a new closure report affects the current route.
7. Abstains and refers the case to a human when no safe route can be recommended.

A human confirms every recommendation before any simulated alert is drafted.

**Research question.** Under simulated flood closures on an OpenStreetMap road graph of a small Accra area, does A* with flood-risk-aware costs and replanning achieve a higher safe-arrival rate than distance-only uniform-cost search?

**Primary hypothesis (H1).** The full method (P2) has a higher safe-arrival rate than the baseline (B0) on the frozen test set.

**Null hypothesis (H0).** There is no difference.

## 2. Problem overview

During heavy rain, flooding disrupts mobility in Accra and can make parts of the road network impassable. Emergency responders must reach incidents on a network whose passability changes during an event.

Three Accra studies frame the problem:

- A hydrological screening of part of the Greater Accra Metropolitan Area identified **163 flood-induced roadblocks** with depths of at least 0.3 m, impassable to normal vehicles (Balstrøm et al., 2024).
- A GIS study of four peripheral Accra sites computed fastest routes from responder bases to flood hotspots using OpenStreetMap, but interviews found those routes **unsuitable for emergency services** because of narrow passages and conditions during floods (Kofie et al., 2024).
- An exposure analysis found that a large share of the urban and peri-urban Accra road network is exposed to flooding, so route choice cannot assume that a shortest path remains available (Yiran et al., 2024).

Static, offline routes are therefore insufficient. Dispatch officers need recommendations that account for roads that close and reopen, and that acknowledge uncertainty about road passability. The problem is not only where water is deepest; it is that the set of passable roads changes while a unit is en route.

Ghana already operates a national 112 emergency call platform, and NADMO has announced a flood-reporting app. FloodRoute is positioned as **complementary route-planning support**, not as a replacement for those systems. The project makes no claim about how responder routes are chosen today.

## 3. Why FloodRoute matters

| Stakeholder | Why it matters |
|---|---|
| Dispatch officers | A ranked, explainable recommendation that accounts for reported closures and says when it cannot recommend a safe route. |
| Residents waiting for help | Potentially faster and safer arrival of responders under flood conditions. |
| Responder units | Reduced exposure to impassable or unsuitable roads. |
| Researchers and planners | A reproducible Accra-specific testbed for comparing routing strategies under simulated flood uncertainty. |

The project does **not** claim that it will reduce casualties or response times in the real world. The justified claim is narrower: it will test whether risk-aware A* with replanning produces a higher safe-arrival rate than distance-only uniform-cost search under a documented set of simulated conditions.

## 4. Project objectives

| ID | Objective | Target |
|---|---|---|
| O1 | Characterise the Accra flood-routing problem and review related work. | Milestone 2 |
| O2 | Select and validate a small Accra study area with adequate OpenStreetMap coverage. | Milestone 2–3 |
| O3 | Build a synthetic flood scenario generator with hidden ground truth and noisy reports. | Milestone 3 |
| O4 | Implement the distance-only baseline (B0) and the heuristic baseline (B1), with tests. | Milestone 3 |
| O5 | Implement risk-aware A* (P1) and dynamic replanning (P2). | Milestone 4 |
| O6 | Implement unit selection, abstention, and human referral. | Milestone 4 |
| O7 | Evaluate the methods on a frozen test set with confidence intervals, paired tests, and ablations. | Milestone 4 |
| O8 | Document ethics, limitations, reproducibility, and AI use. | Milestone 4 |

Success is defined as delivering a working, reproducible comparison and a clear answer to the research question — **whether or not H1 is supported**. A negative result is a valid outcome.

## 5. Key capabilities

All capabilities below are **planned** unless marked otherwise. No planning capability is implemented yet.

| Capability | Description | Status |
|---|---|---|
| Incident location snapping | Map a simulated distress location to the nearest road-graph node; refer if beyond a threshold. | Planned |
| Report filtering | Use only reports available at decision time; record delay and reliability. | Planned |
| Risk-aware edge costs | Penalise edges using a report-based risk estimate and a risk-aversion weight. | Planned |
| A* route search | Search from each available unit with an admissible straight-line heuristic. | Planned |
| Unit selection | Rank unit-and-route candidates by total cost, with deterministic tie-breaking. | Planned |
| Dynamic replanning | Re-run search from the unit's current position when a new closure affects the route. | Planned |
| Abstention and referral | Decline to recommend when no safe route exists, the location cannot be snapped, or reports conflict. | Planned |
| Human confirmation | Require the dispatcher to confirm, reject, or override before a simulated alert is drafted. | Planned |
| Decision log | Record case ID, seed, inputs, recommendation, human decision, and outcome in JSONL. | Planned |
| Synthetic flood generator | Generate closures and noisy reports with hidden ground truth and recorded seeds. | Planned |
| Evaluation harness | Compute safe-arrival rate, travel time, nodes expanded, replans, abstention, and runtime. | Planned |
| Development scaffold | Python package, dependency lockfile, lint and test configuration. | **Installed** — smoke test and lint pass |
| Documentation set | Proposal, specification, architecture, algorithms, data, testing, README, pitch, checklist, and AI-use log. | **Documented** |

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
    D --> E["Run A* from each<br/>available unit"]
    E --> F{"Finite safe route<br/>below threshold?"}
    F -- "No" --> R
    F -- "Yes" --> G["Rank unit and route"]
    G --> H["Present recommendation<br/>to dispatcher"]
    H --> I{"Dispatcher<br/>confirms?"}
    H -. "new closure report" .-> M
    I -- "No" --> R
    I -- "Yes" --> J["Draft simulated alert"]
    J --> K["Outcome simulator<br/>checks true closures"]
    K --> L["Log decision and outcome"]
    M["New closure report"] --> N{"Affects current route?"}
    N -- "Yes" --> E
    N -- "No" --> L
```

### Decision rules

- **Safe route exists and is below the risk threshold:** recommend the lowest-cost unit-and-route pair.
- **New closure affects the current route:** replan from the unit's current position and present the revised recommendation.
- **No finite-cost route, cost above threshold, unsnappable location, or conflicting reports:** abstain and refer with a reason.
- **Human rejects or overrides:** log the decision; do not send an alert without confirmation.

## 7. System architecture

The architecture separates **hidden ground truth** from the **agent's information**. The synthetic generator produces both a true closure timeline and a stream of noisy reports. The agent sees only the reports. The outcome simulator sees the truth.

```mermaid
flowchart LR
    subgraph Sources["Data sources"]
        OSM["OpenStreetMap extract"]
        Units["Simulated unit positions<br/>and availability"]
        Gen["Synthetic flood generator"]
    end

    subgraph Agent["FloodRoute agent"]
        Parse["Report parser and<br/>location snapping"]
        Risk["Risk estimator"]
        Search["A* search<br/>from each available unit"]
        Select["Unit and route<br/>selection"]
        Abstain{"Abstention<br/>check"}
        Replan["Replanning on<br/>new closure report"]
    end

    subgraph Human["Human in the loop"]
        Dispatch["Simulated dispatch officer"]
    end

    subgraph Verification["Verification and storage"]
        Outcome["Outcome simulator"]
        Log["JSONL decision log"]
    end

    OSM --> Parse
    Units --> Search
    Gen -. "noisy reports only" .-> Parse
    Parse --> Risk
    Risk --> Search
    Search --> Select
    Select --> Abstain
    Abstain -- "safe route" --> Dispatch
    Abstain -- "no safe route" --> Dispatch
    Dispatch -- "confirm or reject" --> Outcome
    Replan --> Search
    Outcome --> Log
    Gen -. "hidden ground truth" .-> Outcome
```

| Layer | Component | Responsibility |
|---|---|---|
| Data sources | OSM extract, station/hospital list, synthetic generator | Provide the graph, unit locations, and simulated closures. |
| Perception and input | Report parser, location snapper, closure-report filter | Validate reports and map locations to the graph. |
| Policy and algorithm | Cost model, A* per unit, unit selection, replanning, abstention | Decide what to recommend. |
| Action and output | Ranked recommendation, drafted simulated alert | Present the decision to the dispatcher. |
| Verification and feedback | Dispatcher confirm/reject, outcome simulator | Check the route against hidden ground truth. |
| Storage and logs | JSONL decision log | Support tracing and error analysis. |

## 8. Search algorithms

The project compares four methods. The design changes one factor at a time so that differences can be attributed to a specific mechanism.

| ID | Method | Risk-aware cost | Heuristic | Replanning | Status |
|---|---|---|---|---|---|
| **B0** | Uniform-cost search on distance | No | None | No | Planned |
| **B1** | A* on distance | No | Straight-line distance divided by maximum speed | No | Planned |
| **P1** | A* with risk-aware cost | Yes | Same | No | Planned |
| **P2** | A* with risk-aware cost and replanning (FloodRoute) | Yes | Same | Yes, on a new closure report | Planned |

- **B0 → B1** isolates the heuristic.
- **B1 → P1** isolates risk-aware costs.
- **P1 → P2** isolates replanning.
- The **headline comparison** is B0 against P2.

### Uniform-cost search

Uniform-cost search (Dijkstra's algorithm for a single start–goal query) expands the lowest accumulated cost first. With non-negative edge costs, the first time the goal is expanded, the path is optimal. It is the baseline because it represents a conventional shortest-path tool and uses no flood-risk information.

### A* search

A* orders the frontier by `f(n) = g(n) + h(n)`. With an admissible heuristic, it is optimal on a fixed graph. The heuristic is straight-line distance divided by the maximum assumed speed. Because risk only increases edge costs, the heuristic remains admissible for the risk-aware cost.

### Risk-aware route planning

The risk-aware edge cost is:

```text
c(e) = t(e) × (1 + λ × r(e))
```

where `t(e)` is travel time, `r(e)` is a report-based risk estimate in `[0, 1]`, and `λ ≥ 0` is a risk-aversion weight tuned on the development set only. A road reported closed costs infinity. The risk value is a **cost penalty**, not a calibrated probability of flooding.

### Dynamic replanning

When a new closure report affects the current route, the agent updates the risk estimates and runs A* again from the unit's current position. It presents a revised recommendation; the dispatcher confirms. D* Lite is an optional extension, not a core requirement.

### Abstention and human referral

The agent abstains and refers when:

- No finite-cost route exists.
- The best route cost exceeds a threshold.
- The incident location cannot be snapped within a set distance.
- Reports conflict.

An abstention includes the reason, the evidence considered, and a recommended human action. No simulated alert is sent without human confirmation.

## 9. Technology stack

The initial stack below is **selected for the development foundation**. The scaffold installs and its smoke test passes; no planning pipeline is runnable yet.

| Layer | Selected technology | Purpose |
|---|---|---|
| Language | Python 3.11+ | Core implementation and experiments |
| Environment | uv and `uv.lock` | Reproducible virtual environment and dependency lock |
| Road-network data | OSMnx | Download, construct, and analyse OpenStreetMap graphs |
| Graph algorithms | NetworkX | Graph representation, traversal, and baselines |
| Geospatial data | GeoPandas and Shapely (via OSMnx) | Geometry handling and spatial operations |
| Tabular data | pandas (via OSMnx) | Scenario tables, metrics, and logs |
| Visualisation | matplotlib or folium (deferred) | Static or interactive maps for the report and demo |
| Testing | pytest | Unit, property, integration, and end-to-end tests |
| Linting and formatting | Ruff | Lint and format checks |
| Interface | Command-line or Jupyter notebook | Demonstration only; no production web or mobile app |
| Logging | JSON Lines | Append-only decision log |
| Version control | Git and GitHub | Source control and collaboration |

No large language model, paid API, or production cloud service is part of the design.

### Development setup

**Prerequisites:** Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). The local development environment was verified on Python 3.13.13.

```bash
# Create .venv and install the locked dependencies
uv sync

# Run the checks
uv run ruff format --check .
uv run ruff check .
uv run pytest
```

`uv.lock` records the resolved versions. The package currently exposes only a version marker; graph loading, search and simulation modules are not implemented.

## 10. Data sources

| Data | Source | Licence | Use | Status |
|---|---|---|---|---|
| Road network | OpenStreetMap extract, driveable roads | ODbL 1.0 | Routing graph | To be downloaded and validated |
| Stations and hospitals | OpenStreetMap points of interest, with documented manual gaps | ODbL 1.0 | Unit start locations | To be checked |
| Travel speeds | Assumed by road class | Project assumption | Edge travel time | To be documented |
| Flood conditions | Synthetic generator | Project-generated | Closures and noisy reports | To be implemented |

**Study area.** A small area within the Open Cities Accra neighbourhoods of Alogboshie, Nima, Akweteman, and Alajo. The final area will be selected after a road-completeness check. The exact OSM download date, node count, and edge count are **not yet available** and must be recorded as data-access evidence.

**OpenStreetMap attribution.** © OpenStreetMap contributors. OpenStreetMap data are available under the [Open Database License (ODbL) 1.0](https://www.openstreetmap.org/copyright). Any shared derived database is intended to be released under the same licence, subject to confirmation of the share-alike interpretation.

## 11. Project boundaries and limitations

**In scope**

- Flood emergencies only.
- A small Accra study area with driveable OpenStreetMap roads.
- Simulated incidents, units, closures, and reports.
- Single-incident, single-unit recommendation.
- Route and unit recommendation, replanning, abstention, and human referral.
- A command-line or notebook demonstration.
- Evaluation on a frozen synthetic test set.

**Out of scope**

- Live operational use or integration with 112, NADMO, or any real dispatch centre.
- Real alerts, messages, or emergency notifications.
- Real-time weather or flood monitoring.
- Hydrodynamic flood modelling.
- All-hazard routing.
- Multi-incident fleet assignment.
- A production web or mobile front end.
- Autonomous dispatch or replacement of responder judgement.
- Personal data, interviews, or human-subject research at Milestone 2; any later feedback will follow approved procedures.
- Large language models or paid APIs in the decision loop.

**Key limitations**

- Synthetic closures are not real flood events. The generator is a stress-testing tool, not a hydrological model.
- OpenStreetMap coverage and positional accuracy vary. The graph does not capture narrow passages or temporary obstructions fully.
- Assumed travel speeds are not measured traffic data.
- The study area is small, so results are not generalisable to all of Accra.
- Safe arrival is a proxy for operational safety, not a guarantee.
- The project makes no claim about current dispatch practice.
- The prototype is not production-ready and must not be used operationally.

## 12. Repository structure

The documentation and a minimal Python scaffold exist today. The scaffold contains a package marker, a smoke test and tool configuration only; no planning logic is present.

```text
FloodRoute/
├── README.md
├── ai_use_log.md
├── .gitignore
├── pyproject.toml               # package, Ruff and pytest configuration
├── uv.lock                      # resolved dependency lock
├── docs/
│   ├── PROJECT_SPECIFICATION.md
│   ├── ARCHITECTURE.md
│   ├── ALGORITHMS.md
│   ├── DATA_AND_SIMULATION.md
│   ├── TESTING_AND_EVALUATION.md
│   ├── DCIT313_Milestone_2_Proposal.md
│   ├── FloodRoute_Project_Pitch.md
│   └── MILESTONE_2_SUBMISSION_CHECKLIST.md
├── src/floodroute/
│   ├── __init__.py              # package version marker
│   ├── graph/                   # planned: OSM loading and preprocessing
│   ├── search/                  # planned: UCS, A*, replanning
│   ├── risk/                    # planned: report filtering and risk estimation
│   ├── simulation/              # planned: scenario generator and outcome simulator
│   └── cli/                     # planned: command-line demo
├── tests/
│   └── test_smoke.py            # environment import smoke test
├── data/                        # planned; raw-data handling to be decided
├── notebooks/                   # planned
└── scripts/                     # planned; data-access evidence scripts
```

## 13. Development roadmap

| Period | Deliverable |
|---|---|
| Thursday, 26 November 2026 | Milestone 2: proposal, repository, evidence of data access |
| 27 November – 3 December 2026 | Final OSM area; generator v1; uniform-cost search and A* implemented; first unit tests |
| 4 – 10 December 2026 | Development and test cases generated and frozen; B0 and B1 runs; datasheet draft; leakage checks |
| By Thursday, 17 December 2026 | Milestone 3: baseline code, datasheet, frozen case list, first results, at least five logged failures |
| 18 December 2026 – 1 January 2027 | P1 and P2, ablations, abstention logic |
| By Friday, 8 January 2027 | Milestone 4: working prototype, demo recording, at least five passing tests, feedback log, safety and abstention demo (no in-person session on 7 January) |
| 9 – 13 January 2027 | Report, system card, datasheet, contribution and AI-use log, viva rehearsal |
| 14 – 15 January 2027 | Final demonstration and individual viva |

**Schedule note (8 December 2026).** Documentation and repository setup are complete. Data acquisition, the generator and B0/B1 were planned for 27 November – 3 December and are now the first backlog items. The team should revise the internal sprint dates at its next meeting; the course milestone dates remain 17 December 2026, 8 January 2027 and 14–15 January 2027.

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

### Evaluation design

- **Test set:** 200 cases (40 incident locations × 5 flood scenarios).
- **Development set:** 100 cases with different seeds, used for tuning.
- **Frozen test set:** case IDs and seeds recorded before the final runs.
- **Primary comparison:** P2 against B0, paired across cases.
- **Ablation chain:** B0 → B1 → P1 → P2.
- **Sensitivity:** assumed speeds ±20%; several report-noise levels; risk-weight sensitivity.

### Metrics

| Metric | Definition | Role |
|---|---|---|
| Safe-arrival rate | Proportion of cases where the route reaches the incident without entering a truly closed road. | Primary |
| Mean travel time of safe arrivals | Average travel time among safe arrivals. | Secondary |
| Nodes expanded | Number of graph nodes expanded by the search. | Secondary |
| Replans per trip | Number of replans triggered during a trip. | Secondary |
| Abstention rate | Proportion of all cases in which the agent abstains. | Secondary |
| Correct-abstention rate | Among cases with no passable route, the proportion in which the agent abstains. | Secondary |
| Runtime | Wall-clock time per case. | Secondary |

### Statistical analysis

The plan is to report means with 95% bootstrap confidence intervals, use a paired test for the primary binary outcome (McNemar's test as the proposed default), use Wilcoxon signed-rank tests for continuous secondary metrics where appropriate, report effect sizes, and apply a Holm–Bonferroni correction to the secondary metric family. The significance level is 0.05. No results are available yet.

### Automated tests

The plan includes at least the following tests:

1. The graph loads with the expected node and edge counts.
2. Uniform-cost search and A* return equal cost on a static graph.
3. A* expands no more nodes than uniform-cost search with an admissible heuristic.
4. A closed road never appears in a route.
5. No passable route produces abstention.
6. A location outside the map produces referral.
7. The same seed gives identical results.

Additional planned tests cover non-negative costs, heuristic admissibility and consistency, replanning triggers, deterministic unit selection, log schema, graph validation, and a performance smoke test. Only the environment import smoke test exists today; no domain test has been implemented.

### Test classes

- **Normal:** clear incident, passable route.
- **Ambiguous:** noisy location, conflicting reports.
- **Failure:** all routes blocked, location outside the map, likely false report.

## 16. Research references

All references were supplied in the team brief. The team must verify each against its original source before submission.

Balstrøm, T., Hasholt, B., Allotey, A. N. M., & Gyekye, P. M. (2024). The identification of flood-prone areas in Accra, Ghana using a hydrological screening method. *GeoHazards, 5*(3), 755–779. https://doi.org/10.3390/geohazards5030038

Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems, 65*, 126–139.

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271.

Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics, 4*(2), 100–107.

Koenig, S., & Likhachev, M. (2002). D* Lite. In *Proceedings of the 18th National Conference on Artificial Intelligence (AAAI-02)* (pp. 476–483). AAAI Press.

Kofie, R. Y., Allotey, A. N.-M., Møller-Jensen, L., & Yiran, G. A. B. (2024). A geospatial perspective of flood risk hotspots, transport networks and emergency response services in Accra, Ghana. *Danish Journal of Geography*. https://doi.org/10.1080/00167223.2024.2354352

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.

Yiran, G. A. B., Oteng Ababio, M., Allotey, A. N. M., Kofie, R. Y., & Møller-Jensen, L. (2024). Spatial analysis of exposure of roads to flooding and its implications for mobility in urban/peri-urban Accra. *ISPRS International Journal of Geo-Information, 13*(4), 111. https://doi.org/10.3390/ijgi13040111

## 17. AI-use declaration

The team brief records that brainstorming, structuring, and drafting of the proposal were assisted by Claude (Anthropic). This Markdown edition of the documentation was prepared with OpenCode using a DeepSeek model for restructuring, consistency checking, link checking, and quality assurance. The tool worked from the team's supplied brief; it did not generate experimental results, invent citations, or implement the planner.

On 8 December 2026, the same tooling assisted with the implementation specification, architecture, algorithm, data and testing documents, the GitHub issue backlog, and a minimal Python scaffold. It did not implement search, simulation or evaluation logic, and it did not generate results.

The team remains responsible for every claim, citation, and placeholder. Every reference must be checked against its original source, and the final AI-use declaration must match the course policy. See [ai_use_log.md](ai_use_log.md) for details.

## 18. Current development status

| Area | Status |
|---|---|
| Milestone 2 documentation | **Complete draft** — proposal, specification, architecture, algorithms, data, testing, README, pitch, checklist and AI-use log; team review pending |
| Repository | **Public GitHub repository** at <https://github.com/NANAOBENG1234/FloodRoute>; `docs/milestone-2` is pushed and is the default branch |
| Development branch | `chore/development-foundation` is local only; not pushed |
| Development environment | **Initialized** — `uv` environment, `uv.lock`, Ruff and pytest smoke test verified |
| GitHub issue backlog | **Created** — 23 unassigned issues across four milestones ([Issues](https://github.com/NANAOBENG1234/FloodRoute/issues)) |
| Search algorithms (B0, B1, P1, P2) | **Not implemented** |
| Flood scenario generator | **Not implemented** |
| Outcome simulator | **Not implemented** |
| Unit selection and abstention | **Not implemented** |
| Application or demo | **Not implemented** |
| OSM data access evidence | **Outstanding** — screenshot/output, download date, node/edge counts required |
| Final study area | **Outstanding** — four candidates, none selected |
| Ethics confirmation | **Outstanding** — lecturer confirmation required |
| Citation verification | **Outstanding** — every reference must be checked |
| Experimental results | **None** |
| Team ID | **Placeholder** — `G## (insert team number)` |
| Repository visibility | **Public** (observed 8 December 2026); confirm this is intended because the documents contain student names and IDs |
| Code licence | **Not chosen** |

### What exists today

- The Milestone 2 proposal and design report.
- The implementation specification, architecture, algorithm, data and testing documents.
- This README, the project pitch, the submission checklist and the AI-use log.
- A minimal Python package scaffold with a dependency lock, lint configuration and one smoke test.
- A local Git repository and a public GitHub remote with the documentation branch pushed.
- An unassigned GitHub issue backlog in four milestones.

### What does not exist yet

- Any graph loader, search algorithm, flood generator, evaluation harness or domain test.
- Any experimental result.
- Any data-access screenshot or OSM graph statistics.
- Any ethics confirmation or lecturer approval.
- Any release or deployment.

**Submission readiness:** not yet verified. The documentation is drafted, but the outstanding evidence and confirmations listed in the [submission checklist](docs/MILESTONE_2_SUBMISSION_CHECKLIST.md) must be completed first.

## Contributing

FloodRoute is a five-member course project. The proposed roles in [§14](#14-team-members-and-responsibilities) are not yet confirmed, and GitHub issues are deliberately left unassigned.

**Workflow**

1. Choose work from the unassigned GitHub issue backlog at a team meeting and record the decision in the team log. Self-selection is not a GitHub assignment.
2. Create a short-lived branch from the current development branch, for example `feat/graph-loader` or `docs/testing-update`.
3. Keep one logical change per commit and use a conventional commit message (`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`).
4. Open a pull request for review when the change is ready. Another member reviews it before merge.
5. Do not merge a pull request with failing tests, unresolved review comments or known leakage risks.
6. Update the relevant document when a design decision changes. Do not fork a convention silently.
7. Record AI assistance in [`ai_use_log.md`](ai_use_log.md) when it materially contributes to code, analysis or documentation.

**Quality checks:**

```bash
uv sync
uv run ruff format --check .
uv run ruff check .
uv run pytest
```

**Safety rules for contributors**

- Never commit secrets, credentials, personal data or real emergency information.
- Never send a real alert or contact an emergency service.
- Never let the agent read the generator's hidden ground truth.
- Never tune on the frozen test set.
- Label simulated outputs as simulated.

## Licence and attribution

- **OpenStreetMap data:** © OpenStreetMap contributors, licensed under the [Open Database License (ODbL) 1.0](https://www.openstreetmap.org/copyright). Any shared derived database is intended to be released under the same licence, subject to confirmation.
- **Project code:** licence to be confirmed by the team. No licence file has been added yet.
- **Synthetic scenarios and documentation:** project-generated; cite the project if reused.

## Contact

This is a course project. Repository: <https://github.com/NANAOBENG1234/FloodRoute>. The team ID and formal contact details will be added when confirmed.
