# FloodRoute — Project Specification

**Status:** Implementation baseline — documentation complete; no planning algorithms implemented.  
**Last updated:** 8 December 2026  
**Course:** DCIT 313 — Artificial Intelligence  
**Repository:** <https://github.com/NANAOBENG1234/FloodRoute>  
**Team ID:** `G## (insert team number)`

> This specification is the implementation-facing contract for FloodRoute. The [Milestone 2 proposal](DCIT313_Milestone_2_Proposal.md) remains the authoritative academic design record. If this document and the proposal differ, the proposal's research question, hypotheses and evaluation design prevail; unresolved points are listed in [§12](#12-open-decisions-and-placeholders).

---


> **Scope reconciliation note (2026-12-26):** This specification preserves the original Milestone 2 dispatch research question and B0/B1/P1/P2 evaluation design as the approved algorithmic baseline unless the group and lecturer explicitly approve a change. The group leader confirmed on 26 Dec 2026 that the lecturer approved a scope direction: modeled 3D Alajo environment + Phase 1 dispatch + Phase 2 evacuation guidance, developer-operated simulated scenarios, no real public participants. This direction is recorded as confirmed scope direction evidence only; exact boundary/buffer, OSM role, 3D pipeline, Phase 2 metrics, and technology choices remain pending review/approval. Unimplemented features are not marked implemented.
## 1. Purpose and product summary

FloodRoute is a **decision-support prototype** for a simulated dispatch officer during flood conditions in a small Accra study area. Given a simulated distress report, it recommends a responder unit and a route over an OpenStreetMap road graph, accounts for noisy road-closure reports, replans when a closure affects the route, and abstains when it cannot justify a safe recommendation.

The product is not a live emergency service. It does not contact 112, NADMO, a real dispatch centre or any responder. Every incident, unit, closure, report and alert is simulated.

The research question is reproduced verbatim from the brief:

> Under simulated flood closures on an OpenStreetMap road graph of a small Accra area, does A* with flood-risk-aware costs and replanning achieve a higher safe-arrival rate than distance-only uniform-cost search?

The primary hypothesis is **H1:** the full method (P2) has a higher safe-arrival rate than the baseline (B0) on the frozen test set. **H0:** there is no difference.

## 2. Problem statement

Flooding can make multiple road segments impassable, not merely slower. A hydrological screening of part of the Greater Accra Metropolitan Area identified 163 flood-induced roadblocks with depths of at least 0.3 m, which are impassable to normal vehicles (Balstrøm et al., 2024). A GIS study of four peripheral Accra sites found that fastest OpenStreetMap routes from responder bases to flood hotspots were judged unsuitable for emergency services because of narrow passages and conditions during floods (Kofie et al., 2024).

Static shortest-path tools do not represent uncertain, delayed or false closure reports, do not replan when conditions change, and do not say when no safe route can be recommended. FloodRoute addresses that decision problem under simulated conditions.

## 3. Target users and operating context

| Item | Specification |
|---|---|
| Primary user | A **simulated** dispatch officer acting as the human decision-maker. |
| Operating context | A tabletop or command-line demonstration during coursework, not an operations room. |
| Decision supported | Which available unit to recommend and which route it should take, or whether to abstain and refer. |
| Human authority | The dispatcher confirms, rejects or overrides every recommendation before a simulated alert is drafted. |
| Real-world boundary | No live data, no real alerts, no integration with emergency services and no operational use. |

The project does not claim to model current dispatch practice, responder capabilities, traffic conditions or Accra hydrology.

## 4. Inputs

| Input | Fields | Source | Status |
|---|---|---|---|
| Distress report | Incident location, severity, report time | Simulated | Not implemented |
| Road graph | Directed driveable-road graph with edge length, road class and geometry | OpenStreetMap extract | Not acquired |
| Closure reports | Edge identifier, reported status, report time, stated reliability | Synthetic generator | Not implemented |
| Unit state | Unit identifier, position, availability | Simulated fleet | Not implemented |
| Static configuration | Assumed speeds by road class, risk weight, thresholds, seed | Project configuration | Not fixed |

The agent must **not** receive:

