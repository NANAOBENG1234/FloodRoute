# FloodRoute — Project Pitch

**Course:** DCIT 313 — Artificial Intelligence  
**Milestone:** 2 — Project Proposal and Design  
**Route:** A — Search/Planning Agent  
**Team ID:** G## (insert team number)  
**Date:** Thursday, 26 November 2026

This document contains three presentation versions of the same project. They are written to be spoken, not read aloud verbatim. The timing estimates assume a deliberate speaking pace of about 140–160 words per minute.

| Version | Audience | Target time | Approximate length |
|---|---|---|---|
| A. Elevator pitch | Anyone, including a lecturer in a corridor | 30–45 seconds | 110 words |
| B. Academic project pitch | DCIT 313 lecturer and classmates | 2–3 minutes | 380–430 words |
| C. Technical pitch | Lecturer, technical reviewer, or viva panel | 3–5 minutes | 650–780 words |

**Status note.** FloodRoute is at Milestone 2: proposal and design. There is no planning implementation and there are no results. Every version below uses future tense for the experiment and avoids claims about real-world safety or deployment.

---

## A. Elevator pitch — 30–45 seconds

> Every rainy season, flooding cuts roads in Accra. A dispatch officer may know where the incident is, but not which roads are passable right now. Static fastest-route tools can send responders toward closed or unsuitable roads.
>
> FloodRoute is a decision-support agent that searches an OpenStreetMap road graph from each available unit, recommends the unit and route with the best expected safe arrival, replans when closures are reported, and abstains when no safe route exists.
>
> We will compare risk-aware A* with replanning against distance-only uniform-cost search in 200 frozen simulated scenarios. The goal is not to replace dispatchers; it is to give them a safer, explainable recommendation they can confirm.

**Delivery notes**

- Pause after "right now" to let the problem land.
- Do not rush the list of four actions: search, recommend, replan, abstain.
- End on "they can confirm" — the human-in-the-loop point is the differentiator.
- If asked "Have you built it?", answer plainly: "Not yet. This milestone is the proposal and design. Implementation is the next phase."

---

## B. Academic project pitch — 2–3 minutes

> Imagine a dispatch officer during a heavy rainstorm in Accra. An incident has been reported. The officer has units available, but the road network is changing: some roads are flooded, some reports are late, and some reports may be wrong. The officer needs a unit and a route, quickly, and needs to know when no safe route can be recommended.
>
> This is not a hypothetical concern. Balstrøm et al. (2024) used a hydrological screening of part of the Greater Accra Metropolitan Area and identified 163 flood-induced roadblocks with depths of at least 0.3 metres, impassable to normal vehicles. Kofie et al. (2024) computed fastest routes from responder bases to flood hotspots using OpenStreetMap in four peripheral Accra sites. Their interviews found that those routes were unsuitable for emergency services because of narrow passages and conditions during floods. Static fastest routes are not enough.
>
> Our research question is: under simulated flood closures on an OpenStreetMap road graph of a small Accra area, does A* with flood-risk-aware costs and replanning achieve a higher safe-arrival rate than distance-only uniform-cost search?
>
> We propose FloodRoute, a human-in-the-loop decision-support agent. Given a simulated distress report, it snaps the location to the road graph, filters the closure reports available at that time, estimates risk on affected edges, runs A* from each available unit, and recommends the unit and route with the best expected safe arrival. When a new closure affects the route, it replans from the unit's current position. When no finite-cost route exists, the location cannot be snapped, or reports conflict, it abstains and refers the case to a human.
>
> We compare four methods. B0 is distance-only uniform-cost search. B1 adds an admissible straight-line heuristic. P1 adds risk-aware costs. P2 adds replanning. The headline comparison is B0 against P2. The experiment uses 200 frozen test cases — 40 incident locations across five flood scenarios — and a separate development set of 100 cases with different seeds. The primary metric is safe-arrival rate: the proportion of cases where the route reaches the incident without entering a road that is truly closed in the simulator's hidden ground truth. We also measure travel time, nodes expanded, replans per trip, abstention rate, correct-abstention rate, and runtime.
>
> The contribution is not a new search algorithm. It is an Accra-specific, reproducible evaluation of whether risk-aware A* with replanning and an abstain-or-refer rule improves safe arrival over a distance-only baseline under noisy, delayed, and sometimes false closure reports.
>
> There are important limits. The floods are synthetic, the study area is small, and the results will describe algorithm behaviour under simulated conditions, not accuracy for real Accra floods. A human confirms every recommendation, and the project never contacts a real emergency service.
>
> We have no results yet. The experiment may support H1, or it may not. Either way, the comparison will be reproducible, documented, and honest about its limits. Thank you.

