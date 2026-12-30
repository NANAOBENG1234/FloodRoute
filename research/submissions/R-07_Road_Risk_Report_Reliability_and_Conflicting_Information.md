# R-07 — Road-Risk Estimation, Report Reliability and Conflicting Information

**GitHub issue:** [#33](https://github.com/NANAOBENG1234/FloodRoute/issues/33)  
**Proposed primary researcher:** Francis Akuamoah — Research/Reporting Lead  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — research specification only; no DR-07 or P1 formula is approved

> **Scope boundary:** This report does not calibrate flood probabilities, assign real-world source reliability, select final risk weights or resolve the B0/B1 objective. The P1 additive-versus-multiplicative cost conflict remains a group decision.

## 1. Executive summary

FloodRoute should represent road risk as an **agent-visible, report-derived routing penalty**, not as a calibrated probability that an edge will flood. A separate evidence ledger should preserve each report's source, event time, availability time, status and provenance. Contradictory evidence must not be collapsed into an untraceable single value.

The recommended core approach is conservative and explicit: distinguish OPEN_REPORTED, CLOSED_REPORTED, CONFLICTED and UNKNOWN; preserve conflict as a first-class state; and refer/abstain when a route depends on unresolved critical conflict. A bounded score in [0,1] may be used as a cost penalty only after its semantics and mapping are documented. It must not be labelled a probability or calibrated confidence.

The report compares the existing multiplicative P1 formula with an additive alternative. Both preserve time units under stated assumptions. The additive form is preferred as a research candidate because it explicitly scales a dimensionless score by reference-time units. This is conditional on selecting a travel-time objective and is not an approval.

## 2. Operational definition of road risk

For this prototype, *road risk* means the **additional routing penalty assigned to an edge using only information available to the agent at decision time**, intended to discourage routes through edges for which current reports indicate possible closure or hazardous passability.

It is not a measured flood depth, calibrated probability of closure or injury, hidden-truth estimate, guarantee that an unreported road is safe, or real-world emergency-service risk score.

Keep three concepts separate:
1. **Truth state:** simulator's actual edge state, available only to the outcome evaluator.
2. **Evidence state:** reports visible to the agent and their timing/provenance.
3. **Routing penalty:** deterministic cost contribution computed from the evidence state under an approved model.

Absence of a report is UNKNOWN, not proof of safety. A penalty of zero means only “no additional report-derived penalty was applied”; it does not mean zero hazard.

## 3. Candidate risk factors and scale

| Factor | Meaning | Treatment |
|---|---|---|
| Reported edge status | Open/closed/reopened observation | Primary evidence |
| Source/channel ID | Simulated reporting channel | Enables documented mapping |
| Stated reliability class/weight | Synthetic source metadata, not hidden generator parameters | Expose only if approved |
| Event time | When reported condition occurred | Orders events |
| Availability time | When agent can use report | Enforces no-future-information |
| Report age | Decision time relative to report timestamps | Freshness handling |
| Conflict state | Disagreement across relevant reports | Preserve explicitly |
| Static susceptibility proxy | Approved graph/static feature, if later available | Optional extension only |

**Recommended score contract:** if P1 requires a numerical penalty, define dimensionless \(r(e,t)\in[0,1]\), where 0 means no additional report-derived penalty and 1 means the maximum configured penalty. Intermediate values are ordered model scores only. Do not interpret them as probabilities or percentages.

The EFSA uncertainty guidance distinguishes ordinal categories from quantitative scales and warns that assigning numbers to ordinal labels does not make intervals meaningful. Do not code LOW=1, MEDIUM=2, HIGH=3 and average those labels as measured quantities. Keep human-facing ordinal labels separate from the numerical P1 score.

## 4. Report reliability and freshness model

### 4.1 Evidence ledger

Retain each report as an immutable record with report ID and schema version; edge identity; reported status and source/channel ID; event time, creation time and availability time; reliability metadata, if approved; provenance and generator version; and supersedes/retracts reference, if explicit.

The ledger is append-only. Corrections and reopening reports create new events; they do not rewrite history.

### 4.2 Reliability alternatives

| Model | Benefit | Risk | Assessment |
|---|---|---|---|
| Unweighted reports | Simple; no unsupported source ranking | Treats all channels equally | Fixture baseline |
| Fixed per-channel weights | Deterministic and configurable | Synthetic assumptions without empirical calibration | Candidate |
| Reliability plus freshness | Captures source and time differences | Requires documented decay/expiry policy | Preferred structure; values pending |
| Bayesian update | Can express priors and likelihoods coherently | Requires defensible priors and conditional assumptions | Not justified without calibration |
| Noisy-OR | Combines multiple positive reports | Can overcount correlated reports | Do not adopt by default |
| Latest-report-wins | Easy | Arrival order may differ from event order; weak report can erase stronger evidence | Reject as universal rule |

No measured reliability data for real Accra reporting channels are available in this project evidence. Channel weights and false-positive/false-negative rates must be labelled synthetic generator parameters, not real-world calibrated reliability.

### 4.3 Freshness and event ordering

Use event time to reason about the reported condition and availability time to determine when the agent may use it. Do not sort by arrival time alone. A report is not available before its availability timestamp. Define one explicit age convention and a configured expiry/decay policy before implementation.

Options: no decay with explicit supersession; hard staleness cutoff; linear decay; exponential decay. Hard cutoffs are explainable but discontinuous. Linear/exponential decay require parameters and can create false precision. Begin with explicit event ordering and a configurable validity policy; select no decay constant or threshold here.

### 4.4 False and missing reports

- False positive: reported closure when truth is open; agent cannot know it is false.
- False negative/miss: true closure with no available report.
- Delayed report: never visible before availability time.
- Reopening: a new event; never silently delete earlier closure evidence.
- Duplicate: idempotent.
- Contradictory reports: remain inspectable.

### 4.5 Candidate bounded score construction

For a non-conflicted edge, define the set of current, valid, agent-visible closure reports as C_e(t). For report i, let q_i be its configured synthetic source weight in [0,1], and let a_i be its non-negative age in the selected time unit. A candidate score is:

\[
r_e(t)=\max_{i\in C_e(t)}\left(q_i\exp(-a_i/\tau_i)\right),\quad \tau_i>0.
\]

If C_e(t) is empty, set the additional report-derived penalty to zero while preserving the evidence state as UNKNOWN or OPEN_REPORTED; this is not a claim of safety. The maximum operator avoids assuming independent reports and avoids noisy-OR accumulation. If event time is unknown, age is unknown; do not invent an age or apply a decay value. A conflict remains CONFLICTED and is not reduced to this scalar score until the group approves a conflict policy.

The q_i and tau_i values are synthetic configuration parameters, not empirically calibrated source probabilities. No values are selected here. If no source-weight/freshness configuration has been approved, use the unweighted binary closure/conflict baseline and do not manufacture a fractional score. This formula is a concrete candidate for review, not an approved implementation rule.

## 5. Conflict-resolution options and recommendation

| Rule | Behaviour | Main failure mode |
|---|---|---|
| Latest arrival wins | Use last received report | Arrival order may not reflect event time/reliability |
| Latest event time wins | Use most recent condition timestamp | Equal-time conflicts remain unresolved |
| Highest reliability wins | Prefer configured highest-weight source | Unsupported weights may dominate |
| Conservative closed | Any active closure evidence blocks edge | False positives cause detours/abstention |
| Weighted aggregation | Combine report weights | Requires justified model and conflict semantics |
| Explicit conflict state | Preserve disagreement and apply separate rule | May increase abstention, but is auditable |

**Recommended core policy:**
1. Keep all reports in the ledger.
2. Deduplicate by report ID; order by event time and stable report ID, not arrival order.
3. Represent edge state as OPEN_REPORTED, CLOSED_REPORTED, CONFLICTED or UNKNOWN.
4. A later explicit reopening event may supersede an earlier closure only under a documented event/supersession rule.
5. If current open and closed evidence conflict, mark CONFLICTED; do not average away conflict.
6. For route safety, do not silently traverse an edge whose current state is unresolved and essential to route feasibility. The implementation should conservatively block that edge or abstain when no alternative exists, under an approved rule.
7. Log reports used, ignored, stale, superseded or conflicting and why.

This policy is deterministic and auditable. False-positive closures can reduce coverage and increase detours; R-10 should measure those costs separately.

## 6. P1 cost-function integration and dimensional analysis

Let \(t_e\) be edge travel time in seconds, \(r_e\in[0,1]\) a dimensionless score, \(\lambda\ge0\) a dimensionless risk-aversion parameter, and \(T_{ref}>0\) a reference time in seconds.

### 6.1 Multiplicative candidate

\[
c_e^{(M)}=t_e(1+\lambda r_e)
\]

Units: seconds × dimensionless = seconds. Risk increases edge cost proportionally to base travel time; longer edges receive a larger absolute penalty for the same score.

### 6.2 Additive candidate

\[
c_e^{(A)}=t_e+\lambda r_eT_{ref}
\]

Units: seconds + dimensionless × dimensionless × seconds = seconds. Risk adds a penalty scaled by a reference travel time; for the same score, the penalty does not automatically grow with the edge's own travel time.

### 6.3 Worked arithmetic illustration

Illustrative values only: \(t_e=40\) seconds, \(r_e=0.5\), \(\lambda=1\), \(T_{ref}=60\) seconds.

- Multiplicative: \(40(1+1\times0.5)=60\) seconds.
- Additive: \(40+1\times0.5\times60=70\) seconds.

The difference reflects different cost policies, not a calculation error. These are not proposed FloodRoute defaults.

### 6.4 Search implications

If \(r_e\ge0\) and \(\lambda\ge0\), both candidates satisfy \(c_e\ge t_e\). If the base time heuristic is admissible/consistent for the travel-time graph, adding a non-negative penalty preserves the lower-bound relation. This does not resolve R-05's question of whether B0/B1 should use distance or travel time, nor does it prove consistency for an arbitrary risk estimator.

If B0/B1 use distance while P1 uses time-plus-risk, the ablation changes both objective and risk treatment. That is not a clean risk-only comparison. The group must select a common objective or explicitly redesign the experiment and hypotheses.

### 6.5 Recommendation

For a travel-time P1 design, prefer the additive form as a research candidate because the reference-time scale makes the penalty's units and interpretation explicit and separates base travel time from additional risk aversion. \(T_{ref}\), \(\lambda\), score construction and conflict policy require approval and development-set-only tuning. The multiplicative formula remains a valid alternative and is present in project documents and issue #12. **No formula is approved by this report.**

## 7. Example calculations and edge cases

| Evidence available at decision time | Evidence state | Handling |
|---|---|---|
| No reports | UNKNOWN | No claim of safety; no hidden-truth estimate |
| One current closed report | CLOSED_REPORTED | Apply approved closure/penalty rule; retain source and age |
| One current open report | OPEN_REPORTED | Record observation; not proof of zero hazard |
| Current open and closed reports | CONFLICTED | Preserve both; do not average |
| Old closure followed by explicit later reopening | Depends on supersession rule | Use event time and linkage; preserve history |
| Report available after decision | Not visible at that decision | Exclude from agent input |

Example: a report is created at \(t_1\), available at \(t_2\), and the decision occurs at \(t_d<t_2\). It must not influence that decision. The outcome evaluator may later establish whether the road was truly closed, but that result must not feed back into the agent.

## 8. Interfaces with R-05, R-06 and R-08

- **R-05:** supplies graph edge identity, cost units, objective choice and heuristic conditions. Risk penalties must be non-negative and preserve the selected heuristic lower bound.
- **R-06:** generates report IDs, source/channel metadata, status, event time and availability time, plus hidden truth in a separate interface. R-06 must not choose aggregation.
- **R-08:** consumes edge evidence state and risk output for route relevance, unit ranking, abstention and human-review explanations.
- Planner receives current observations and risk output, never true closure timeline or generator parameters.

## 9. Sensitivity and failure analysis

After approval, vary report delay, false-positive rate, miss rate, stale-report policy, source-weight mapping, conflict frequency, \(\lambda\) and \(T_{ref}\). Begin with one-factor-at-a-time analysis; consider factorial design only if interactions and scenario budget justify it.

Failure classes: missed closure/unsafe route; false closure/avoidable detour; stale report retained too long; reopening ignored; conflict collapsed incorrectly; source-weight dominance; over-abstention; under-abstention; truth/future-report leakage.

Do not use Brier score or claim calibration unless the output is explicitly a probability model with calibration evidence. For a non-probabilistic score, assess bounds, ordering, monotonicity, stability and route effects.

## 10. Limitations and assumptions

- Reporting channels and their reliability are synthetic.
- No empirical reliability estimates for actual Ghanaian emergency reporting sources are available.
- Ordinal evidence categories are not interval measurements without justification.
- Time decay/source weights can create false precision.
- Conservative closure handling can increase abstention and detours.
- Routing penalty is not equivalent to real-world safety or flood probability.

## 11. Recommended decision and unresolved questions

**Recommendation:** adopt an append-only evidence ledger, explicit four-state edge evidence, event-time/availability-time separation and explicit conflict handling. Use a bounded report-derived penalty only with clear non-probabilistic semantics. Prefer additive P1 cost as a research candidate if the group selects a travel-time objective, while retaining the multiplicative alternative for group comparison.

**Open decisions:** final risk scale; source/channel mapping; freshness/expiry; reopening precedence; conflict route policy; aggregation formula; \(\lambda\); \(T_{ref}\); B0/B1 objective; P1 formula. These require group approval and must be recorded before implementation relies on them.

## 12. References

1. HM Treasury. (2026). *The Orange Book: Management of Risk — Principles and Concepts.* https://www.gov.uk/government/publications/orange-book/the-orange-book-management-of-risk-principles-and-concepts
2. European Food Safety Authority. (2018). *The principles and methods behind EFSA's Guidance on Uncertainty Analysis in Scientific Assessment.* https://doi.org/10.2903/j.efsa.2018.5122
3. Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation, 7*, 12–24. https://doi.org/10.1057/jos.2012.20
4. FloodRoute. (2026). *R-05 — Uniform-Cost Search, A* and Heuristic Correctness.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/research/submissions/R-05_Uniform_Cost_Search_AStar_and_Heuristic_Correctness.md

**Evidence note:** sources checked on 30 December 2026. No empirical calibration, model fitting or experiment was performed.
