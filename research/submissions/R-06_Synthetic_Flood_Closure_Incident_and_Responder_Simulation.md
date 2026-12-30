# R-06 — Synthetic Flood, Road-Closure, Incident and Responder Simulation

**GitHub issue:** [#32](https://github.com/NANAOBENG1234/FloodRoute/issues/32)  
**Proposed primary researcher:** Eugene Eduful — Data/Evaluation Lead  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — research specification only; no DR-06 project decision is approved

> **Scope boundary:** This is a synthetic scenario design, not a hydrological model. It does not estimate real Accra flood probabilities, use live feeds, authorize OSM/DEM acquisition, or select unapproved numerical parameters.

## 1. Executive summary

FloodRoute needs a controlled environment in which road passability changes over simulated time, reports may be delayed or wrong, and the routing agent cannot see hidden truth. The recommended design is an **event-driven synthetic scenario generator** with a deterministic simulation clock, named random streams, explicit closure/reopening events and two separate outputs: hidden ground truth for the outcome evaluator and agent-visible reports available at a decision time.

Alajo Central is the candidate experimental sub-area, but its boundary geometry and road graph remain to be validated. No OSM extract or validated graph is present in the current repository. Until then, tests should use small deterministic hand-built graphs.

The core experiment should retain flood-focused dispatch and the homogeneous-unit baseline. Capability-aware multi-agency response and evacuation scenarios remain extensions or separate phases.

## 2. Research questions and objectives

1. How should incidents, responders, flood-affected edges, closures, reopening and noisy reports be generated reproducibly?
2. How should event time be separated from report creation and availability time?
3. How can the agent receive only observations available at its decision time?
4. How can scenario difficulty vary without invented real-world probabilities or unapproved parameters?
5. Which invariants detect impossible or internally inconsistent scenarios?

The design must support B0, B1, P1 and P2 without exposing generator truth, parameters or future events to the agent.

## 3. Verified project constraints

- FloodRoute is an offline, developer-operated decision-support prototype. Incidents, units, reports and alerts are simulated; it is not a live emergency service.
- Phase 1 is simulated emergency-response dispatch. Phase 2 is simulated evacuation guidance. The immediate demonstrable vertical slice is dispatch-first.
- Alajo Central is the selected candidate experimental sub-area within Alajo, subject to boundary geometry and road-network sufficiency validation. The extraction boundary and buffer are not fixed.
- No OSM/DEM/hydrological extract has been acquired for this work. The repository currently contains a package marker and smoke test, not a running simulator.
- Existing project documents propose low/medium/high rainfall labels and a 40-location × 5-scenario test structure. These are draft proposals, not empirically justified physical categories or an approved sample-size decision.
- Homogeneous units are the core baseline; capability-aware multi-agency response is an extension.
- No unit speed, closure probability, event duration, report-delay distribution, rainfall threshold or risk threshold is approved.

## 4. Alternatives considered

| Design question | Alternative | Strength | Limitation | Assessment |
|---|---|---|---|---|
| Time model | Fixed time steps | Familiar; easy to inspect | Arbitrary resolution and no-op steps | Viable, not preferred |
| Time model | Event-driven priority queue | Processes only state changes; explicit ordering | Needs deterministic simultaneous-event tie-breaks | **Recommended** |
| Closure geography | Seeded sampling over eligible graph edges | Simple, reproducible and testable | No physical flood realism | Recommended baseline |
| Closure geography | Susceptibility-weighted or clustered sampling | Spatially structured stress tests | Requires validated static inputs and weights | Optional extension |
| Report noise | Independent per-report draws | Simple | May imply unrealistic independence | Simple fixture only |
| Report noise | Channel-level reliability and delay config | Explicit source/channel behaviour | Requires R-07 interface | **Recommended interface** |
| Randomness | One shared RNG | Simple | One component's draw order changes later results | Avoid |
| Randomness | Named component streams from master seed | Reproducible and isolated | Requires recorded derivation version | **Recommended** |
| Truth boundary | One object with hidden fields | Convenient | Easy accidental leakage | Reject |
| Truth boundary | Separate truth and observation objects/interfaces | Enforceable and testable | Requires explicit serialization boundary | **Required** |

## 5. Recommended scenario-generation model

### 5.1 Scenario manifest

Each scenario should have a scenario ID and generator version; graph identifier and graph-content digest; master seed and named component-seed derivation version; parameter/configuration digest; simulation start/end times; incident and responder records; ordered hidden truth-event timeline; ordered agent-visible report timeline; validation results and any rejected-generation reasons.

The manifest contains seed/configuration references and must not be passed to the agent.

### 5.2 Event-driven timeline

Use a deterministic event queue ordered by simulation time, event priority and stable event ID. Event types include closure start, reopening, report creation, report availability, incident creation, unit-state change and decision point.

The simulation clock is logical, not wall-clock. Each report must distinguish:
- **event_time:** when the reported condition occurred;
- **created_at:** when the report was generated;
- **available_at:** when the agent may use it.

At decision time \(t_d\), the agent may receive only reports satisfying available_at ≤ \(t_d\). Future reports are excluded even if present in the scenario file. A reopening event must follow its corresponding closure. Duplicate event IDs are invalid. Late reports remain late; do not backdate their availability.

### 5.3 Incident and responder generation

- Generate one incident per core dispatch case from eligible graph nodes inside the validated experimental area.
- Record incident ID/category, graph location, creation time, any severity label and generator provenance.
- Generate homogeneous simulated units from approved base/facility nodes or deterministic fixture nodes. Record unit ID, start position, availability and simulated status.
- Capability requirements must come from an approved incident/unit schema. Do not invent actual agency capabilities.
- Keep fire/mixed multi-agency cases outside the core flood baseline unless separately approved.
- If an incident/unit cannot be mapped under the approved snapping policy, record a validation failure or a deliberately labelled unsnappable test case; never silently move it.

### 5.4 Flood and closure generation

The baseline generator should sample closures from eligible graph edges using a seeded, configurable rule. It may vary affected-edge count, spatial distribution, event onset, duration, reopening occurrence, route relevance and availability of alternative routes.

A graph-constrained sampler is the simplest baseline. A susceptibility proxy may be added only after its static layer, provenance, geometry and use are approved. Proximity to drains/waterways or low-lying terrain must not be described as measured flood depth or validated flood probability without suitable evidence.

Support isolated closures and connected clusters as distinct scenario features. Clustering is a stress-test factor, not a claim about real flood processes. Record the sampling rule and its version.

## 6. Report-noise model and R-07 interface

| Phenomenon | Hidden truth | Agent-visible observation |
|---|---|---|
| Miss | Edge is closed | No report is emitted |
| Delay | Closure begins at event time | Report becomes available later |
| False positive | Edge remains passable | Report states closed |
| False negative/open report | Edge is closed | Report states open |
| Conflict | Truth has one state | Sources report incompatible states |
| Reopening | Edge becomes passable later | A later reopening/open report may or may not arrive |
| Stale report | Truth may have changed | Old report remains with original timestamps |

Minimum observation fields: report ID, edge identity, reported status, event time if known, creation time, availability time, simulated source/channel ID, approved reliability metadata and schema version.

R-06 owns generation of report events and timestamps. R-07 owns interpretation of source reliability, freshness, conflict and risk. R-06 must not hard-code a reliability formula or decide which conflicting report wins. Actual generator parameters remain hidden from the agent.

## 7. Seed and reproducibility strategy

1. Require one explicit master seed per scenario.
2. Derive each named component seed as the first 64 bits, interpreted big-endian, of SHA-256 over the UTF-8 canonical string `FloodRoute|seed-v1|{master_seed}|{component_name}`. Freeze the delimiter, encoding, seed width and derivation version in the generator specification. Do not use Python's process-randomized hash function for seed derivation.
3. Use separate RNG instances for incident placement, unit placement, closure selection, event timing and report noise.
4. Record master seed, derived-stream identifiers, generator version, Python version, RNG algorithm, graph digest and canonical configuration digest.
5. Sort candidate nodes, edges, units and events before sampling or tie-breaking.
6. Test that the same manifest, graph, software environment and generator version reproduce identical canonical truth and observation outputs.

Python's random documentation describes seed-based reproducibility but notes that most algorithms and seeding functions may change across Python versions; it specifically guarantees the compatible-seeder sequence for the random() method. Pin and record the runtime and do not claim universal cross-version identity. NumPy SeedSequence.spawn is a documented option for independent streams, but NumPy is not in the current dependency set; adding it requires a separate dependency decision.

## 8. Difficulty categories

Use qualitative strata based on recorded scenario features, not arbitrary numeric thresholds:

- **Clear:** a feasible route exists and no relevant closure report changes it.
- **Detour:** a closure affects a plausible route while an alternative remains.
- **Dynamic:** a closure/reopening occurs after dispatch and changes the route decision.
- **Information-degraded:** reports are delayed, missing, false or conflicting.
- **Infeasible/referral:** no feasible route exists or the incident/unit cannot be validly mapped.

A case may carry multiple feature tags. If a mutually exclusive summary is required, define a precedence rule before generation. Keep malformed-input tests separate from valid operational scenarios. Do not remove difficult valid cases because an algorithm performs poorly.

## 9. Hidden truth and agent-visible boundary

Use separate typed interfaces:

~~~text
TruthScenario:
    scenario_id
    graph_digest
    master_seed
    generator_version
    true_edge_state_timeline
    true_incident_and_unit_state
    event_manifest

AgentObservation:
    scenario_id
    decision_time
    incident_observation
    unit_state_observation
    available_closure_reports
    static_graph_reference
~~~

The agent must not receive truth timelines, generator parameters, random seeds, future reports, true closure state, outcome labels or evaluation logs. The outcome evaluator alone reads truth.

Required tests:
- agent input schema contains no truth-only fields;
- reports with availability time later than decision time never reach the agent;
- changing hidden future events without changing current observations does not change the current recommendation;
- only the outcome evaluator can read truth;
- evaluation outputs cannot be imported into the decision loop.

## 10. Validation and rejection rules

Reject or flag a scenario before evaluation for unknown graph node/edge identity; incident/unit location outside the permitted domain without an explicit unsnappable-case label; duplicate IDs or non-deterministic event ordering; reopening before closure; negative report delay or availability before creation; future report included in agent input; missing generator/version/seed/config metadata; truth-only fields in the observation; malformed/non-finite parameters; or closure assigned to an edge absent from the graph.

Record every rejected case, reason and seed. Do not silently resample until an easy case appears. If generation cannot produce a valid case under a predeclared attempt policy, fail and report the failure.

These checks establish internal consistency, not hydrological realism. Sargent's simulation verification/validation framework distinguishes conceptual-model validity, model verification, operational validity and data validity; FloodRoute should report these separately.

## 11. Illustrative scenarios

**Delayed closure:** the hidden timeline closes an edge at \(t_1\); a report is created at \(t_2\) and becomes available at \(t_3\). A decision before \(t_3\) must not see it.

**False positive and conflict:** the edge remains open in truth; one source reports closed and another reports open. R-07 determines how the agent interprets the conflict; the generator does not choose the winner.

**Post-dispatch change:** a closure affects an active route; a relevant report becomes available; P2 may replan from the unit's simulated current position. The evaluator later checks the route against truth.

These are schema illustrations, not observed Accra events or approved parameter settings.

## 12. Limitations and risks

Synthetic closures do not model hydrodynamics, rainfall-runoff, water depth, vehicle dynamics or real reporting organisations. Static graph and facility coverage are not validated. A simple sampler may produce mathematically valid but physically implausible scenarios. Generator design can mirror the risk estimator, so truth must remain hidden and sensitivity to misspecification must be reported.

## 13. Recommended decision and unresolved questions

**Recommendation:** approve the event-driven, graph-constrained generator architecture; separate truth and observation interfaces; use named component RNG streams; preserve event/creation/availability times; begin with a simple closure sampler on deterministic fixtures; defer susceptibility-weighted generation until local data and parameters are approved.

**Still requiring group decision:** scenario categories; graph/area eligibility; event-window and duration distributions; closure sampling; spatial clustering; reopening policy; source/channel model; reliability metadata exposed to the agent; number of units; incident taxonomy details; numerical parameter values; and whether NumPy is added.

## 14. References

1. Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation, 7*, 12–24. https://doi.org/10.1057/jos.2012.20
2. Python Software Foundation. (2026). *random — Generate pseudo-random numbers (Python 3.12 documentation).* https://docs.python.org/3.12/library/random.html
3. NumPy Developers. (2026). *Parallel random number generation.* https://numpy.org/doc/stable/reference/random/parallel.html
4. NumPy Developers. (2026). *numpy.random.SeedSequence.* https://numpy.org/doc/stable/reference/random/bit_generators/generated/numpy.random.SeedSequence.html

**Evidence note:** references checked on 30 December 2026. No simulator, parameter set or experiment was executed.