**Slide cues**

1. **Problem:** one image or sentence about flooded roads; the 163 roadblocks finding.
2. **Gap:** static fastest routes were judged unsuitable in Kofie et al. (2024).
3. **Question:** display the research question exactly.
4. **Method:** B0 → B1 → P1 → P2 diagram.
5. **Evaluation:** 200 test cases, 100 development cases, primary metric.
6. **Limits:** synthetic, small area, human confirmation.
7. **Close:** contribution and the honest "no results yet" statement.

**Delivery notes**

- Spend about 30 seconds on the problem, 30 on the gap and question, 60 on the method, 30 on evaluation, and 20 on limits.
- Say "under simulated conditions" every time you describe a safety benefit.
- Do not call the project "real-time" or "deployed."
- If time is short, keep the research question, the B0/P2 comparison, and the human-in-the-loop point. Drop the secondary metrics.

---

## C. Technical pitch — 3–5 minutes

> FloodRoute is a search and planning agent for flood emergency dispatch. I will explain the agent loop, the graph and data, the cost model, the heuristic, replanning, abstention, and how we will evaluate it.
>
> **The agent and its environment.** The agent receives a simulated distress report, closure reports, a static road graph, and simulated unit positions and availability. The environment is partially observable, dynamic, stochastic, sequential, and discrete. It is partially observable because the agent sees reports, not ground truth. It is dynamic because roads close and reopen while a unit is en route. It is stochastic because closures, delays, and false reports are random. The agent is goal-based with a utility-based cost and a human supervisor. It does not learn from data and does not use a language model in the decision loop.
>
> **The graph and data.** We use an OpenStreetMap extract of driveable roads in a small area within the Open Cities Accra neighbourhoods of Alogboshie, Nima, Akweteman, and Alajo. The final area will be chosen after a road-completeness check. We project the graph to a metric coordinate system, attach responder bases and hospitals, and assign assumed travel speeds by road class. The exact download date, node count, and edge count will be recorded as data-access evidence. The graph is static during a run; the closures are represented as time-varying edge costs and reports.
>
> **The cost model.** The risk-aware edge cost is `c(e) = t(e) × (1 + λ × r(e))`, where `t(e)` is travel time, `r(e)` is a report-based risk estimate in [0, 1], and `λ` is a risk-aversion weight tuned on the development set only. A road reported closed costs infinity. The risk estimate is built from the reports available at decision time, with recency and reliability weights. It is a cost penalty, not a calibrated probability of flooding. That distinction matters: we are not claiming to predict water depth.
>
> **The heuristic and why A*.** A* orders the frontier by `f(n) = g(n) + h(n)`. We use `h(n) = straight-line distance to the goal / maximum assumed speed`. This is admissible: every edge cost is at least its length divided by the maximum speed, and risk only increases cost. It is also consistent, so A* does not need to reopen nodes on a fixed graph. A* is appropriate because the problem is a known-start, known-goal shortest-path problem with non-negative costs, a lower bound is available, and the result is interpretable and reproducible. Uniform-cost search is the baseline because it uses distance only. B1 isolates the heuristic, P1 isolates risk-aware costs, and P2 isolates replanning.
>
> **Unit selection.** For each available unit, we run A* to the incident. We choose the unit-and-route pair with the lowest total cost. This couples unit choice and route choice: the nearest unit may not have the safest route. Ties are broken by cost, then travel time, then unit ID, so runs are deterministic. The dispatcher can override.
>
> **Replanning.** When a new closure report affects the current route, the agent updates the risk estimates and runs A* again from the unit's current position. It presents a revised recommendation; it does not silently switch routes. The dispatcher confirms. D* Lite is an optional extension for incremental replanning, but the core method uses full replanning because the graph is small and full replanning is easier to test.
>
> **Abstention and human oversight.** The agent abstains and refers when no finite-cost route exists, the best cost exceeds a threshold, the location cannot be snapped within a set distance, or reports conflict. An abstention includes the reason and the evidence. No simulated alert is sent without human confirmation. This is a safety and accountability mechanism, not a cosmetic feature.
>
> **Evaluation.** We will use 200 frozen test cases — 40 incident locations across five flood scenarios — and a separate development set of 100 cases with different seeds. The primary metric is safe-arrival rate: the route reaches the incident without entering a truly closed road in the hidden ground truth. Secondary metrics are travel time of safe arrivals, nodes expanded, replans per trip, abstention rate, correct-abstention rate, and runtime. We will report 95% bootstrap confidence intervals, use a paired test for the primary binary outcome, report effect sizes, and apply a Holm–Bonferroni correction to the secondary metrics. The test set is frozen before the final runs, and the agent never sees the generator's ground truth.
>
> **Leakage and validity.** The generator writes two outputs: hidden ground truth and noisy reports. The agent reads only the reports. The outcome simulator reads the truth. Development and test seeds are disjoint. `λ` and the abstention threshold are tuned on the development set only. The interface is code-reviewed, and a test asserts that the agent's input contains no ground-truth fields. If leakage is found, we stop, fix it, re-freeze, and report the corrected run.
>
> **Limits.** The floods are synthetic. The study area is small. OSM coverage varies. Assumed speeds are not measured traffic data. Safe arrival is a proxy for operational safety, not a guarantee. The project is a decision-support prototype, not a live dispatch system. We make no claim about current dispatch practice and no claim that the results will generalise to all of Accra.
>
> **Close.** The contribution is a reproducible, Accra-specific comparison of risk-aware A* with replanning and abstention against a distance-only baseline under uncertain closure reports. We have no results yet. The experiment may support H1 or it may not; either outcome will be reported with its limitations. Thank you.

