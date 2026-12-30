# R-08 — Replanning, Responder-Unit Selection, Abstention and Human Confirmation

**GitHub issue:** [#34](https://github.com/NANAOBENG1234/FloodRoute/issues/34)  
**Proposed primary researcher:** Akuffo Samuel — Agent/System Lead  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — research specification only; no DR-08 project decision is approved

> **Scope boundary:** This is a local simulated decision workflow. It does not authorize live tracking, real dispatch, external contact, production authentication or automatic alert delivery. Threshold values and final risk/cost semantics remain pending.

## 1. Executive summary

FloodRoute should use **event-triggered full replanning** for core P2. A new report triggers a search only when it is valid, newly available, not a duplicate and materially affects an edge on the active route under R-07's evidence policy. An irrelevant report is recorded as a no-op. Replanning begins from the unit's simulated current position, not its original start.

For the homogeneous-unit baseline, eligible units are ranked by the approved route objective, then by documented secondary criteria and stable unit ID. Capability-aware selection is an extension after incident/unit capability semantics are approved. The agent must abstain with a structured reason when no eligible unit or feasible route exists, required inputs are invalid, or a critical conflict cannot be resolved. A cost threshold may be used only when approved and supplied through configuration.

The dispatcher receives an explainable review packet and must explicitly confirm, reject or override. A local simulated alert draft may be generated only after confirmation. No send/contact function should exist.

## 2. Decision workflow and research questions

The workflow must define when a new report is relevant enough to replan; how current unit position is represented; which units are eligible and how candidates are ranked; when the agent abstains; what the dispatcher sees and how they confirm/reject/override; and how human decisions and simulated outcomes are recorded.

The agent recommends; it does not autonomously dispatch. Parasuraman, Sheridan and Wickens describe automation across information acquisition, analysis, decision/action selection and action implementation. FloodRoute should automate route analysis and ranking but retain human authority over the decision and any simulated alert action.

## 3. Replanning alternatives

| Strategy | Advantages | Limitations | Recommendation |
|---|---|---|---|
| No replanning | Simple baseline | Cannot respond to post-dispatch route changes | B0/B1 only |
| Replan on every report | Simple trigger | Unrelated, duplicate or stale reports cause unnecessary searches | Reject |
| Replan only on relevant report | Avoids unnecessary searches | Requires deterministic relevance rules | **Recommended** |
| Incremental replanning (e.g. D* Lite) | Can reuse search information | More implementation/test complexity | Optional |
| Full search from current position | Simple and auditable | Recomputes search | **Recommended core method** |

### 3.1 Trigger and relevance rule

A report is eligible for relevance evaluation only when it passes schema/edge validation, is available at or before current simulation time, is not already processed, and is not superseded under the approved R-07 event policy.

It triggers a replan when its interpreted edge state or cost changes an edge on the active route, or when the approved R-07 rule changes route feasibility. A report about an edge not on the current route is logged as IRRELEVANT_TO_CURRENT_ROUTE and does not cause a search.

Invalid, future-dated, duplicate or superseded reports are rejected/ignored with distinct reason codes. If several reports form one explicitly identified event batch, record that batch boundary; do not silently merge unrelated reports.

### 3.2 Replanning sequence

1. Receive the newly available report event.
2. Validate and deduplicate it.
3. Update the agent-visible evidence ledger under R-07.
4. Determine whether an active-route edge state/cost changed.
5. If no, log a no-op and retain the current recommendation.
6. If yes, determine current simulated unit position.
7. Re-run the selected method from that position to the incident.
8. Re-evaluate unit eligibility, route feasibility and abstention.
9. Present a revised recommendation or referral.
10. Record trigger, previous route, new route, cost difference, rationale and human action.

Full replanning is preferred over D* Lite for the first working vertical slice. The graph is small and full search is easier to verify.

## 4. Current-position representation

| Representation | Benefit | Limitation |
|---|---|---|
| Last confirmed graph node | Simple and testable | Coarse mid-edge |
| Current directed edge plus fraction | Represents progress | Requires edge identity and movement model |
| Raw coordinate snapped at each event | Flexible | Can change position unexpectedly |

**Recommendation:** typed position state:
- at a node: node ID;
- on an edge: directed edge identity plus progress fraction \(p\in[0,1]\);
- simulation timestamp and active route version.

Movement advances using the simulation clock and configured travel-time model. At a node, search begins there. Mid-edge, implementation must use an explicit deterministic policy: either finish the current edge if it remains traversable or return to a safe decision node under a documented rule. Do not teleport or silently snap. The exact policy depends on R-04 graph/cost representation and requires agreement.

## 5. Unit eligibility and deterministic ranking

### 5.1 Eligibility

Separate **eligibility** from **ranking**. A unit is eligible only if it is available at decision time, its position is valid on the graph, it satisfies the approved incident capability requirement, it is not already committed/unavailable, and a feasible route can be calculated.

The core baseline remains homogeneous units. Do not invent detailed agency, crew, medical or equipment rules. The group has clarified that a medical response requiring medical assistance must include a suitably qualified medical crew, but the complete capability schema remains to be finalised.

### 5.2 Ranking

For each eligible unit, compute a route using the same approved objective and risk policy. Recommended deterministic ordering:

1. feasible candidate before infeasible;
2. lower approved total route cost;
3. lower estimated travel time as a secondary criterion when it is not identical to the primary objective;
4. stable unit ID;
5. stable route edge sequence if a final tie remains.

Do not use arbitrary weighted sums to combine time, risk and capability. If the objective is distance, time may be secondary; if objective is time, choose a non-duplicative secondary criterion explicitly. Show ranked alternatives and tie-break reasons.

## 6. Abstention and referral policy

Abstention is a structured decision with reason code, evidence, best candidate if any and next human action.

| Condition | Testable rule | Reason code |
|---|---|---|
| No eligible unit | Eligible set is empty | NO_ELIGIBLE_UNIT |
| No feasible route | All eligible candidates return no path/invalid route | NO_FEASIBLE_ROUTE |
| Invalid incident location | Cannot map under approved snap policy | INCIDENT_UNSNAPPABLE |
| Invalid unit position | Not on graph or inconsistent state | UNIT_POSITION_INVALID |
| Critical report conflict | Conflict affects route feasibility and R-07 cannot resolve it | CRITICAL_REPORT_CONFLICT |
| Invalid/stale required evidence | Required input fails approved validity rule | EVIDENCE_INVALID_OR_STALE |
| Excessive cost | Best cost exceeds configured C_max | COST_LIMIT_EXCEEDED |
| Missing objective/config | Required objective or cost policy absent/invalid | DECISION_CONFIG_INVALID |

The excessive-cost rule is parameterised: abstain when \(C^*>C_{max}\), where both use the approved objective's units. The value is not selected here. If no approved threshold exists, disable threshold-based abstention rather than inventing one. Never compare distance cost with a time threshold.

Do not abstain merely because an optional field is missing. Do not recommend when a required safety input is invalid.

## 7. Human-review, confirm/reject/override workflow

### 7.1 Review packet

Show incident ID/type/location/simulation time; recommended unit and availability; route as ordered edge/node sequence; cost and units; estimated travel time; risk/evidence summary; conflicts and report freshness; reports used/ignored and why; alternative candidates; abstention warnings; initial/replanned recommendation version; and the label **SIMULATED — NOT AN OPERATIONAL DISPATCH**.

### 7.2 State machine

~~~text
RECEIVED -> VALIDATED -> RECOMMENDED -> HUMAN_REVIEW
HUMAN_REVIEW -> CONFIRMED -> SIMULATED_ALERT_DRAFTED -> OUTCOME_EVALUATED
HUMAN_REVIEW -> REJECTED -> CLOSED_OR_REFERRED
HUMAN_REVIEW -> OVERRIDDEN -> OVERRIDE_VALIDATED
OVERRIDE_VALIDATED -> SIMULATED_ALERT_DRAFTED -> OUTCOME_EVALUATED
VALIDATED -> ABSTAINED -> HUMAN_REVIEW_OR_REFERRAL
~~~

A direct transition from recommendation/abstention to draft is forbidden. An override is checked for graph validity, not certified as real-world safe.

### 7.3 Human actions

- **Confirm:** accept the exact recommendation version presented.
- **Reject:** decline it; capture reason/referral disposition.
- **Override:** select a different eligible unit/route or edit the recommendation with a reason. Preserve original agent recommendation and final human choice separately.
- A replan creates a new recommendation version; confirming an old version does not confirm the new one.
- No response is not confirmation.

## 8. Simulated alert draft and safety boundary

After confirmation only, the application may create a local text artifact containing case ID, selected unit, route summary, simulated timestamp and explicit non-authoritative label. It must remain local; contain no real phone numbers, contacts or external endpoint; have no send/SMS/email/WhatsApp/API/network function; and state that it is a coursework simulation.

No draft follows rejection or abstention. The prototype must not contact NADMO, Ghana National Fire Service, ambulance services, 112, a real dispatcher or the public.

## 9. Logging and audit requirements

Append versioned JSONL events for case receipt/validation; report accepted/rejected/duplicate/irrelevant; replan trigger/reason; previous/current position and route version; candidate eligibility and costs; recommendation/rationale; abstention; human action/time/override reason; simulated draft; and outcome.

Keep agent-facing records separate from hidden-truth evaluation fields. The agent must not read generator seed/parameters or evaluation logs.

## 10. Example workflows

**Initial recommendation:** validate incident/unit; calculate route; show packet; dispatcher confirms; create local simulated draft; outcome evaluator checks truth.

**Relevant closure:** report becomes available for active-route edge; P2 replans from current position; new recommendation version shown; dispatcher confirms/rejects; old route retained in log.

**Irrelevant report:** report refers to edge not on route; record no-op; no search and no recommendation version change.

**Conflict:** reports conflict on a route-critical edge; R-07 marks conflict; no alternative can be justified; abstain and show evidence; no draft.

**Override:** dispatcher selects another eligible unit; record reason; validate graph route; draft only after override validation.

## 11. Limitations and automation risks

A confirmation button alone does not guarantee meaningful oversight. The review packet must provide evidence, route, cost units, alternatives and uncertainty needed to challenge the recommendation. The interface must not imply the agent's preferred choice is authoritative. The dispatcher must be able to reject/override without losing the original recommendation.

Parasuraman et al. explain that automation changes human work and coordination demands; levels should be considered across acquisition, analysis, decision/action selection and implementation. FloodRoute stops automation before real-world action and records the human decision. No human-subject usability study has been conducted and no claim is made that the interface prevents automation bias.

## 12. Recommended decision and unresolved questions

**Recommendation:** implement event-triggered full replanning only for relevant, newly available route-affecting reports; use explicit current-position state; separate unit eligibility from ranking; use deterministic ranking; provide structured abstention; require human confirmation/rejection/override; and gate a local simulated alert draft behind confirmation.

**Unresolved:** mid-edge movement policy; route relevance for changed risk scores; final capability schema; cost objective/units; excessive-cost threshold; snap threshold; conflict/expiry rules; simultaneous-report batching; JSONL schema. These require R-04/R-05/R-07 alignment and group approval.

## 13. References

1. Parasuraman, R., Sheridan, T. B., & Wickens, C. D. (2000). A model for types and levels of human interaction with automation. *IEEE Transactions on Systems, Man, and Cybernetics — Part A: Systems and Humans, 30*(3), 286–297. https://doi.org/10.1109/3468.844354
2. FloodRoute. (2026). *System Architecture.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/ARCHITECTURE.md
3. FloodRoute. (2026). *Algorithms and Decision Logic.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/ALGORITHMS.md
4. FloodRoute. (2026). *R-05 — Uniform-Cost Search, A* and Heuristic Correctness.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/research/submissions/R-05_Uniform_Cost_Search_AStar_and_Heuristic_Correctness.md

**Evidence note:** sources checked on 30 December 2026. No user study, live dispatch test or implementation test was performed.