- The generator's hidden ground-truth closure timeline.
- Generator parameters or its seed.
- Closure reports timestamped after the decision time.
- Outcome-simulator results during a run.
- Real emergency-service data or personal data.

## 5. Outputs

| Output | Contents | Condition |
|---|---|---|
| Ranked recommendation | Recommended unit, route, total cost, risk summary and short rationale | A safe route exists below the threshold |
| Replan message | Revised route from the unit's current position, trigger report and reason for change | A new report affects the current route |
| Abstention and referral | Reason, evidence considered, best available information and suggested human action | No finite-cost route, cost above threshold, unsnappable location or conflicting reports |
| Draft simulated alert | Clearly labelled simulated message | Only after dispatcher confirmation |
| Decision log | JSON Lines record of case ID, seed, inputs, recommendation, human decision, replans and outcome | Every case |
| Evaluation outputs | Per-case metrics and aggregate results | Evaluation runs only |

## 6. Goal and success conditions

The project goal is to deliver a reproducible comparison of B0 and P2 on a frozen synthetic test set and a clear answer to the research question, **whether or not H1 is supported**.

Success conditions:

1. The four methods (B0, B1, P1, P2) are implemented and tested.
2. The generator, outcome simulator and decision log enforce the ground-truth boundary.
3. The development and test case sets are generated with disjoint seeds and frozen before final runs.
4. The primary and secondary metrics are computed as specified.
5. The analysis reports confidence intervals, effect sizes and paired tests.
6. Documentation, code, seeds and limitations are sufficient for another person to reproduce the comparison.
7. No claim of real-world safety, deployment or operational readiness is made.

A negative result is a valid outcome.

## 7. Functional requirements

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-01 | Load a static OpenStreetMap road graph and validate its structure. | Must | Not started |
| FR-02 | Snap an incident location to the nearest graph node or refer if beyond the snap distance. | Must | Not started |
| FR-03 | Parse and validate simulated distress and closure reports. | Must | Not started |
| FR-04 | Use only reports available at the decision time, recording delay and reliability. | Must | Not started |
| FR-05 | Estimate edge risk from reports without reading ground truth. | Must | Not started |
| FR-06 | Implement B0 (UCS), B1 (A*), P1 (risk-aware A*) and P2 (risk-aware A* with replanning). | Must | Not started |
| FR-07 | Run search from each available unit and select the lowest-cost feasible unit-and-route pair with deterministic tie-breaking. | Must | Not started |
| FR-08 | Replan from the unit's current position when a new report affects the current route. | Must | Not started |
| FR-09 | Abstain and refer when no safe recommendation can be justified. | Must | Not started |
| FR-10 | Require human confirmation, rejection or override before drafting a simulated alert. | Must | Not started |
| FR-11 | Check the confirmed route against hidden ground truth and record safe arrival and travel time. | Must | Not started |
| FR-12 | Write an append-only JSONL decision log with a documented schema. | Must | Not started |
| FR-13 | Compute the evaluation metrics and support paired analysis. | Must | Not started |
| FR-14 | Record seeds, versions and parameters so that runs are reproducible. | Must | Not started |
| FR-15 | Provide a command-line or notebook demonstration of the workflow. | Should | Not started |
| FR-16 | Provide a datasheet for the generator and a system card for the prototype. | Should | Not started |

## 8. Human confirmation, rejection and override

The human decision step is a functional requirement, not a cosmetic confirmation dialogue.

1. The agent presents the recommended unit, route, cost, risk summary and rationale.
2. The dispatcher may **confirm**, **reject** or **override** the recommendation.
3. A rejection returns the case to the agent or ends the case with a referral, as documented in the implementation.
4. An override records the human's chosen unit or route and the stated reason.
5. No simulated alert is drafted before confirmation.
6. Every human decision is logged with its timestamp and reason, if given.

The human remains accountable for the decision. The agent is advisory.

## 9. Abstention and referral

The agent must abstain and refer when any of the following holds:

- No finite-cost route exists from any available unit.
- The best route cost exceeds the configured threshold.
- The incident location cannot be snapped within the configured distance.
- Available reports conflict irreconcilably.

