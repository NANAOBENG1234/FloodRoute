# FloodRoute — System Architecture

**Status:** Proposed architecture. Only a minimal Python package scaffold exists; no planning, simulation or evaluation component is implemented.  
**Last updated:** 8 December 2026  
**Related:** [Project Specification](PROJECT_SPECIFICATION.md) · [Algorithms](ALGORITHMS.md) · [Data and Simulation](DATA_AND_SIMULATION.md) · [Testing and Evaluation](TESTING_AND_EVALUATION.md) · [Proposal §11](DCIT313_Milestone_2_Proposal.md#11-system-architecture-and-component-descriptions)

---

## 1. Architectural goals

1. **Human authority.** The agent recommends; a simulated dispatcher confirms, rejects or overrides before any simulated alert is drafted.
2. **Ground-truth isolation.** The agent sees reports, never the generator's true closure timeline. The outcome simulator sees both the route and the truth.
3. **Reproducibility.** Given the same graph, inputs, configuration and seed, a run must produce the same result.
4. **Testability.** Component boundaries are explicit so that parsers, risk estimates, routes and logs can be tested independently.
5. **Simplicity.** A small local command-line or notebook prototype, not a distributed system or production web application.
6. **No learning in the decision loop.** The agent uses documented graph search, not a trained model or a large language model.
7. **Explicit uncertainty.** Risk is a cost penalty, not a calibrated probability of flooding.

## 2. System context

```mermaid
flowchart LR
    Dispatcher["Simulated dispatch officer"]
    Incident["Simulated distress report"]
    OSM["OpenStreetMap road extract"]
    Generator["Synthetic flood generator"]
    Agent["FloodRoute agent"]
    Outcome["Outcome simulator"]
    Log["JSONL decision log"]

    Incident --> Agent
    OSM --> Agent
    Generator -- "noisy closure reports only" --> Agent
    Agent -- "recommendation or referral" --> Dispatcher
    Dispatcher -- "confirm, reject or override" --> Agent
    Agent -- "confirmed route and decision" --> Outcome
    Generator -- "hidden ground truth" --> Outcome
    Outcome -- "safe arrival and travel time" --> Log
    Agent -- "recommendation and human decision" --> Log
```

The decisive boundary is between the two generator outputs. The agent receives only the noisy report stream. The outcome simulator receives the true closure timeline and is the only component allowed to judge safe arrival.

## 3. Component architecture

```mermaid
flowchart TB
    subgraph Inputs["Inputs"]
        Graph["Road graph"]
        Reports["Closure reports"]
        Units["Unit state"]
        Distress["Distress report"]
    end

    subgraph Core["Planning core"]
        Parse["Report parser and<br/>location snapper"]
        Risk["Risk estimator"]
        Cost["Cost model"]
        Search["Search engine<br/>B0, B1, P1, P2"]
        Select["Unit and route selector"]
        Replan["Replanner"]
        Abstain{"Abstention rule"}
    end

    subgraph Oversight["Output and human oversight"]
        Recommend["Recommendation and rationale"]
        Human["Simulated dispatcher"]
        Alert["Draft simulated alert"]
        Log["Decision log"]
    end

    subgraph Evaluation["Evaluation"]
        Truth["Hidden ground truth"]
        Outcome["Outcome simulator"]
        Metrics["Metrics and analysis"]
    end

    Distress --> Parse
    Graph --> Parse
    Graph --> Search
    Reports --> Risk
    Risk --> Cost
    Cost --> Search
    Units --> Select
    Search --> Select
    Select --> Abstain
    Abstain -- "safe route" --> Recommend
    Abstain -- "no safe route" --> Recommend
    Recommend --> Human
    Human -- "confirm" --> Alert
    Human -- "reject or override" --> Select
    Alert --> Outcome
    Truth --> Outcome
    Outcome --> Log
    Outcome --> Metrics
    Recommend --> Log
    Reports --> Replan
    Replan --> Search
```

## 4. Component responsibilities

| Component | Responsibility | Inputs | Outputs | Failure handling | Status |
|---|---|---|---|---|---|
| OSM graph loader | Load, project and validate the driveable-road graph; record statistics. | OSM extract; configuration | Directed graph with edge length, class and travel time | Fail fast on invalid data; report counts and gaps | Not started |
| Facility and unit loader | Attach responder bases, hospitals and simulated units to graph nodes. | OSM points of interest; documented manual additions; unit configuration | Unit start nodes and availability | Document gaps as assumptions | Not started |
| Scenario generator | Generate true closures, reopening times and noisy reports from a recorded seed. | Graph; rainfall intensity; parameters; seed | Hidden ground truth; agent-visible reports | Version and seed every scenario; validate invariants | Not started |
| Report parser | Validate and normalise simulated distress and closure reports. | Raw report objects | Structured reports | Reject malformed input with a reason | Not started |
| Location snapper | Map an incident coordinate to the nearest graph node. | Coordinate; graph; snap threshold | Node or referral | Refer if beyond threshold | Not started |
| Risk estimator | Convert available reports into an edge-risk value in `[0, 1]`. | Reports; decision time; reliability mapping | Edge risk | Abstain on unresolved conflict | Not started |
| Cost model | Compute travel time and risk-aware edge cost; treat reported closures as infinite cost. | Graph; risk estimates; speed assumptions; `λ` | Edge costs | Reject negative or invalid costs | Not started |
| Search engine | Run B0, B1, P1 or P2 from a start node to the incident node. | Graph; costs; heuristic; start; goal | Route, cost and nodes expanded | Return no path when none exists | Not started |
| Unit selector | Rank feasible unit-and-route candidates deterministically. | Candidate routes; unit state | Ranked recommendation | Abstain if no unit is available | Not started |
| Replanner | React to a relevant new closure report and re-run search from the current position. | Trigger report; current position; goal; updated risk | Revised route or referral | Keep the old route if still valid | Not started |
| Abstention rule | Apply the abstain-or-refer conditions and construct the referral. | Route cost; snap result; report conflict | Recommendation or referral with reason | Always explain the decision | Not started |
| Dispatcher interface | Present the recommendation and capture confirm, reject or override. | Recommendation | Human decision | No alert without confirmation | Not started |
| Outcome simulator | Check the confirmed route against hidden truth and compute safe arrival and travel time. | Route; true closures | Outcome record | Never feed truth back to the agent | Not started |
| Decision log | Append a structured record of inputs, decisions, replans and outcomes. | All components | JSONL record | Append-only; schema validated | Not started |
| Evaluation harness | Run cases, freeze seeds and compute metrics and paired analysis. | Case set; method configuration; outcomes | Metrics and result tables | Abort on leakage or missing data | Not started |

## 5. Data boundary and trust zones

| Zone | Contains | Trust level | Allowed consumers |
|---|---|---|---|
| Simulation zone | Generator parameters; true closure and reopening timeline; seeds | Trusted for evaluation only | Scenario generator; outcome simulator |
| Agent zone | Static graph; distress report; closure reports available at decision time; unit state | Reports are untrusted and may be late or false | Agent components |
| Evaluation zone | Confirmed route; outcome; per-case metrics | Trusted | Evaluation harness; decision log |

Enforcement points:

1. The generator exposes two separate interfaces: `reports_for_agent(...)` and `ground_truth_for_evaluation(...)`.
2. The agent input object contains no ground-truth field; a test asserts this.
3. The outcome simulator is the only component that reads the truth timeline.
4. The generator seed and parameters are not included in agent inputs.
5. Evaluation logs and agent logs are separate; the agent cannot read evaluation logs.
6. Code review checks the boundary whenever a component interface changes.

The leakage threat model and controls are detailed in [Proposal §23](DCIT313_Milestone_2_Proposal.md#23-data-leakage-prevention).

## 6. Planned interfaces

Names are proposed and may change during implementation. Types are indicative, not final.

| Interface | Direction | Responsibility | Key fields |
|---|---|---|---|
| `RoadGraph` | Loader → all | Immutable graph plus edge attributes and spatial index | Nodes, directed edges, length, class, travel time, geometry |
| `DistressReport` | Input → agent | Simulated incident | Location, severity, report time |
| `ClosureReport` | Generator → agent | Noisy road status | Edge ID, status, report time, stated reliability |
| `RiskEstimator` | Reports → cost | Edge risk in `[0, 1]` | `risk(edge, decision_time)` |
| `CostModel` | Graph + risk → search | Edge cost | `cost(edge)`; infinite for reported closure |
| `Router` | Search engine | One method, one start–goal query | `route(start, goal) -> RouteResult` |
| `UnitSelector` | Routes + units → recommendation | Ranked recommendation | `select(candidates) -> Recommendation` |
| `Recommendation` | Agent → dispatcher | Explainable output | Unit, route, cost, risk summary, rationale, abstention reason |
| `Scenario` | Generator → simulator | One seeded case | Scenario ID, seed, intensity, report stream, truth reference |
| `Outcome` | Simulator → evaluation | Case result | Safe arrival, travel time, replans, nodes expanded |
| `DecisionLog` | All → storage | Append-only record | Case ID, seed, inputs, recommendation, human decision, outcome |

The implementation should prefer small, typed data objects and pure functions where practical. The graph and configuration are read-only during a case.

## 7. Recommendation sequence

```mermaid
sequenceDiagram
    actor D as Simulated dispatcher
    participant A as FloodRoute agent
    participant G as Road graph
    participant R as Risk estimator
    participant S as Search engine
    participant O as Outcome simulator
    participant L as Decision log

    D->>A: Distress report
    A->>G: Snap incident location
    G-->>A: Incident node
    A->>R: Closure reports available now
    R-->>A: Edge risk estimates
    A->>S: Search from each available unit
    S-->>A: Candidate routes and costs
    alt Safe route below threshold
        A->>D: Recommend unit and route with rationale
        D->>A: Confirm, reject or override
        A->>O: Confirmed route
        O-->>A: Safe-arrival result
        A->>L: Log decision and outcome
    else No safe route or conflicting reports
        A->>D: Abstain and refer with reason
        A->>L: Log referral
    end
```

## 8. Replanning sequence

```mermaid
sequenceDiagram
    participant E as Simulated environment
    participant A as FloodRoute agent
    participant S as Search engine
    participant D as Simulated dispatcher
    participant L as Decision log

    E->>A: New closure report
    A->>A: Update risk estimates
    alt Report affects the current route
        A->>S: Replan from current position
        S-->>A: Revised route or no path
        A->>D: Present revised recommendation or referral
        D->>A: Confirm or reject
        A->>L: Log trigger, old route, new route and decision
    else Report does not affect the route
        A->>L: Log the report and the no-change decision
    end
```

## 9. Deployment and operation

| Aspect | Decision |
|---|---|
| Runtime | Local Python command-line tool or notebook; no server required |
| Data | A cached graph file plus generated scenario files; sizes to be decided |
| Persistence | Append-only JSON Lines decision log; evaluation results as CSV or JSON |
| Configuration | Versioned configuration file with speeds, `λ`, thresholds and seeds |
| Reproducibility | Record code version, graph version, generator version, seed and parameters per run |
| Safety | All outputs labelled simulated and non-authoritative |
| Monitoring | None; this is not an operational service |

## 10. Technology posture

The initial environment is a Python package managed with `uv`:

| Layer | Selected for initial development | Notes |
|---|---|---|
| Language | Python 3.11+ | Local development on Python 3.13 |
| Environment and lockfile | `uv` and `uv.lock` | Reproducible installs |
| Graph representation and algorithms | NetworkX | Graph loading, traversal and baseline support |
| OpenStreetMap access | OSMnx | Download, project and analyse the street network |
| Testing | pytest | Unit, integration and regression tests |
| Linting and formatting | Ruff | Fast lint and format checks |
| Visualisation and notebooks | Not yet installed | Added only when the demonstration issue begins |

No web framework, database, large language model or paid API is part of the architecture. Dependency versions are resolved in `uv.lock`.

## 11. Security, privacy and safety

- No secrets, credentials or personal data are stored in the repository.
- Incident locations, units, reports and alerts are synthetic.
- The project does not contact emergency services or send real messages.
- OpenStreetMap data are attributed and used under the ODbL.
- The agent cannot read the hidden ground truth or the outcome simulator's result during a decision.
- Repository visibility is a governance decision; the documents contain team names and student IDs. The repository was observed as public on 8 December 2026 and that visibility should be confirmed by the owner.

## 12. Open architecture decisions

| Decision | Options | Current position |
|---|---|---|
| Replanning strategy | Full replanning from current position vs D* Lite | Full replanning for the core method; D* Lite optional |
| Risk estimator | Recency-weighted noisy-OR vs alternative bounded rule | Properties fixed; exact formula to be implemented and documented |
| Report reopening | Time decay only vs explicit reopening evidence | To be decided and documented in the datasheet |
| Unit model | Homogeneous units vs capability filtering | Homogeneous units for the core experiment |
| Interface style | Dataclasses vs typed dictionaries | To be decided during implementation |
| Log format | JSONL vs CSV | JSONL for decisions; tabular formats for aggregate results |
| Graph caching | Commit cached graph vs download script only | Decide after measuring file size and licence obligations |
| Demonstration | CLI vs notebook vs both | CLI for reproducible runs; notebook for presentation if time permits |

## 13. Status

| Area | Status |
|---|---|
| Architecture documentation | Complete as a draft |
| Package scaffold | Environmental only; no planning components |
| Graph loading | Not started |
| Search engine | Not started |
| Risk estimation | Not started |
| Simulation and outcome | Not started |
| Evaluation harness | Not started |
| Human workflow | Not started |

Implementation is tracked in the unassigned GitHub issue backlog. This document must be updated if an architectural decision changes.