**Delivery notes**

- Write the cost equation and the heuristic on a slide; do not expect the audience to hold them in memory.
- Say "reported closed costs infinity" slowly; it is a strong, simple rule.
- Distinguish "risk penalty" from "probability of flooding" explicitly. This is a likely examiner question.
- When describing the heuristic proof, say "risk only increases costs, so the lower bound remains admissible." Do not attempt the full algebra unless asked.
- Keep the human-in-the-loop point visible on every architecture slide.
- If you have 3 minutes, drop the leakage details and the secondary metrics; keep the cost model, the heuristic, replanning, and abstention.

---

## Defence notes — likely questions and short answers

| Question | Suggested answer |
|---|---|
| **Why A* rather than Dijkstra or uniform-cost search?** | A* uses a goal-directed lower bound. On a fixed graph with an admissible heuristic it is optimal and generally expands no more nodes than UCS. UCS is our baseline because it represents a conventional distance-only tool. |
| **Why is the heuristic still admissible when risk changes the cost?** | Risk only increases edge costs. Every edge still costs at least its length divided by the maximum speed, so straight-line distance divided by maximum speed never overestimates the true remaining cost. |
| **Why use synthetic floods instead of real flood data?** | Minute-level, spatially explicit closure data for Accra are not available to us, and daily rainfall totals cannot drive minute-level closures. Synthetic scenarios give us controlled, reproducible conditions and a hidden ground truth, which is what a comparative experiment needs. We disclose that the results are not real-world flood predictions. |
| **How do you avoid circularity, where the agent's risk model mirrors the generator?** | The generator's rules and ground truth are hidden from the agent. The agent receives only noisy, delayed, and partial reports. We run sensitivity tests across report-noise levels and code-review the interface. |
| **How do you handle false reports?** | A reported closure costs infinity, so the agent is conservative. False reports are modelled and tested. We measure unnecessary abstentions and travel time, not only safe arrivals. If reports conflict, the agent abstains and refers. |
| **What is novel here?** | Not a new algorithm. The novelty is the integration and the Accra-specific evaluation: risk-aware A* with replanning and an abstain-or-refer rule, compared with a distance-only baseline under uncertain reports, on a reproducible OSM graph. We avoid claims of being first or best. |
| **Why keep a human in the loop?** | The agent cannot certify a route as safe, and accountability for emergency decisions must remain with a human. The human also supplies local knowledge that the graph does not contain. |
| **How do you measure safe arrival?** | The outcome simulator checks the recommended route against the hidden true closure timeline. A case is a safe arrival if the route reaches the incident without entering a truly closed road. |
| **What happens when there is no safe route?** | The agent abstains and refers, with the reason and the evidence. It does not send a simulated alert without confirmation. |
| **What about OSM data quality?** | We check completeness before choosing the area, document manual fixes as assumptions, and state the limitation. OSM coverage and positional accuracy vary, and the graph does not capture every narrow passage. |
| **What are the biggest threats to validity?** | Synthetic scenarios, a small study area, assumed speeds, implementation bugs, and the risk of tuning on the test set. We address them with a frozen test set, disjoint seeds, leakage checks, confidence intervals, effect sizes, and explicit limitations. |
| **Do you expect H1 to be supported?** | We do not know. The experiment may support it or not. A negative result is still useful because it would show that risk-aware costs and replanning do not automatically improve safe arrival under these conditions. |
| **Why not use real-time weather or a live 112 integration?** | That is out of scope and would require operational partnerships, real-time data, and ethical approval. FloodRoute is a decision-support prototype with simulated inputs. |
| **Why not build a mobile app?** | The research question is about search and replanning, not interface engineering. A command-line or notebook demo is sufficient to test the algorithms and keeps the scope manageable. |
| **How will you verify the citations?** | Every reference was supplied in the brief, but the team must check each entry against its original source before submission. The checklist records the verification status. |