An abstention must include the reason, the evidence considered, the best available information (if any) and a recommended human action. The evaluation distinguishes **abstention rate** from **correct-abstention rate** so that a method cannot look safe merely by abstaining everywhere.

## 10. Constraints and unacceptable failure conditions

### 10.1 Constraints

- Flood emergencies only; single incident and single recommended unit per case.
- A small Accra study area with driveable OpenStreetMap roads.
- Synthetic closures, reports, units and incidents.
- No hydrodynamic flood model, real-time weather feed or live traffic feed.
- No large language model or paid API in the decision loop.
- No production web or mobile front end.
- No secrets, credentials or personal data in the repository.
- OpenStreetMap data used under the ODbL, with attribution.

### 10.2 Unacceptable failure conditions

The following are release-blocking, regardless of metric results:

1. The agent reads or infers the generator's hidden ground truth during a decision.
2. A simulated alert is drafted without human confirmation.
3. The test set is used for tuning, feature selection or threshold selection.
4. Simulated results are presented as real-world flood predictions or operational safety guarantees.
5. Real emergency services are contacted or real alerts are sent.
6. Data, citations, approvals or results are fabricated.
7. A route known to use a reported-closed edge is recommended by a risk-aware method without an explicit, documented exception.

## 11. Scope and exclusions

**Confirmed scope direction (reported by group leader, 26 Dec 2026; technical details pending):** Alajo, Accra modeled 3D simulation environment; Phase 1 simulated emergency dispatch (incident -> unit/resource selection -> route planning/replanning -> human review/logging); Phase 2 simulated evacuation guidance toward safer destinations; developer-operated simulated scenarios; no real public participants. OSM may support geographical representation and/or road-network construction subject to licensing/attribution and technical review.

**In scope (original dispatch-algorithm experiment, still required unless explicitly changed by group/lecturer):** incident snapping; report filtering; risk estimation; B0/B1/P1/P2 search; unit selection; replanning; abstention; human confirmation; outcome simulation; decision logging; evaluation; command-line or notebook demonstration.

**Proposed/pending scope extension (not approved/implemented):** Phase 2 evacuation workflow, 3D environment assets/pipeline, and any "Spark" technology role (meaning undocumented).

**Out of scope:** live dispatch; integration with 112 or NADMO; real alerts/live evacuation instructions to real residents; real-time monitoring; hydrodynamic modelling; all-hazard routing; multi-incident fleet assignment; production UI; autonomous dispatch; public human-participant research at this stage.

