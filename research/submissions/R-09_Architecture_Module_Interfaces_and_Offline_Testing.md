# R-09 — Software Architecture, Module Interfaces and Offline Testing Strategy

**GitHub issue:** [#35](https://github.com/NANAOBENG1234/FloodRoute/issues/35)  
**Proposed primary researcher:** Henry Jagoi — Software/Testing Lead  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — research specification only; no DR-09 architecture decision is approved

> **Scope boundary:** This report proposes architecture and test controls only. It creates no source code, branch, pull request, API, backend, database, cloud service or frontend. Existing files were inspected at the current branch head; no tests were run for this report.

## 1. Executive summary

FloodRoute should remain a **small, local, in-process Python application** with explicit domain boundaries and no service architecture. The current repository uses Python 3.12+, uv, NetworkX, OSMnx, pytest and Ruff. The only implementation code currently present is the package version marker and one import smoke test; the planner, simulator, graph loader, risk model, dispatch workflow and evaluation harness do not exist.

The recommended structure is a feature-oriented modular monolith under the source package, with small typed data objects, pure calculation functions where practical, local file adapters, and a single CLI orchestration entry point. Use standard-library dataclasses, enums, typing, pathlib and logging before adding a validation framework or database. OSMnx must not download data during normal execution; the graph loader should consume an approved local extract or deterministic test fixture.

Offline enforcement must be layered: static source checks, tests that block network sockets, explicit prohibition of OSMnx download helpers in runtime paths, local-only fixtures, dependency review and a no-network execution environment when available.

## 2. Verified current repository state

At the inspected branch:
- Python requirement in pyproject.toml is 3.12 or newer.
- Runtime dependencies listed are NetworkX and OSMnx.
- Development dependencies listed are pytest and Ruff.
- The current source package contains only the version marker.
- Current tests contain only a package-import smoke test.
- Existing docs describe a CLI or notebook prototype, JSONL logs and no API/backend/database/cloud.
- No planner, simulator, evaluation code, shared domain models or offline enforcement tests are implemented.

The uv.lock file exists at the inspected branch; its synchronization against pyproject.toml was not independently verified for this research review. No dependency is added by this report.

## 3. Architectural principles

1. **Small local application:** one Python process; no distributed services.
2. **Human authority:** recommendations require simulated dispatcher confirmation/rejection/override before a local simulated alert draft.
3. **Truth isolation:** planner consumes observations; outcome evaluator alone consumes hidden truth.
4. **Offline by design:** no network access or live service dependency in runtime paths.
5. **Determinism:** stable ordering, explicit configuration, versioned seeds and reproducible local fixtures.
6. **Typed boundaries:** modules exchange documented data models, not unstructured dictionaries everywhere.
7. **Fail visibly:** validation errors and abstention reasons are structured; no silent repair of critical data.
8. **Minimal dependencies:** use the current stack unless a concrete requirement justifies an addition.

## 4. Module-organization alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| Feature-oriented packages | Aligns with FloodRoute domains and workstreams | Shared types need careful ownership | **Recommended** |
| Layer-oriented packages (domain/services/adapters) | Clear separation of policy and infrastructure | Can obscure feature ownership in a small student project | Viable alternative |
| Single large module | Low initial setup | High coupling and poor test isolation | Reject |
| Many microservices | Independent deployment | Adds network, serialization and operations complexity | Out of scope |

### 4.1 Proposed module tree

~~~text
src/floodroute/
    __init__.py
    domain/
        models.py
        enums.py
        errors.py
    config/
        load.py
        schema.py
    graph/
        load_local.py
        validate.py
        positions.py
    simulation/
        generator.py
        timeline.py
        truth.py
        observations.py
    reports/
        parse.py
        availability.py
    risk/
        evidence.py
        estimator.py
        conflicts.py
    planning/
        costs.py
        ucs.py
        astar.py
        route_result.py
    dispatch/
        eligibility.py
        selector.py
        replanner.py
        abstention.py
        human_review.py
    evaluation/
        outcome.py
        metrics.py
        runner.py
        analysis.py
    persistence/
        jsonl.py
        manifests.py
    cli.py

tests/
    unit/
    integration/
    end_to_end/
    fixtures/
~~~

This is a proposed tree, not an existing repository structure. Do not create all packages before their implementation issue is ready. Keep the first vertical slice minimal.

## 5. Module responsibilities and ownership interfaces

| Module | Responsibility | Inputs | Outputs | Dependency |
|---|---|---|---|---|
| domain | Shared immutable types and enums | Validated values | Typed records | R-04 to R-08 |
| config | Load and validate local versioned config | TOML/JSON file | Config object | Approved parameters |
| graph | Load local graph and validate IDs/attributes | Local graph file or fixture | Directed graph adapter | R-03/R-04 |
| simulation | Generate incidents, units, truth events and reports | Graph, seed, config | Truth and observation streams | R-06 |
| reports | Validate report schema and availability | Report events, decision time | Current observation set | R-06/R-07 |
| risk | Preserve evidence, resolve state and calculate penalty | Available reports | Evidence state/risk result | R-07 |
| planning | UCS/A*, cost model and route reconstruction | Graph, objective, costs | Route result | R-05 |
| dispatch | Eligibility, ranking, replanning, abstention and human workflow | Routes, units, reports | Recommendation/decision | R-08 |
| evaluation | Hidden-truth outcome, metrics and paired run harness | Route outputs and truth | Per-case results | R-10 |
| persistence | Append-only JSONL and manifests | Versioned events | Local records | R-06 to R-10 |
| CLI | Orchestrate the local vertical slice | Config and case input | Human-readable result | R-08/R-11 |

No module should import the high-level CLI module. Keep dependencies directed toward domain types and lower-level services to avoid circular imports.

**Proposed workstream ownership (not a live GitHub assignment):** graph loading and synthetic generation — Data/Evaluation Lead; report evidence and risk — Research/Reporting Lead with the Data/Evaluation Lead supplying report-generation interfaces; search and dispatch — Agent/System Lead; shared domain models, integration, offline controls and automated tests — Software/Testing Lead; experiment protocol and analysis — Research/Reporting Lead; end-to-end acceptance and submission evidence — Group Leader coordinating the team. Confirm these interfaces with the team before implementation; this mapping does not change issue assignees.

## 6. Shared data models and boundaries

Use frozen dataclasses or similarly typed standard-library records as the initial option. Avoid a third-party validation package until a demonstrated requirement exists.

| Model | Minimum fields | Invariants |
|---|---|---|
| GraphEdgeRef | source node, target node, edge key | Preserves directed multigraph identity |
| Incident | ID, type, graph position, creation time | One valid case identifier; explicit location status |
| ResponderUnit | ID, position, availability, capability reference if approved | No hidden truth or real personal data |
| ClosureReport | ID, edge ref, status, event time, availability time, source ID | Availability cannot precede creation; schema versioned |
| EdgeEvidence | edge ref, evidence state, contributing report IDs | Preserves conflict and provenance |
| RouteResult | status, ordered edge refs, objective, cost, metrics | Cost units explicit; no path distinct from error |
| Recommendation | version, unit, route, rationale, evidence summary | Immutable once presented |
| HumanDecision | recommendation version, action, reason, timestamp | Confirm/reject/override distinct |
| ScenarioManifest | case ID, seed, generator/config/graph digests | Not passed to agent |
| Outcome | truth-evaluator result, safe-arrival flag, travel time | Evaluator-only data |
| LogEvent | schema version, event ID, case ID, time, event type, payload | Append-only and validated |

The truth/observation boundary must be structural. The planner input type must not contain the seed, generator parameters, truth timeline, future reports or outcome result. Keep evaluation records separate from agent-visible logs.

## 7. Key interface contracts

~~~text
load_graph(local_path, graph_config) -> GraphLoadResult
validate_graph(graph) -> ValidationReport
generate_scenario(graph, seed, config) -> ScenarioBundle
    ScenarioBundle exposes separate truth and agent-observation interfaces.
reports_available_at(observations, decision_time) -> ReportSet
estimate_edge_evidence(edge_ref, reports, decision_time) -> EdgeEvidence
route(graph, start, goal, objective, cost_policy) -> RouteResult
select_unit(units, route_results, objective) -> RecommendationOrAbstention
replan(recommendation, report_event, current_position) -> ReplanResult
record_human_decision(recommendation_version, action, reason) -> DecisionEvent
evaluate_outcome(route, truth, movement_timeline) -> Outcome
append_event(log_path, log_event) -> WriteResult
run_case(case_manifest, method_config) -> CaseResult
~~~

Names are illustrative contracts. R-05 to R-08 must settle the exact objective, risk and position semantics before these become implementation APIs. Each function should validate inputs at its boundary and return a documented result/error.

## 8. Configuration and error handling

Use a local versioned TOML configuration as the preferred first option because Python 3.12 includes tomllib for reading TOML. JSON is also viable. Avoid Python constants scattered across modules and avoid a new config dependency.

Configuration should separate graph/CRS and local data paths; generator version and parameters; search objective and numeric policy; risk and report policy; dispatch thresholds and tie-breaks; evaluation seed lists and analysis settings; and output/log paths.

Every required parameter must be present, typed, finite and within its documented domain. Do not invent defaults for unresolved thresholds, speeds, risk weights or sample sizes. Missing required values should fail validation before a run.

Use explicit domain exceptions for unrecoverable failures and structured result objects for expected outcomes such as no path, abstention or invalid scenario. Error messages should be deterministic and include a stable reason code. Do not silently prune graph components, discard reports or repair invalid coordinates.

## 9. JSONL logging and reproducibility

Use append-only JSON Lines for event records. Each line is one complete JSON object with schema version; event ID and case ID; simulation timestamp and event type; code version/commit; graph and configuration digests; generator version and seed reference where appropriate; recommendation/route version; human action and reason; and evaluation outcome only in a separate evaluator record.

Never put hidden truth into the agent's readable log. Do not store real personal data, credentials or secrets. Validate each record against a schema and preserve original recommendation versions. A correction is a new event, not an overwrite.

## 10. Offline-enforcement strategy

No single control proves that a Python program is offline. Use layered checks:

1. **Runtime boundary:** normal CLI paths load only local graph/scenario/config files. Do not call OSMnx download/acquisition functions.
2. **Static source scan:** search imports and call sites for requests, httpx, urllib network functions, socket clients, geocoding, Overpass and OSMnx download helpers. Flag new uses for review.
3. **Network-blocking tests:** block socket creation, connection and DNS resolution during core tests. Pytest monkeypatch can replace functions and environment values; pytest-socket is an optional plugin that disables socket calls globally. Its addition requires approval because it changes dependencies.
4. **Offline fixture tests:** all unit/integration tests use small local graph fixtures; no test downloads data.
5. **Dependency review:** inspect dependency tree and lockfile; no new networking client without a documented need and approval.
6. **Environment control:** where supported, run CI/test commands in a no-network container or operating-system sandbox. This is stronger than relying only on mocks.
7. **Manual review:** verify that the CLI and import path do not trigger downloads.

Limitations: monkeypatching selected functions can miss native extensions or unpatched code paths; static scans can produce false positives/negatives; an offline flag is not a security sandbox. Combine controls and document their coverage.

## 11. Unit, integration and end-to-end test plan

| Level | Examples | Pass condition |
|---|---|---|
| Unit | report validation, seed derivation, edge costs, heuristic, tie-breaks, state transitions | Exact expected outputs and reason codes |
| Property | graph identity, non-negative costs, deterministic ordering, truth isolation | Invariants hold over generated small fixtures |
| Integration | graph + generator + report filter + risk + planner | One deterministic case produces expected recommendation |
| Integration | human decision + JSONL + outcome evaluator | Correct state/log separation |
| Offline | socket/DNS/network and forbidden-download checks | Attempted external access fails |
| End-to-end | load local graph, create incident/unit/closure report, route, recommend, dispatcher action, outcome log | Complete local workflow is reproducible |
| Regression | saved fixtures and canonical output digests | Unintended output changes are detected |

Do not make test success dependent on downloading OSM data. Add tests when corresponding implementation modules exist; do not claim they already pass.

## 12. CLI versus notebook and integration workflow

**Recommendation:** CLI-first orchestration for repeatability and scripted acceptance tests. A notebook may later present the same orchestration results, but it must not duplicate decision logic. No web/mobile frontend or backend is required.

Integration controls (planning only): one issue-sized branch per implementation task; pull requests target the agreed integration branch; require tests/lint and review of shared interfaces; avoid parallel edits to the same domain model without coordination; record interface changes and dependent issue updates. No branch, PR or GitHub issue action is performed by this report.

## 13. Dependencies, risks and recommendations

| Risk | Mitigation |
|---|---|
| R-05/R-07 objective and risk conflicts | Keep interfaces explicit and config-validated; do not bake unresolved formula into multiple modules |
| R-06 truth leakage | Separate types, modules, logs and tests |
| OSMnx downloads during runtime | Local-only loader and blocked network tests |
| Over-engineering | CLI-first modular monolith; no API/database/cloud |
| Shared schema churn | Domain model review and compatibility/version fields |
| Unreproducible logs | Stable event IDs, manifest digests, deterministic ordering |
| Inconsistent member environments | Python 3.12+, uv lockfile verification and documented commands |

## 14. Recommended decision and unresolved questions

**Recommendation:** adopt the proposed feature-oriented modular monolith, standard-library typed models, local versioned configuration, explicit result/error contracts, separate truth/evaluation boundary, append-only JSONL and layered offline enforcement. Build only the modules required for the immediate dispatch vertical slice.

**Unresolved:** final package names; dataclass versus TypedDict details; exact graph file format; exact shared schemas from R-04 to R-08; error/result conventions; config keys/defaults; whether pytest-socket is added; CI runner/no-network sandbox; log schema version; CLI command structure; and whether a notebook is needed for presentation. All require review before implementation treats this report as final specification.

## 15. References

1. Python Software Foundation. (2026). *dataclasses — Data Classes.* https://docs.python.org/3.12/library/dataclasses.html
2. Python Software Foundation. (2026). *logging — Logging facility for Python.* https://docs.python.org/3.12/library/logging.html
3. Python Software Foundation. (2026). *socket — Low-level networking interface.* https://docs.python.org/3.12/library/socket.html
4. pytest developers. (2026). *How to monkeypatch/mock modules and environments.* https://docs.pytest.org/en/stable/how-to/monkeypatch.html
5. pytest-socket maintainers. (2026). *pytest-socket.* https://pypi.org/project/pytest-socket/
6. Astral. (2026). *Locking and syncing — uv documentation.* https://docs.astral.sh/uv/concepts/projects/sync/
7. FloodRoute. (2026). *System Architecture.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/ARCHITECTURE.md

**Evidence note:** public documentation and repository files checked on 30 December 2026. This report does not implement or execute the proposed architecture.