---

## Claim discipline — what not to say

| Avoid | Say instead |
|---|---|
| "FloodRoute finds safe routes." | "FloodRoute recommends routes that are safer under the simulated conditions we test." |
| "We built / we achieved / our results show." | "We propose / we will test / we have no results yet." |
| "Real-time flood routing." | "Simulated flood scenarios with time-varying closures." |
| "Predicts flooding." | "Penalises routes using report-based risk estimates." |
| "Replaces dispatchers." | "Supports dispatchers, who confirm every recommendation." |
| "First / best / novel algorithm." | "An Accra-specific integration and evaluation; the algorithm is standard A*." |
| "Production-ready." | "A course prototype, not for operational use." |
| "Safe." | "Safe under the simulator's ground truth, which is not the real world." |

---

## One-page pitch grid

| Element | One-line version |
|---|---|
| **Problem** | Flooding closes roads in Accra, and static fastest routes can be unsuitable for emergency response. |
| **Evidence** | 163 impassable roadblocks in a Greater Accra screening (Balstrøm et al., 2024); fastest OSM routes judged unsuitable in four Accra sites (Kofie et al., 2024). |
| **Gap** | No Accra study found that tests dynamic replanning under uncertain reports, with risk-aware costs and abstention, against a distance-only baseline. |
| **Question** | Does risk-aware A* with replanning achieve a higher safe-arrival rate than distance-only UCS under simulated closures? |
| **Method** | B0 (UCS), B1 (A*), P1 (risk-aware A*), P2 (risk-aware A* + replanning); synthetic closures; hidden ground truth; human confirmation. |
| **Evaluation** | 200 frozen test cases (40 locations × 5 scenarios), 100 development cases, safe-arrival rate primary, paired tests and confidence intervals. |
| **Contribution** | A reproducible Accra-specific comparison, an abstention evaluation, and a documented human-in-the-loop design. |
| **Limitation** | Synthetic floods, small area, assumed speeds, proxy safety metric, no live use. |
| **Ask** | Feedback on the study design, the risk model, and the evaluation plan before the baseline experiments. |

---

## References cited in this pitch

Balstrøm, T., Hasholt, B., Allotey, A. N. M., & Gyekye, P. M. (2024). The identification of flood-prone areas in Accra, Ghana using a hydrological screening method. *GeoHazards, 5*(3), 755–779. https://doi.org/10.3390/geohazards5030038

Kofie, R. Y., Allotey, A. N.-M., Møller-Jensen, L., & Yiran, G. A. B. (2024). A geospatial perspective of flood risk hotspots, transport networks and emergency response services in Accra, Ghana. *Danish Journal of Geography*. https://doi.org/10.1080/00167223.2024.2354352

The full reference list, including the search and OSM sources, is in the [Milestone 2 proposal](DCIT313_Milestone_2_Proposal.md#26-references). All references must be verified against their original sources before submission.