The full boundaries are in [Proposal §6](DCIT313_Milestone_2_Proposal.md#6-scope-boundaries-and-exclusions).

## 12. Open decisions and placeholders

| Decision | Current state | Owner | Needed by |
|---|---|---|---|
| Team ID | `G## (insert team number)` placeholder | Team | Submission |
| Study-area direction (confirmed direction) / final boundary (pending) | Lecturer-approved scope direction reported by group leader on 26 Dec 2026: Alajo, Accra modeled 3D simulation environment (Phase 1 dispatch, Phase 2 evacuation; developer-operated simulated scenarios; no real public participants). **Exact Alajo boundary, core-vs-buffer extent, and OSM role remain pending R-01 review/group approval.** | Group leader + Data/Evaluation Lead | Before Issue #1/#3 |
| OSM extract acquisition date/source file, node and edge counts | Not available; must not be estimated | Data and Evaluation Lead | Data-access evidence |
| Assumed speeds by road class | Not fixed; to be documented in datasheet | Data and Evaluation Lead | Cost model |
| Risk weight `λ` | Not fixed; tune on development set | Agent and System Lead | P1 implementation |
| Abstention cost threshold | Not fixed; tune on development set | Agent and System Lead | Abstention implementation |
| Location snap distance | Not fixed; tune on development set | Agent and System Lead | Snapping implementation |
| Generator parameters | Not fixed; document before freezing test set | Data and Evaluation Lead | Generator v1 |
| Report reliability mapping | Not fixed | Agent and System Lead | Risk estimator |
| Responder-unit model | Homogeneous units proposed | Team | Unit selection |
| Code licence | Not chosen | Team | Public release |
| Team roles | Proposed only | Team | Governance confirmation |
| Ethics confirmation | Not obtained | Problem and Ethics Lead | Submission |
| AI-use policy | Not confirmed | Problem and Ethics Lead | Submission |
| Repository visibility | Observed **public** on 8 December 2026; documents contain student IDs | Repository owner | Privacy review |

No value in this table may be invented to make the documentation look complete.

## 13. Acceptance criteria

### 13.1 Foundation milestone (documentation and environment)

- [x] Project specification, architecture, algorithm, data and evaluation documents exist and are internally consistent.
- [x] Internal links and Mermaid diagrams pass validation.
- [x] The GitHub issue backlog covers the remaining work and every issue is unassigned.
- [x] A minimal Python environment installs reproducibly.
- [x] The package imports and the scaffold test passes.
- [x] Linting passes on the scaffold.
- [ ] The team has reviewed and accepted the documents.

### 13.2 Implementation milestones

Implementation acceptance criteria are defined per capability in [Architecture](ARCHITECTURE.md), [Algorithms](ALGORITHMS.md) and [Testing and Evaluation](TESTING_AND_EVALUATION.md), and tracked in the GitHub issue backlog.

## 14. Traceability to the proposal

| Specification area | Proposal section |
|---|---|
| Problem, users and justification | [§3](DCIT313_Milestone_2_Proposal.md#3-background-and-problem-statement), [§4](DCIT313_Milestone_2_Proposal.md#4-problem-justification-and-beneficiaries) |
| Objectives and scope | [§5](DCIT313_Milestone_2_Proposal.md#5-project-objectives), [§6](DCIT313_Milestone_2_Proposal.md#6-scope-boundaries-and-exclusions) |
| Research question and hypotheses | [§9](DCIT313_Milestone_2_Proposal.md#9-research-question-and-hypotheses) |
| PEAS and agent behaviour | [§10](DCIT313_Milestone_2_Proposal.md#10-intelligent-agent-specification-using-peas), [§12](DCIT313_Milestone_2_Proposal.md#12-agent-workflow) |
| Architecture | [§11](DCIT313_Milestone_2_Proposal.md#11-system-architecture-and-component-descriptions) |
| Algorithms and cost model | [§13](DCIT313_Milestone_2_Proposal.md#13-baseline-and-proposed-search-algorithms), [§14](DCIT313_Milestone_2_Proposal.md#14-risk-aware-cost-model-and-heuristic-justification) |
| Unit selection, replanning, abstention | [§15](DCIT313_Milestone_2_Proposal.md#15-emergency-unit-selection), [§16](DCIT313_Milestone_2_Proposal.md#16-dynamic-replanning-and-abstention-strategy) |
| Data and simulation | [§17](DCIT313_Milestone_2_Proposal.md#17-dataset-and-geographical-area-selection), [§18](DCIT313_Milestone_2_Proposal.md#18-synthetic-flood-scenario-generation), [§19](DCIT313_Milestone_2_Proposal.md#19-data-access-and-licensing) |
| Ethics and safeguards | [§20](DCIT313_Milestone_2_Proposal.md#20-ethical-considerations-and-safeguards) |
| Evaluation and testing | [§21](DCIT313_Milestone_2_Proposal.md#21-experimental-design-and-evaluation-metrics), [§22](DCIT313_Milestone_2_Proposal.md#22-automated-testing-strategy) |
| Leakage prevention | [§23](DCIT313_Milestone_2_Proposal.md#23-data-leakage-prevention) |
| Team and risks | [§24](DCIT313_Milestone_2_Proposal.md#24-sprint-plan-and-team-responsibilities), [§25](DCIT313_Milestone_2_Proposal.md#25-risk-assessment-and-mitigation) |

## 15. Document status

| Item | Status |
|---|---|
| Specification | Complete as a draft; team review pending |
| Implementation | Not started |
| Data acquisition | Not started |
| Evaluation | Not started |
| Submission evidence | Outstanding |

Related documents: [Architecture](ARCHITECTURE.md) · [Algorithms](ALGORITHMS.md) · [Data and Simulation](DATA_AND_SIMULATION.md) · [Testing and Evaluation](TESTING_AND_EVALUATION.md) · [Submission Checklist](MILESTONE_2_SUBMISSION_CHECKLIST.md)
