# FloodRoute

## A Human-in-the-Loop Route and Unit Recommender for Dispatch Officers During Accra Floods

**Course:** DCIT 313 — Artificial Intelligence  
**Milestone:** 2 — Project Proposal and Design  
**Selected route:** Route A — Search/Planning Agent  
**Team ID:** G## (insert team number)  
**Date:** Thursday, 26 November 2026  
**Preliminary repository:** <https://github.com/NANAOBENG1234/FloodRoute>

### Team members and proposed roles

| Member | Student ID | Proposed main role | Proposed supporting role |
|---|---|---|---|
| Akuffo Samuel | 22324067 | Agent and System Lead | Checks that the agent never sees generator rules |
| Eugene Eduful | 22383968 | Data and Evaluation Lead | Builds the baseline and runs the ablations |
| Henry Jagoi | 22394283 | Software and Testing Lead | Demo and code review of the planner |
| Francis Akuamoah | 22301634 | Research and Reporting Lead | Error analysis |
| Agyeman Benedict Nana Obeng | 22395054 | Problem and Ethics Lead | Writes the ambiguous and failure test cases |

Roles are proposed and remain subject to confirmation by the team. Every member is expected to be able to explain A* and the flood generator.

### Document status

This is a **proposal and design document**. It describes proposed work; it does not report implemented functionality, experimental results, or operational use. FloodRoute is a decision-support prototype. All alerts are simulated, and no real emergency service is contacted.

**Post-submission status (8 December 2026).** This proposal remains the design record prepared for Milestone 2. Implementation-facing documentation and a minimal development scaffold have since been added. No search algorithm, flood simulator, evaluation harness or experimental result has been implemented or produced. Outstanding evidence and confirmations are tracked in the [submission checklist](MILESTONE_2_SUBMISSION_CHECKLIST.md).

### Source fidelity and placeholder notice

This report is based on the team's supplied Milestone 2 brief. The research question and hypotheses are reproduced verbatim from that brief. The repository URL is now recorded. The following items remain placeholders and must be completed by the team before submission:

- Team ID: `G## (insert team number)`.
- OSM download date, node count, edge count, and the data-access screenshot or script output.
- Ethics confirmation date and lecturer reply.
- Final study area, after the road-completeness check.
- Verification of every citation against its original source.
- Confirmation of the proposed team roles.
- Confirmation of the AI-use declaration wording and the course policy.

No placeholder has been replaced with invented information. Where this report goes beyond the brief, the addition is explicitly labelled **proposed** or **assumption**.

### Evidence labels used in this report

| Label | Meaning |
|---|---|
| **Confirmed** | Supported by the supplied brief or by a cited source. |
| **Assumption** | Stated as an assumption and to be checked during the project. |
| **Proposed** | Planned design or work that has not yet been implemented. |
| **Placeholder** | Information the team must supply before submission. |

### Table of contents

1. [Title Page and Project Identification](#1-title-page-and-project-identification)
2. [Executive Summary](#2-executive-summary)
3. [Background and Problem Statement](#3-background-and-problem-statement)
4. [Problem Justification and Beneficiaries](#4-problem-justification-and-beneficiaries)
5. [Project Objectives](#5-project-objectives)
6. [Scope, Boundaries and Exclusions](#6-scope-boundaries-and-exclusions)
7. [Related Work and Literature Review](#7-related-work-and-literature-review)
8. [Novelty and Research Gap](#8-novelty-and-research-gap)
9. [Research Question and Hypotheses](#9-research-question-and-hypotheses)
10. [Intelligent Agent Specification Using PEAS](#10-intelligent-agent-specification-using-peas)
11. [System Architecture and Component Descriptions](#11-system-architecture-and-component-descriptions)
12. [Agent Workflow](#12-agent-workflow)
13. [Baseline and Proposed Search Algorithms](#13-baseline-and-proposed-search-algorithms)
14. [Risk-Aware Cost Model and Heuristic Justification](#14-risk-aware-cost-model-and-heuristic-justification)
15. [Emergency Unit Selection](#15-emergency-unit-selection)
16. [Dynamic Replanning and Abstention Strategy](#16-dynamic-replanning-and-abstention-strategy)
17. [Dataset and Geographical Area Selection](#17-dataset-and-geographical-area-selection)
18. [Synthetic Flood Scenario Generation](#18-synthetic-flood-scenario-generation)
19. [Data Access and Licensing](#19-data-access-and-licensing)
20. [Ethical Considerations and Safeguards](#20-ethical-considerations-and-safeguards)
21. [Experimental Design and Evaluation Metrics](#21-experimental-design-and-evaluation-metrics)
22. [Automated Testing Strategy](#22-automated-testing-strategy)
23. [Data Leakage Prevention](#23-data-leakage-prevention)
24. [Sprint Plan and Team Responsibilities](#24-sprint-plan-and-team-responsibilities)
25. [Risk Assessment and Mitigation](#25-risk-assessment-and-mitigation)
26. [References](#26-references)
27. [AI-Use Declaration](#27-ai-use-declaration)
- [Appendix A. Glossary](#appendix-a-glossary)

---

## 1. Title Page and Project Identification

| Item | Detail |
|---|---|
| Project name | FloodRoute |
| Working title | FloodRoute — A Human-in-the-Loop Route and Unit Recommender for Dispatch Officers During Accra Floods |
| Course | DCIT 313 — Artificial Intelligence |
| Milestone | 2 — Project Proposal and Design |
| Selected route | Route A — Search/Planning Agent |
| Team ID | G## (insert team number) |
| Submission date | Thursday, 26 November 2026 |
| Preliminary repository | <https://github.com/NANAOBENG1234/FloodRoute> |
| Study area | A small area within the Open Cities Accra neighbourhoods of Alogboshie, Nima, Akweteman and Alajo; the final area will be selected after a road-completeness check |
| Primary method | A* search with flood-risk-aware edge costs and dynamic replanning |
| Baseline | Distance-only uniform-cost search |
| Primary metric | Safe-arrival rate |
| Human role | A simulated dispatch officer confirms, rejects or overrides every recommendation |

**Project identification.** FloodRoute is a group project for DCIT 313 — Artificial Intelligence. It investigates whether an informed search agent can recommend safer emergency routes than a distance-only baseline when roads close during simulated floods. The project is deliberately limited to a decision-support prototype. It does not claim to model Accra's hydrology, to represent current dispatch practice, or to be suitable for live operational use.

**Declaration.** This document describes proposed work. No search algorithm, flood simulator, application, or experimental result has been produced at the time of writing. All incidents, closures, alerts, and responder units are simulated.

---

## 2. Executive Summary

During heavy rain, flooding disrupts mobility in Accra and can make parts of the road network impassable. Emergency responders must reach incidents on a network whose passability changes during an event. A hydrological screening of part of the Greater Accra Metropolitan Area identified 163 flood-induced roadblocks with depths of at least 0.3 m, which are impassable to normal vehicles (Balstrøm et al., 2024). A GIS study of four peripheral Accra sites computed fastest routes from responder bases to flood hotspots using OpenStreetMap data, but interviews showed that those routes were unsuitable for emergency services because of narrow passages and conditions during floods (Kofie et al., 2024). Static, offline routes are therefore insufficient. Dispatch officers need route recommendations that account for roads that close and reopen, and that acknowledge uncertainty about road passability.

FloodRoute is a proposed decision-support agent for dispatch officers. Given a simulated distress report, it locates the incident, searches a road graph from each available nearby unit, recommends the unit and route with the best expected safe arrival, replans when closures are reported, and abstains and refers the case to a human when no safe route exists. The agent is deliberately conservative: a human confirms every recommendation, and no simulated alert is sent without that confirmation.

The project compares four methods. B0 is distance-only uniform-cost search. B1 adds an admissible straight-line heuristic. P1 adds flood-risk-aware edge costs. P2, the full FloodRoute method, adds dynamic replanning on new closure reports. The headline comparison is B0 against P2 on a frozen test set of 200 cases: 40 incident locations across five flood scenarios. A separate development set of 100 cases, with different seeds, is used for tuning. The primary metric is safe-arrival rate, defined as the proportion of cases in which the recommended route reaches the incident without entering a road that is truly closed in the simulator's hidden ground truth. Secondary metrics are travel time of safe arrivals, nodes expanded, replans per trip, abstention rate, correct-abstention rate, and runtime.

The expected contribution is not a new search algorithm. It is an Accra-specific, reproducible evaluation of whether risk-aware A* with replanning and an abstain-or-refer rule improves safe arrival over a distance-only baseline under noisy, delayed and sometimes false closure reports. The project also contributes a documented synthetic flood generator, a human-in-the-loop decision workflow, and an explicit account of its ethical and technical limits.

At the time of submission, this is a proposal. There are no results. Data-access evidence, ethics confirmation, and citation verification remain outstanding and are tracked in the accompanying submission checklist.

---

## 3. Background and Problem Statement

Accra experiences recurrent localised flooding during heavy rainfall. Floodwater can cover or damage road segments, block junctions, and make familiar routes unusable for ordinary vehicles and emergency responders. The problem is not only where water is deepest; it is that the set of passable roads changes during an event, while a dispatch officer must still choose a unit and a route under time pressure.

Three recent Accra studies inform the operational relevance of this problem. Balstrøm et al. (2024) conducted a hydrological screening of part of the Greater Accra Metropolitan Area using a 10 m terrain model. They identified 163 flood-induced roadblocks with depths of at least 0.3 m, which they describe as impassable to normal vehicles. The finding is important for two reasons. First, it shows that flooding can produce a substantial number of impassable road segments, not merely slower traffic. Second, it provides a spatially explicit basis for identifying flood-prone segments, although the resulting map is static and is not a routing tool.

Kofie et al. (2024) went further towards routing. They used OpenStreetMap data to compute fastest routes from responder bases to flood hotspots in four peripheral Accra sites and interviewed stakeholders about the results. The computed routes were judged unsuitable for emergency services because of narrow passages and conditions during floods. This is the closest prior work to FloodRoute. It demonstrates both the feasibility of OSM-based network analysis in Accra and the limits of treating "fastest" as equivalent to "operationally usable" during a flood.

Yiran et al. (2024) measured the exposure of roads to flooding in urban and peri-urban Accra. Their work shows that a large share of the road network is exposed, which reinforces the need to reason about passability rather than distance alone. It is an exposure analysis, however, not a dispatch decision tool.

These studies support three claims that frame the project:

1. **Flooding can make multiple road segments impassable**, not merely slow.
2. **Static fastest routes can be unsuitable** for emergency response in Accra.
3. **Exposure is widespread**, so route choice cannot assume that a shortest path remains available.

What the literature does not yet provide, in the team's search so far, is an Accra study that tests dynamic replanning under uncertain road-closure reports, with risk-aware costs and an abstain-or-refer rule, against a distance-only baseline. That is the gap FloodRoute addresses.

The operational problem can be stated compactly:

> **Problem statement.** During a flood, a dispatch officer must choose a responder unit and a route on a road network whose passability is uncertain, changing, and reported through noisy channels. Static shortest-path tools do not represent this uncertainty, do not replan when conditions change, and do not say when no safe route can be recommended. The result can be delayed response, exposure to impassable roads, or false confidence in a route that is no longer usable.

Ghana already operates a national 112 emergency call platform, and NADMO has announced a flood-reporting app. FloodRoute is positioned as complementary route-planning support, not as a replacement for those systems. The project makes no claim about how responder routes are chosen today. Evidence on current practice will be documented in the final report.

---

## 4. Problem Justification and Beneficiaries

### 4.1 Why the problem matters

Emergency response is time-critical, but speed without passability is not useful. A route that is shortest on a dry map may be blocked, flooded, or physically unsuitable during an event. A unit that is nearest in straight-line distance may not have the safest access. A dispatcher who receives a confident but stale recommendation may commit a unit to a route that has to be abandoned.

The problem has three practical dimensions:

- **Safety.** Sending a responder into floodwater or an unsuitable passage can endanger the crew and delay help.
- **Uncertainty.** Closure reports arrive late, may be wrong, and may conflict. The agent must represent that uncertainty rather than assume perfect knowledge.
- **Cognitive load.** A dispatcher must combine incident severity, unit availability, road reports, and local knowledge. A clear, explainable recommendation can reduce load, but only if the human remains in control.

### 4.2 Beneficiaries

| Beneficiary | Benefit sought |
|---|---|
| Dispatch officers | A ranked, explainable unit-and-route recommendation that accounts for reported closures and states when it cannot recommend a safe route. |
| Residents waiting for help | Potentially faster and safer arrival of responders under flood conditions. |
| Responder units | Reduced exposure to impassable or unsuitable roads. |
| Researchers and municipal planners | A reproducible Accra-specific testbed for comparing routing strategies under simulated flood uncertainty. |
| The course cohort | A documented example of search, agent design, evaluation, and ethical reasoning applied to a local problem. |

The project does not claim that it will reduce casualties or response times in the real world. Those outcomes cannot be established from a simulated prototype. The justified claim is narrower: the project will test whether risk-aware A* with replanning produces a higher safe-arrival rate than distance-only uniform-cost search under a documented set of simulated conditions.

### 4.3 Why a decision-support agent is appropriate

A decision-support agent fits the problem because the task is to search a large combinatorial space (routes and units) under changing information, while leaving the final decision with a human. The agent can enumerate candidate routes consistently, apply a documented risk model, and replan faster than a human can redraw routes by hand. The human supplies local knowledge, legal authority, and accountability. This division of labour is the project's central design commitment.

---

## 5. Project Objectives

The project has eight objectives. Each is tied to a deliverable and a milestone so that progress can be assessed.

| ID | Objective | Deliverable | Target |
|---|---|---|---|
| O1 | Characterise the Accra flood-routing problem and review related work. | Problem statement, literature matrix, and gap statement. | Milestone 2 |
| O2 | Select and validate a small Accra study area with adequate OpenStreetMap coverage. | Reproducible OSM extract, graph statistics, and data-access evidence. | Milestone 2–3 |
| O3 | Build a synthetic flood scenario generator with hidden ground truth and noisy reports. | Generator, parameter datasheet, and reproducibility seeds. | Milestone 3 |
| O4 | Implement the distance-only baseline and the heuristic baseline. | B0 (uniform-cost search) and B1 (A* on distance), with unit tests. | Milestone 3 |
| O5 | Implement risk-aware A* and dynamic replanning. | P1 (risk-aware A*) and P2 (risk-aware A* with replanning). | Milestone 4 |
| O6 | Implement unit selection, abstention, and human referral. | Ranked recommendation, abstention reasons, and decision log. | Milestone 4 |
| O7 | Evaluate the methods on a frozen test set. | Metrics, confidence intervals, paired tests, ablations, and error analysis. | Milestone 4 |
| O8 | Document ethics, limitations, reproducibility, and AI use. | Final report, system card, datasheet, contribution log, and AI-use log. | Milestone 4 |

**Success criterion.** The project succeeds if it delivers a working, reproducible comparison of B0 and P2 on the frozen test set, with a clear answer to the research question, whether or not H1 is supported. A negative result is a valid outcome and will be reported.

---

## 6. Scope, Boundaries and Exclusions

### 6.1 In scope

- Flood emergencies only, not all emergency types.
- A small, well-mapped Accra study area within the Open Cities Accra neighbourhoods of Alogboshie, Nima, Akweteman and Alajo; the final area will be chosen after a completeness check.
- Driveable roads represented in OpenStreetMap.
- Simulated distress reports, responder units, closure reports, and flood conditions.
- A single incident and a single recommended unit per case.
- Route and unit recommendation, dynamic replanning, abstention, and human referral.
- A command-line or notebook demonstration; no production web or mobile application.
- Evaluation on a frozen synthetic test set.

### 6.2 Out of scope

- Live operational use or integration with the national 112 platform, NADMO systems, or any real dispatch centre.
- Sending real alerts, messages, or emergency notifications.
- Real-time weather or flood monitoring.
- Hydrodynamic flood modelling or drainage simulation.
- All-hazard emergency routing.
- Multi-incident fleet assignment or large-scale dispatch optimisation.
- A production web or mobile front end.
- Autonomous dispatch or replacement of responder judgement.
- Personal data, interviews, or human-subject research.
- Large language models or paid APIs in the decision loop.

### 6.3 Boundaries and assumptions

| Boundary | Statement |
|---|---|
| Decision authority | The agent recommends; a human confirms, rejects, or overrides. |
| Data | Static OpenStreetMap extract plus synthetic flood reports. |
| Alerts | Simulated only; no real emergency service is contacted. |
| Claims | Results describe algorithm behaviour under simulated floods, not accuracy for real Accra floods. |
| Current practice | The project makes no claim about how responder routes are chosen today. |
| Unit model | Responder units are treated as available or unavailable; detailed capability modelling is out of scope. |
| Geography | One small study area; results are not generalised to all of Accra. |

**Assumptions to be tested or documented:**

- The selected OSM area has sufficient road completeness for routing.
- Assumed travel speeds by road class are adequate for a comparative experiment.
- Synthetic closure patterns are plausible enough to exercise the algorithms, but they are not real events.
- Incident locations can be snapped to the graph within a documented distance, except in failure tests designed to check referral.
- A simulated dispatcher is available to confirm or reject every recommendation.

### 6.4 Excluded uses

The brief explicitly excludes live operational use and replacement of responder judgement. These exclusions are repeated here because they are ethical boundaries, not merely technical limitations.

---

## 7. Related Work and Literature Review

This review is organised around three strands: flood risk and road exposure in Accra; network routing for emergency response; and heuristic and incremental search. It is a focused, proposal-stage review, not a systematic review. The team will extend the search in Milestone 3 and will avoid claims of being first or best.

### 7.1 Flood risk and road exposure in Accra

**Balstrøm et al. (2024)** applied a hydrological screening method to part of the Greater Accra Metropolitan Area using a 10 m terrain model. The study identified 163 flood-induced roadblocks with depths of at least 0.3 m, which are impassable to normal vehicles. Its strength is that it produces a spatially explicit screening without requiring a full hydrodynamic simulation. Its limitation for FloodRoute is that the output is a static flood map: it does not route vehicles, represent time-varying closures, or model uncertain reports. Rainfall data are mainly available as daily totals, which cannot drive minute-level closures. FloodRoute therefore uses the finding as motivation and as a basis for placing flood-prone segments in its synthetic generator, not as a source of real-time closure data.

**Yiran et al. (2024)** analysed the exposure of roads to flooding in urban and peri-urban Accra. The study quantifies how much of the network is exposed and shows that flooding is not confined to a few isolated links. Its strength is the spatial breadth of the exposure analysis. Its limitation is that exposure is not a decision: it does not recommend a unit, a route, or an abstention. For FloodRoute, the study supports the premise that many roads can be affected and informs the closure rates used in scenario design.

**Kofie et al. (2024)** is the closest prior work. The authors used OpenStreetMap data to compute fastest routes from responder bases to flood hotspots in four peripheral Accra sites, and they interviewed stakeholders about the routes. The computed routes were judged unsuitable for emergency services because of narrow passages and conditions during floods. The study is Accra-specific, uses OSM, and includes qualitative evidence. Its limitations for FloodRoute are that the routes are offline, there is no replanning, no representation of uncertain closure reports, and no abstention rule. FloodRoute adds those elements and compares the result against a distance-only baseline.

### 7.2 Emergency response routing and decision support

The emergency-routing literature and the Accra studies point to a common lesson: a route that is optimal on a static graph may not be usable under event conditions. The problem is partly one of search and partly one of information quality. A routing agent must decide what to do when the available information is incomplete, delayed, or contradictory.

Kofie et al. (2024) show that local suitability matters beyond network distance. Their interviews identified narrow passages and flood conditions as reasons why computed fastest routes were unsuitable. This supports the project's decision to treat risk as a cost penalty and to keep a human in the loop, rather than claiming that a graph search alone can certify a route as safe.

The human-in-the-loop element is also a response to accountability. The agent can rank options and explain its reasoning, but the dispatcher remains responsible for the decision. This is consistent with the project's scope: decision support, not autonomous dispatch.

### 7.3 Heuristic and incremental search

**Dijkstra (1959)** introduced the uniform-cost shortest-path algorithm. Uniform-cost search expands nodes in order of accumulated cost and is optimal for non-negative edge costs. It is the natural baseline for FloodRoute because it uses distance (or travel time) only and makes no use of a goal-directed heuristic. Its weakness is that it may expand many nodes before reaching the goal.

**Hart et al. (1968)** introduced A*, which orders the frontier by $f(n) = g(n) + h(n)$, where $g(n)$ is the cost from the start and $h(n)$ is an estimate of the remaining cost. With an admissible heuristic, A* is optimal on a fixed graph; with a consistent heuristic, it is also efficient in the sense that it does not reopen nodes unnecessarily. A* is appropriate for FloodRoute because the road network is a graph with non-negative costs, the goal is known, and a straight-line lower bound is available. The heuristic can remain admissible when risk only increases edge costs.

**Koenig and Likhachev (2002)** introduced D* Lite, an incremental replanning algorithm that reuses search effort when edge costs change. D* Lite is relevant to the replanning part of FloodRoute, but the project deliberately starts with full replanning from the unit's current position. Full replanning is simpler to implement, easier to test, and adequate for a small graph. D* Lite is treated as an optional extension, not a core requirement.

**Russell and Norvig (2021)** provide the standard synthesis of agent design, environment properties, and search evaluation. Their framing of PEAS and of environment types informs Section 10. The project uses their vocabulary but applies it to a small, local, applied problem.

**Boeing (2017)** introduced OSMnx, a Python library for acquiring, constructing, analysing, and visualising street networks from OpenStreetMap. It supports reproducible graph construction and is the intended tool for the data pipeline. OSMnx is a tool, not a routing study; its inclusion here is methodological.

### 7.4 Related-work matrix

| Work | What it does | Strength | Limitation for our problem | What we take |
|---|---|---|---|---|
| Balstrøm et al. (2024) | Hydrological screening of flood-prone areas in Accra on a 10 m terrain model | Finds 163 impassable flood roadblocks without heavy hydrodynamic software | Static flood map; no routing and no time dimension (rainfall data are daily totals) | Motivation and a basis for placing flood-prone road segments in the generator |
| Kofie et al. (2024) | GIS network analysis of fastest routes from responder bases to flood hotspots using OpenStreetMap | Accra-specific; uses OSM; includes interviews | Offline routes judged unsuitable by interviewees; no replanning or uncertainty | Closest prior work; we add dynamic closures, uncertain reports and abstention |
| Yiran et al. (2024) | Measures the exposure of roads to flooding in peri-urban Accra | Quantifies how much of the road network is exposed | Exposure statistics, not decisions | Evidence that many roads are affected; informs closure rates |
| Hart et al. (1968) | Defines A* heuristic search | Optimal with an admissible heuristic; fewer expansions than uninformed search | Assumes a fixed graph | Core algorithm and heuristic design |
| Koenig and Likhachev (2002) | D* Lite: incremental replanning when edge costs change | Reuses earlier search effort | Designed for robot navigation, not emergency dispatch or human oversight | Replanning idea; full replanning first, D* Lite as an optional extension |
| Dijkstra (1959) | Uniform-cost shortest paths | Optimal and simple; a clear baseline | Uninformed; may expand many nodes | Baseline B0 |
| Russell and Norvig (2021) | AI textbook synthesis of agents and search | Integrates PEAS, environment types, and search evaluation | General; not Accra-specific | Agent vocabulary and evaluation framing |
| Boeing (2017) | OSMnx for reproducible OSM street graphs | Reproducible acquisition and analysis | A tool, not a routing study | Data pipeline |

### 7.5 Synthesis

The literature supports the project's premises but does not settle its research question. Balstrøm et al. (2024) and Yiran et al. (2024) establish that flooding affects many roads in Accra. Kofie et al. (2024) establish that static fastest routes can be unsuitable for emergency response. Hart et al. (1968) and Dijkstra (1959) provide the search foundations. Koenig and Likhachev (2002) provide a replanning option. What remains untested, in the team's search so far, is a controlled comparison of risk-aware A* with replanning and abstention against a distance-only baseline under uncertain closure reports in an Accra setting. That is the space FloodRoute occupies.

---

## 8. Novelty and Research Gap

### 8.1 Research gap

In the team's search so far, no published Accra study was found that tests dynamic replanning under uncertain road-closure reports, with risk-aware costs and an abstain-or-refer rule, against a distance-only baseline. The gap has four parts:

1. **Dynamic closures.** Existing Accra routing work computes offline routes; it does not test what happens when roads close or reopen after dispatch.
2. **Uncertain reports.** Real closure reports can be missed, delayed, or false. The literature reviewed does not evaluate routing under that noise model in Accra.
3. **Risk-aware costs.** Exposure and flood-screening studies identify risk, but they do not integrate risk into a search cost and compare the result with a distance-only baseline.
4. **Abstention.** A decision-support agent must know when not to recommend a route. The reviewed work does not evaluate an abstain-or-refer rule.

The team will extend the search in Milestone 3 and will avoid claims of being first or best.

### 8.2 What is novel

The novelty is **integration and evaluation**, not a new algorithm:

- An Accra-specific OSM graph and a synthetic flood generator with hidden ground truth.
- A controlled comparison of four methods (B0, B1, P1, P2) on a frozen test set.
- An evaluation of abstention and correct abstention under noisy reports.
- A human-in-the-loop workflow with a decision log and explicit referral reasons.
- A reproducible package of code, datasheet, seeds, and limitations.

### 8.3 What the project does not claim

- It does not claim to be the first study of flood routing in Accra.
- It does not claim to be the best algorithm for emergency routing.
- It does not claim that simulated safe arrival predicts real-world safety.
- It does not claim to replace dispatch officers or existing national systems.
- It does not claim that its synthetic flood scenarios are hydrological predictions.

### 8.4 Contribution table

| Contribution | Why it matters | Evidence required |
|---|---|---|
| Accra-specific OSM testbed | Makes the comparison locally relevant and reproducible | Data-access evidence, graph statistics, committed extract or script |
| Synthetic flood generator with hidden ground truth | Allows controlled stress-testing of replanning and abstention | Generator code, datasheet, seeds, validation checks |
| B0/B1/P1/P2 comparison | Isolates the effect of heuristic, risk, and replanning | Frozen test set, metrics, paired analysis |
| Abstention evaluation | Tests whether the agent knows when not to recommend | Abstention rate, correct-abstention rate, failure analysis |
| Human-in-the-loop design | Keeps authority with the dispatcher and makes the system accountable | Workflow, decision log, confirmation step |

---

## 9. Research Question and Hypotheses

### 9.1 Research question

The research question is reproduced verbatim from the team brief:

> **Under simulated flood closures on an OpenStreetMap road graph of a small Accra area, does A* with flood-risk-aware costs and replanning achieve a higher safe-arrival rate than distance-only uniform-cost search?**

### 9.2 Primary hypotheses

Reproduced verbatim from the team brief:

> **H1:** The full method (P2) has a higher safe-arrival rate than the baseline (B0) on the frozen test set.

> **H0:** There is no difference.

### 9.3 Secondary hypotheses

Reproduced verbatim from the team brief:

> **a.** An admissible heuristic reduces nodes expanded without changing route cost on a fixed graph.

> **b.** Replanning raises safe arrivals most when closures appear after dispatch.

### 9.4 Operational definitions

| Term | Definition |
|---|---|
| Case | One incident location paired with one flood scenario and one seed. |
| Frozen test set | The 200 cases (40 incident locations × 5 flood scenarios) whose case IDs and seeds are recorded before the final runs. |
| Safe arrival | The recommended route reaches the incident without entering a road that is truly closed in the simulator's hidden ground truth. |
| B0 | Distance-only uniform-cost search. |
| P2 | A* with flood-risk-aware costs and replanning. |
| Development set | A separate set of 100 cases with different seeds, used for tuning $\lambda$ and thresholds. |

### 9.5 Analysis plan

The primary comparison is P2 against B0 on the frozen test set. Because the same cases are used for both methods, the comparison is paired. The analysis will report:

- The difference in safe-arrival rate with a 95% bootstrap confidence interval.
- A paired test for the binary safe-arrival outcome (McNemar's test is the proposed default).
- Effect sizes, not only p-values.
- Secondary metrics with paired tests where appropriate (Wilcoxon signed-rank is the proposed default for continuous metrics).
- A Holm–Bonferroni correction for the secondary metric family.
- A significance level of $\alpha = 0.05$.

The analysis plan is proposed and will be fixed before the final runs. The sample size is fixed by the course milestone. The team will interpret confidence intervals and effect sizes rather than relying on significance alone. No results are available at the time of writing.

### 9.6 Falsifiability

H1 is falsifiable. If P2 does not achieve a higher safe-arrival rate than B0, or if the confidence interval includes no meaningful difference, H1 is not supported. The project will report that outcome. A negative result would still be useful: it would show that risk-aware costs and replanning do not automatically improve safe arrival under the tested conditions.

---

## 10. Intelligent Agent Specification Using PEAS

### 10.1 PEAS table

| Element | Specification |
|---|---|
| **Performance measure** | Safe-arrival rate (primary); travel time of safe arrivals; nodes expanded; replans per trip; abstention rate and correct-abstention rate. |
| **Environment** | OpenStreetMap road graph of a small Accra area with time-varying flood closures. Partially observable (noisy, delayed, sometimes false reports), dynamic, stochastic, sequential and discrete. A simulated dispatcher is the human in the loop. |
| **Actuators** | Recommendation of unit and route; drafted simulated alert; replan message; abstain-or-refer message; decision log. |
| **Sensors** | Distress report (location, severity, time); road-closure reports (road segment, status, time, reliability); static map data; simulated unit positions and availability. |

### 10.2 Environment properties

| Property | Assessment | Implication for the agent |
|---|---|---|
| Observability | Partially observable | The agent sees reports, not ground truth; it must represent uncertainty. |
| Determinism | Stochastic | Closures, report delays, and false reports are random; seeds make runs reproducible. |
| Episodic or sequential | Sequential | A route decision changes the unit's position and the information available later. |
| Static or dynamic | Dynamic | Closures can appear or reopen while the unit is en route; replanning is required. |
| Discrete or continuous | Discrete | The road graph is a discrete set of nodes and edges; time can be modelled in discrete steps. |
| Agents | Multi-agent in a limited sense | Multiple responder units and a human dispatcher are modelled; the agent recommends to the dispatcher. |

### 10.3 Agent type

FloodRoute is primarily a **goal-based planning agent** with **utility-based elements** and a **human supervisor**. It has a goal (reach the incident safely), a utility function (risk-adjusted cost), a model of the environment (the road graph and report-based risk estimates), and a set of actions (recommend, replan, abstain). It does not learn from data and does not use a language model in the decision loop. The design is deterministic given the same inputs and seed, which supports reproducibility and debugging.

### 10.4 Performance measure

The primary performance measure is safe-arrival rate. This is a deliberate choice. A method that is fast but unsafe should not be preferred. Secondary measures capture efficiency and the cost of caution:

- **Travel time of safe arrivals:** how long a safe route takes.
- **Nodes expanded:** search effort, which matters for runtime and interpretability.
- **Replans per trip:** how often the agent changes course.
- **Abstention rate:** how often the agent declines to recommend.
- **Correct-abstention rate:** among cases with no passable route, how often the agent abstains.
- **Runtime:** wall-clock time per case.

### 10.5 Actuators and sensors

The actuators are outputs to the simulated dispatcher, not actions in the real world. The agent can recommend a unit and route, draft a simulated alert, issue a replan message, abstain and refer, and write a decision log. It cannot send a real alert, contact an emergency service, or dispatch a unit.

The sensors are the inputs the agent is allowed to use: the distress report, closure reports, the static map, and simulated unit positions and availability. The agent does not receive the generator's ground truth. That boundary is enforced in code and reviewed as part of the leakage checks in Section 23.

### 10.6 Rationality and conservatism

A rational agent chooses the action that maximises expected performance given its information. FloodRoute's performance measure prioritises safe arrival, so the agent is deliberately conservative. When the evidence does not support a safe route, it abstains rather than guessing. This can increase the abstention rate and delay a recommendation; the evaluation therefore tracks both abstention and correct abstention, and the human can override.

---

## 11. System Architecture and Component Descriptions

### 11.1 Architectural layers

| Layer | Component | Notes |
|---|---|---|
| Data sources | OSM extract; station and hospital list; synthetic flood generator | The generator's ground truth is hidden from the agent. |
| Perception and input | Report parser; location snapping to the nearest graph node; closure-report filter | Rejects locations that cannot be snapped within a set distance. |
| Policy and algorithm | Cost model; A* from each available unit; unit selection; replanning; abstention rule | No LLM and no paid API. |
| Action and output | Ranked recommendation and drafted simulated alert | Goes to the simulated dispatcher. |
| Verification and feedback | Dispatcher confirm or reject; outcome simulator checks the route against the true closures | Ground truth is used only here. |
| Storage and logs | JSON-lines decision log (case ID, seed, inputs, route, outcome) | Supports tracing and error analysis. |

### 11.2 Component responsibilities

| Component | Responsibility | Inputs | Outputs | Failure handling |
|---|---|---|---|---|
| OSM loader | Load and preprocess the road graph. | OSM extract | Directed graph with edge lengths and road classes | Fail fast on missing or invalid data; report graph statistics. |
| Station/hospital loader | Load responder bases and hospitals. | OSM points of interest; documented manual additions | Unit start locations | Document gaps as assumptions. |
| Scenario generator | Generate synthetic closures and noisy reports. | Rainfall intensity, seeds, susceptibility scores | Hidden ground truth; agent-visible reports | Version and seed every scenario. |
| Report parser | Validate and normalise distress and closure reports. | Raw simulated reports | Structured report objects | Reject malformed reports; log the reason. |
| Location snapper | Map an incident location to the nearest graph node. | Incident coordinates; graph | Snapped node or referral | Refer if beyond the snap threshold. |
| Risk estimator | Combine closure reports into edge risk estimates. | Closure reports; time; reliability | $r(e) \in [0,1]$ per edge | Abstain on unresolved conflict. |
| Router | Run UCS or A* from each available unit. | Graph; costs; start; goal | Candidate routes and costs | Return no route if none exists. |
| Unit selector | Rank candidate unit-and-route pairs. | Candidate routes; unit states | Ranked recommendation | Abstain if no unit is available. |
| Replanner | Re-run search when a new report affects the route. | Current position; updated risk; goal | Revised recommendation | Keep the old route if it is still valid; log the decision. |
| Abstention module | Apply the abstain-or-refer rules. | Route cost; snap result; report conflict | Recommendation or referral | Explain the reason to the dispatcher. |
| Dispatcher interface | Present the recommendation and capture confirm/reject/override. | Recommendation | Human decision | No alert without confirmation. |
| Outcome simulator | Check the route against hidden ground truth. | Route; true closures | Safe-arrival flag; travel time | Ground truth never flows back to the agent. |
| Decision log | Record inputs, decisions, and outcomes. | All of the above | JSONL record | Append-only; no silent edits. |

### 11.3 Architecture diagram

The diagram shows the data boundary that matters most: the synthetic generator produces both hidden ground truth and noisy reports. The agent sees only the reports. The outcome simulator sees the ground truth.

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

### 11.4 Data boundary

The most important architectural rule is that **the agent never reads the generator's ground truth**. The generator writes two outputs:

1. A hidden ground-truth record of which edges are truly closed at which times.
2. A stream of noisy, delayed, and possibly false reports for the agent.

The outcome simulator reads both the agent's route and the hidden ground truth to decide whether the arrival was safe. This separation is the basis of the leakage prevention strategy in Section 23.

### 11.5 Technology posture

The architecture is technology-agnostic, but the planned implementation is a Python command-line or notebook prototype using OSMnx and NetworkX, with pytest for automated tests. The proposal does not commit to a web front end. The technology stack is listed in the README and is marked as proposed.

---

## 12. Agent Workflow

### 12.1 Main workflow

1. **Receive the distress report.** The simulated report contains a location, severity, and time.
2. **Parse and snap the location.** The report parser validates the fields and snaps the location to the nearest graph node. If the location is beyond the snap threshold, the agent abstains and refers.
3. **Filter closure reports.** The agent keeps only reports available at the decision time, discards malformed reports, and records reliability and age.
4. **Estimate risk.** The risk estimator converts the current reports into an edge-risk value $r(e)$ for each affected edge.
5. **Search from each available unit.** The router runs A* from each available unit to the incident node.
6. **Select a unit and route.** The selector ranks candidates by total cost, with deterministic tie-breaking.
7. **Check abstention conditions.** If no finite-cost route exists, the best cost exceeds the threshold, the location cannot be snapped, or reports conflict, the agent abstains and refers.
8. **Present the recommendation.** The agent presents the unit, route, cost, risk summary, and rationale to the simulated dispatcher.
9. **Human confirmation.** The dispatcher confirms, rejects, or overrides. No simulated alert is sent without confirmation.
10. **Outcome check.** The outcome simulator checks the route against the hidden ground truth and records safe arrival and travel time.
11. **Log.** The decision log records the case ID, seed, inputs, recommendation, human decision, and outcome.
12. **Replan if needed.** If a new closure report affects the current route, the agent replans from the unit's current position and returns to step 5.

### 12.2 Workflow diagram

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

### 12.3 Workflow stages and failure handling

| Stage | Input | Output | Failure handling |
|---|---|---|---|
| Report intake | Simulated distress report | Validated report | Reject malformed input; refer. |
| Location snapping | Coordinates and graph | Graph node | Refer if beyond threshold. |
| Report filtering | Closure reports | Usable reports | Discard stale or malformed reports; log. |
| Risk estimation | Usable reports | Edge-risk values | Abstain on unresolved conflict. |
| Search | Graph, costs, start, goal | Candidate routes | Return no route if none exists. |
| Selection | Candidate routes | Ranked recommendation | Abstain if no unit is available. |
| Human confirmation | Recommendation | Confirm/reject/override | No alert without confirmation. |
| Outcome check | Route and ground truth | Safe-arrival flag | Log; never feed truth back to the agent. |
| Replanning | New report and current position | Revised recommendation | Keep the old route if still valid. |

### 12.4 Illustrative walkthrough

The following example is illustrative and is **not experimental data**. A distress report places an incident in the study area. Two units are available. From Unit A, A* finds a short route that uses a road with a recent closure report; the reported closure makes that edge impassable, so the route is rejected. From Unit B, A* finds a longer route that avoids the reported closure and stays below the risk threshold. The agent recommends Unit B and explains the trade-off. The dispatcher confirms. During the journey, a new report closes an edge on Unit B's route. The agent replans from the unit's current position. If a safe route exists, it presents a revised recommendation; if not, it abstains and refers. The outcome simulator later checks the route against the true closures, and the decision log records the result.

This walkthrough shows the intended behaviour. It does not show that the behaviour has been implemented or that it improves outcomes.

---

## 13. Baseline and Proposed Search Algorithms

### 13.1 Method matrix

| ID | Method | Risk-aware cost | Heuristic | Replanning |
|---|---|---|---|---|
| **B0 (Baseline)** | Uniform-cost search on distance | No | None | No |
| **B1** | A* on distance | No | Straight-line distance divided by maximum speed | No |
| **P1** | A* with risk-aware cost | Yes | Same | No |
| **P2 (FloodRoute)** | A* with risk-aware cost and replanning | Yes | Same | Yes, on a new closure report |

### 13.2 One-factor-at-a-time design

The comparison is designed so that one factor changes at a time:

- **B0 to B1** isolates the heuristic.
- **B1 to P1** isolates risk-aware costs.
- **P1 to P2** isolates replanning.
- The **headline comparison** is B0 against P2.

This design makes it possible to attribute differences to a specific mechanism rather than to a bundle of changes. The ablations in Section 21 follow the same chain.

### 13.3 Uniform-cost search (B0)

Uniform-cost search (UCS) is Dijkstra's algorithm applied to a single start–goal query. It maintains a frontier ordered by $g(n)$, the accumulated cost from the start. It expands the lowest-cost node first and stops when the goal is expanded. With non-negative edge costs, the first time the goal is expanded, the path is optimal.

For B0, the edge cost is distance (or travel time derived from distance and an assumed speed). UCS does not use a heuristic and does not consider flood risk. It is the natural baseline because it represents a conventional shortest-path tool.

```text
function UNIFORM_COST_SEARCH(graph, start, goal):
    frontier ← priority queue ordered by g
    frontier.insert(start, g = 0)
    best_g[start] ← 0
    came_from ← empty map

    while frontier is not empty:
        node ← frontier.pop_min()
        if node = goal:
            return reconstruct_path(came_from, goal)

        for each edge (node, neighbour) in graph:
            candidate_g ← best_g[node] + cost(edge)
            if candidate_g < best_g[neighbour]:
                best_g[neighbour] ← candidate_g
                came_from[neighbour] ← node
                frontier.insert_or_update(neighbour, candidate_g)

    return no_path
```

### 13.4 A* search (B1, P1, P2)

A* orders the frontier by $f(n) = g(n) + h(n)$, where $h(n)$ estimates the remaining cost from $n$ to the goal. If $h$ is admissible (never overestimates the true remaining cost), A* is optimal on a fixed graph. If $h$ is consistent, A* is also efficient in the sense that it does not need to reopen nodes when a better path is found.

For B1, the cost is distance and the heuristic is straight-line distance divided by the maximum assumed speed. For P1 and P2, the cost is risk-aware (Section 14), but the heuristic remains the same lower bound. Because risk only increases costs, the heuristic remains admissible.

```text
function A_STAR(graph, start, goal, cost, h):
    frontier ← priority queue ordered by f = g + h
    frontier.insert(start, g = 0, f = h(start))
    best_g[start] ← 0
    came_from ← empty map

    while frontier is not empty:
        node ← frontier.pop_min()
        if node = goal:
            return reconstruct_path(came_from, goal)

        for each edge (node, neighbour) in graph:
            candidate_g ← best_g[node] + cost(edge)
            if candidate_g < best_g[neighbour]:
                best_g[neighbour] ← candidate_g
                came_from[neighbour] ← node
                frontier.insert_or_update(
                    neighbour,
                    g = candidate_g,
                    f = candidate_g + h(neighbour)
                )

    return no_path
```

### 13.5 Risk-aware A* (P1)

P1 replaces the distance cost with the risk-aware cost in Section 14. It does not replan. It is the ablation that isolates the effect of risk-aware costs from the effect of replanning. A route that avoids a reported closure can be longer in distance but safer in expectation.

### 13.6 Risk-aware A* with replanning (P2)

P2 adds a replanning loop. When a new closure report affects the current route, the agent updates the risk estimates and runs A* again from the unit's current position. The revised recommendation is presented to the dispatcher. The agent does not silently switch routes; the human confirms the change. Section 16 specifies the triggers and the abstention rules.

### 13.7 Unit selection loop

For each case, the router runs A* from each available unit to the incident node. The selector chooses the candidate with the lowest total cost. This couples unit choice and route choice: the nearest unit may not have the safest route, and a farther unit may be preferable if its route avoids a reported closure. Section 15 gives the selection rule and tie-breakers.

### 13.8 Complexity and implementation notes

For a graph with $V$ nodes and $E$ edges, UCS and A* are $O((V + E)\log V)$ with a binary heap in the worst case. The exact number of expansions depends on the heuristic and the goal. The study area is deliberately small, so running A* from each available unit is feasible. The evaluation records nodes expanded and runtime so that efficiency can be compared, not assumed.

The implementation will use a deterministic priority queue with a documented tie-breaker (for example, lower $h$, then node ID) so that runs are reproducible. The graph, costs, and seeds will be versioned.

### 13.9 Why A* is appropriate

A* is appropriate for FloodRoute for six reasons:

1. **The problem is a known-start, known-goal shortest-path problem.** A* is designed for exactly this setting.
2. **Edge costs are non-negative.** Travel time and risk penalties are non-negative, so the optimality conditions hold.
3. **A lower bound is available.** Straight-line distance divided by a maximum speed is an admissible heuristic.
4. **Risk can be folded into the cost without changing the heuristic.** Because risk only increases costs, the same lower bound remains admissible.
5. **It is interpretable.** The cost components and the heuristic can be explained to a dispatcher and audited.
6. **It is reproducible.** The algorithm is deterministic given the graph, costs, and tie-breaker; no training data are required.

A* is not a complete solution to the operational problem. It does not model hydrodynamics, it depends on the quality of reports, and it cannot certify a route as safe. Those limits are why the project keeps a human in the loop and evaluates abstention.

### 13.10 Alternatives considered

| Alternative | Why not the core method |
|---|---|
| Dijkstra/UCS | No goal-directed heuristic; used as the baseline B0. |
| D* Lite | Useful for incremental replanning, but more complex; treated as an optional extension after P2 works. |
| Learning-based routing | Requires training data that the project does not have; reduces interpretability; out of scope. |
| Hydrodynamic simulation | Out of scope; the project uses synthetic closures, not a hydrological model. |
| Large language model | Not needed for graph search; would add cost, nondeterminism, and evaluation difficulty; excluded by the brief. |

---

## 14. Risk-Aware Cost Model and Heuristic Justification

### 14.1 Cost model

The risk-aware edge cost is:

$$
c(e) = t(e) \times (1 + \lambda \times r(e))
$$

where:

| Symbol | Meaning | Range / source |
|---|---|---|
| $e$ | A directed road edge. | OSM graph |
| $t(e)$ | Travel time for the edge, computed from length and an assumed speed by road class. | $t(e) = \text{length}(e) / v(\text{class}(e))$ |
| $r(e)$ | The agent's current risk estimate for the edge, built from reports. | $[0, 1]$ |
| $\lambda$ | Risk-aversion weight, tuned on the development set only. | $\lambda \ge 0$ |

A road reported closed costs infinity. This is a conservative rule: the agent will not route through a road that has been reported closed, even if the report later turns out to be false. The cost of that conservatism is measured through the abstention rate, the travel time of safe arrivals, and the failure analysis. False reports are explicitly modelled and tested.

### 14.2 Travel time

Travel time is derived from edge length and an assumed speed by road class. The speeds are assumptions, not measured traffic data. The evaluation includes a $\pm 20\%$ sensitivity check, as specified in the brief. The speed table and its sources will be documented in the datasheet.

### 14.3 Risk estimate

The risk estimate $r(e)$ is built from the reports available to the agent at the decision time. The proposal specifies the properties the estimator must have, while leaving the exact parameterisation to the implementation and datasheet:

- **Report-based.** The agent does not use the generator's ground truth.
- **Time-aware.** Older reports should carry less weight than recent reports, unless they are confirmed.
- **Reliability-aware.** A report's stated reliability should influence its contribution.
- **Bounded.** $r(e)$ must remain in $[0, 1]$.
- **Monotone in evidence.** Additional credible closure evidence should not reduce risk.
- **Conflict-aware.** If reports conflict irreconcilably, the agent should abstain rather than average them silently.

A simple implementation is a recency-weighted noisy-OR over active reports, clipped to $[0, 1]$. The exact formula, decay constant, and reliability mapping will be documented and tested. The important design choice is transparency: a dispatcher should be able to see which reports contributed to the risk estimate.

### 14.4 Heuristic

The heuristic is straight-line distance divided by the maximum assumed speed:

$$
h(n) = \frac{\operatorname{haversine}(n, \text{goal})}{v_{\max}}
$$

where $v_{\max}$ is the maximum assumed speed across all road classes.

### 14.5 Admissibility

**Claim.** $h(n)$ is admissible for the risk-aware cost $c(e)$.

**Argument.** For any edge $e = (u, v)$,

$$
t(e) = \frac{\text{length}(e)}{v(\text{class}(e))} \ge \frac{\text{length}(e)}{v_{\max}}.
$$

Because $\lambda \ge 0$ and $r(e) \ge 0$,

$$
c(e) = t(e)(1 + \lambda r(e)) \ge t(e) \ge \frac{\text{length}(e)}{v_{\max}}.
$$

The straight-line distance from $n$ to the goal is a lower bound on the length of any path from $n$ to the goal (triangle inequality). Therefore,

$$
h(n) = \frac{\operatorname{haversine}(n, \text{goal})}{v_{\max}} \le \text{true remaining cost}.
$$

So $h$ never overestimates the true remaining cost. It is admissible. $\square$

### 14.6 Consistency

**Claim.** $h(n)$ is consistent for the risk-aware cost $c(e)$.

**Argument.** For an edge $e = (n, n')$,

$$
c(e) \ge \frac{\text{length}(e)}{v_{\max}} \ge \frac{\operatorname{haversine}(n, \text{goal}) - \operatorname{haversine}(n', \text{goal})}{v_{\max}} = h(n) - h(n').
$$

Rearranging gives $h(n) \le c(e) + h(n')$, which is the consistency condition. Consistency implies admissibility and means A* does not need to reopen nodes when edge costs are fixed. $\square$

### 14.7 What the heuristic does not capture

The heuristic is intentionally optimistic. It ignores road curvature, one-way restrictions, traffic, and risk. That is acceptable for admissibility, but it can make A* expand more nodes than a tighter heuristic would. A tighter heuristic could use road-class-specific maximum speeds or a precomputed landmark bound, but any tightening must preserve admissibility. The project keeps the simple lower bound for transparency and testability.

### 14.8 Risk is not a probability

The risk value $r(e)$ is a **cost penalty**, not a calibrated probability that the edge is flooded. A value of 0.8 means that the edge is penalised heavily relative to a risk-free edge; it does not mean "80% chance of flooding." This distinction matters for interpretation. The project does not claim to produce calibrated flood probabilities. The synthetic generator has a ground-truth closure process, but the agent's risk estimate is a separate, report-based quantity.

### 14.9 Parameter tuning and sensitivity

- $\lambda$ is tuned on the development set only.
- The abstention threshold is tuned on the development set only.
- Speeds are varied by $\pm 20\%$ in a sensitivity analysis.
- Report-noise levels are varied in a sensitivity analysis.
- The final test set is frozen before the final runs.
- Tuning runs are logged and separated from test runs.

No parameter values are fixed in this proposal. They will be documented in the datasheet after development-set tuning.

---

## 15. Emergency Unit Selection

### 15.1 Core rule

For each available unit, the agent runs A* to the incident node. It then chooses the unit-and-route pair with the lowest total cost:

$$
(\text{unit}^*, \text{route}^*) = \arg\min_{u \in U} \; \text{cost}(\text{route}_u)
$$

where $U$ is the set of available units and $\text{route}_u$ is the best route from unit $u$ to the incident.

This rule is deliberately simple and matches the brief. It couples unit choice and route choice: the nearest unit may not have the safest route.

### 15.2 Tie-breaking

Ties are broken deterministically:

1. Lower total cost.
2. Lower travel time.
3. Lower unit ID (for reproducibility).

The tie-breaker is documented and tested so that two runs with the same inputs produce the same recommendation.

### 15.3 Availability and capability

Only available units are considered. Unit positions and availability are simulated. In the core experiment, units are treated as homogeneous responder units. If capability data are available, a compatibility filter can be added, but detailed capability modelling is out of scope. The project does not model fuel, crew fatigue, or equipment.

### 15.4 Human override

The dispatcher can reject the recommended unit and choose another. The override and its stated reason are logged. The agent does not argue with the human or send an alert without confirmation.

### 15.5 Illustrative selection table

The following table is illustrative and is **not experimental data**.

| Candidate | Route assessment | Risk summary | Selected? |
|---|---|---|---|
| Unit A | Shortest route, but it uses an edge with a recent closure report | Reported closure makes the edge impassable; route rejected | No |
| Unit B | Longer route that avoids the reported closure | Below the risk threshold | Yes |
| Unit C | Longest route that avoids the reported closure | Below the risk threshold, but slower | No |

### 15.6 Failure handling

- **No available unit:** abstain and refer.
- **No finite-cost route from any unit:** abstain and refer.
- **All routes above the threshold:** abstain and refer.
- **Conflicting reports affecting the ranking:** abstain and refer.

### 15.7 Scope limitation

The project recommends one unit for one incident. It does not solve multi-incident assignment, fleet optimisation, or resource contention across simultaneous events. Those are out of scope.

---

## 16. Dynamic Replanning and Abstention Strategy

### 16.1 Replanning trigger

The core trigger is a **new closure report that affects the current route**. When such a report arrives, the agent:

1. Updates the risk estimates with the new report.
2. Re-runs A* from the unit's current position to the incident.
3. Compares the revised route with the current route.
4. Presents a replan message to the dispatcher if the route changes or if no safe route remains.
5. Logs the trigger, the old route, the new route, and the human decision.

The agent does not silently switch routes. The dispatcher confirms the change.

### 16.2 Replanning algorithm

P2 uses full replanning from the current position. This is simpler than incremental replanning and adequate for a small graph. D* Lite is an optional extension if time permits; it is not required for the core comparison.

```text
function REPLAN(unit, current_position, goal, reports, current_route):
    update risk estimates from reports
    if current_route is unaffected by the new reports:
        return current_route

    new_route ← A_STAR(graph, current_position, goal, risk_aware_cost, h)

    if new_route is no_path:
        return abstain("no finite-cost route after replanning")

    if cost(new_route) > threshold:
        return abstain("best route cost exceeds threshold")

    return revised_recommendation(new_route)
```

### 16.3 Abstention conditions

The agent abstains and refers to a human when:

- No finite-cost route exists.
- The best route cost exceeds a threshold.
- The incident location cannot be snapped within a set distance.
- Reports conflict.

These conditions are reproduced from the brief. The threshold and snap distance are tuned on the development set only.

### 16.4 Abstention output

An abstention is not an empty response. It includes:

- The reason for abstention.
- The evidence considered (for example, the conflicting reports or the unsnappable location).
- The best available information, if any.
- A recommended human action (for example, "verify the closure report" or "request a location clarification").
- A log record.

No simulated alert is sent without human confirmation.

### 16.5 Correct abstention

The evaluation distinguishes **abstention rate** from **correct-abstention rate**. Abstention rate is the proportion of all cases in which the agent declines to recommend. Correct-abstention rate is the proportion of cases with no passable route in which the agent abstains. A method that abstains on every case would have a high abstention rate but a poor correct-abstention rate relative to the cost of unnecessary referrals. The project reports both.

### 16.6 Safety trade-off

Abstention is a safety mechanism, but it is not free. A false abstention can delay help. The project therefore evaluates both unsafe recommendations and unnecessary abstentions. The goal is not to maximise abstention; it is to avoid unsafe recommendations while remaining useful.

### 16.7 Human referral and override

The dispatcher can:

- Confirm the recommendation.
- Reject it and request another option.
- Override the unit or route.
- Provide local knowledge that the agent does not have.

All decisions are logged. The agent's role is advisory.

---

## 17. Dataset and Geographical Area Selection

### 17.1 Study area

The intended study area is a small area within the Open Cities Accra neighbourhoods of:

- Alogboshie
- Nima
- Akweteman
- Alajo

The final area will be chosen after checking road completeness. The brief does not fix the final boundary, and this report does not invent one. The selection criteria are:

| Criterion | Why it matters |
|---|---|
| Flood relevance | The area should include roads that are plausibly affected by flooding. |
| OSM completeness | Routing requires connected, driveable roads with reasonable attribute coverage. |
| Size | The graph should be small enough for repeated experiments and debugging. |
| Responder access | The area should include or be near plausible responder bases or hospitals. |
| Contiguity | A contiguous area makes snapping and route interpretation easier. |
| Licensing | OSM data must be used under the ODbL. |
| Reproducibility | The extract date and query must be recorded. |

### 17.2 Data sources

| Dataset | Source | Licence | Intended use | Status |
|---|---|---|---|---|
| Road network | OpenStreetMap extract, driveable roads | ODbL 1.0 | Graph for routing | To be downloaded and validated |
| Stations and hospitals | OpenStreetMap points of interest, with documented manual gaps | ODbL 1.0 | Unit start locations | To be checked |
| Travel speeds | Assumed by road class | Project assumption | Edge travel time | To be documented |
| Flood conditions | Synthetic generator | Project-generated | Closures and reports | To be implemented |

### 17.3 Preprocessing

The planned preprocessing steps are:

1. Download the OSM extract for the selected area and record the download date and query.
2. Project the graph to a metric coordinate reference system for distance calculations.
3. Retain driveable roads and build a directed graph with edge length and road class.
4. Check connectivity and document any pruning or isolated components.
5. Attach responder bases and hospitals to the nearest graph nodes.
6. Compute assumed travel times by road class.
7. Validate the graph with automated tests (node and edge counts, CRS, duplicates, connectivity).
8. Save a cached graph file for reproducible experiments.

The exact node and edge counts are **placeholders** until the extract is downloaded. They must not be estimated or invented.

### 17.4 Data-access evidence

The brief requires evidence that the data can be accessed. The team must insert a screenshot or output of the OSM loading script showing:

- The selected area.
- The download date.
- The number of nodes.
- The number of edges.
- A plotted map.

The script and its output must be committed to the repository. This evidence is **outstanding** at the time of writing. The submission checklist tracks it.

### 17.5 Geographic limitations

- OSM completeness varies by neighbourhood. A well-mapped area may not be the most flood-prone area, and a flood-prone area may have sparse mapping.
- OSM positional accuracy and attribute completeness are not guaranteed.
- The graph does not capture narrow passages, temporary obstructions, or informal roads that are not mapped.
- Kofie et al. (2024) found that computed routes can be unsuitable because of narrow passages and flood conditions. The graph alone cannot fully represent those conditions.
- The study area is small, so results are not generalisable to all of Accra.

### 17.6 Station and hospital data

Responder bases and hospitals are needed to define unit start locations. The planned source is OSM points of interest, with completeness checked. Any gaps filled manually will be documented as assumptions in the datasheet. The project does not claim that the resulting list is an authoritative register of emergency facilities.

### 17.7 Travel speeds

Travel speeds are assumed by road class. They are not measured traffic data. The values and their rationale will be documented, and the evaluation will include a $\pm 20\%$ sensitivity check. The speed assumptions affect both the baseline and the proposed method, so the comparison remains internally valid even if the absolute speeds are uncertain.

---

## 18. Synthetic Flood Scenario Generation

### 18.1 Purpose

The generator provides controlled, reproducible flood conditions with hidden ground truth. It allows the team to test routing, replanning, and abstention under different closure patterns and report-noise levels without claiming to reproduce a real flood event.

### 18.2 Design

The generator uses three rainfall intensity levels:

- Low
- Medium
- High

Each road segment has a closure probability that rises with rainfall intensity and proximity to mapped drains and waterways, used as a proxy for low-lying ground. Closures start at random times, and some reopen later. The ground truth records both closure and reopening times. Reports given to the agent are noisy:

- Some closures are missed.
- Some reports are delayed.
- Some reports are false.

Time-decayed risk estimates allow an old closure report to lose weight. The exact treatment of reopening will be documented in the datasheet. The rules, parameters, and seeds will be documented in the datasheet. The generator's ground truth is used only by the outcome simulator, never by the agent.

### 18.3 Proposed scenario matrix

The brief fixes the test-set size at 40 incident locations × 5 flood scenarios = 200 cases, but it does not fix the five scenario labels. The following matrix is a **proposed operationalisation**; the final labels and parameters will be frozen in the datasheet before the test set is generated.

| Scenario | Rainfall intensity | Closure pattern | Report noise | Purpose |
|---|---|---|---|---|
| S1 | Low | Few closures | Low | Clear-route baseline |
| S2 | Medium | Moderate closures | Medium | Typical stressed conditions |
| S3 | High | Many closures | Medium | High-risk conditions |
| S4 | High, sudden onset after dispatch | Closures appear mid-journey | Medium | Replanning stress test |
| S5 | High | Many closures plus conflicting or false reports | High | Abstention and referral stress test |

This matrix is designed to exercise the secondary hypotheses: S4 tests replanning when closures appear after dispatch, and S5 tests the abstain-or-refer rule under unreliable information.

### 18.4 Generator parameters

| Parameter | Description | Status |
|---|---|---|
| Rainfall intensity | Low, medium, or high | Fixed by scenario |
| Susceptibility score | Proximity to mapped drains and waterways, used as a proxy for low-lying ground | To be computed and documented |
| Closure probability | Function of intensity and susceptibility | To be specified in the datasheet |
| Closure start time | Random time during the event | To be specified |
| Reopening probability | Probability that a closed edge reopens | To be specified |
| Report delay | Delay between closure and report | To be specified |
| Miss rate | Probability that a closure is not reported | To be specified |
| False-positive rate | Probability that a passable edge is reported closed | To be specified |
| Report reliability | Weight assigned to a report | To be specified |

No numeric values are fixed in this proposal. They will be specified and documented in the datasheet before the test set is frozen.

### 18.5 Generator algorithm

```text
function GENERATE_SCENARIO(area_graph, intensity, seed):
    rng ← seeded random number generator(seed)
    ground_truth ← empty closure timeline
    reports ← empty report stream

    for each edge e in area_graph:
        s(e) ← susceptibility(e)
        p(e) ← closure_probability(intensity, s(e))
        if rng.random() < p(e):
            start ← sample_start_time(rng)
            end ← sample_reopening_time(rng)
            ground_truth.add(e, start, end)

    for each true closure in ground_truth:
        if rng.random() >= miss_rate:
            report_time ← closure.start + sample_delay(rng)
            reports.add(closure.edge, "closed", report_time, reliability)

    for each passable edge e:
        if rng.random() < false_positive_rate:
            report_time ← sample_report_time(rng)
            reports.add(e, "closed", report_time, reliability)

    return ground_truth, reports
```

The pseudocode is illustrative. The implementation will define the sampling distributions and will be tested for determinism.

### 18.6 Reproducibility

- Every scenario is generated from a recorded seed.
- The generator version is recorded with each run.
- The test set is frozen before the final runs.
- Development and test seeds are disjoint.
- The datasheet records all parameters and distributions.
- The same seed must produce identical ground truth and reports.

### 18.7 Validation

The generator will be validated with sanity checks:

- Closure rates increase with rainfall intensity.
- Closures cluster near mapped drains and waterways.
- Closure start times fall within the event window.
- Reopening times are after closure times.
- Report delays are non-negative.
- Miss rates and false-positive rates match their configured values within sampling error.
- The same seed produces identical output.

These checks test internal consistency, not hydrological realism. The generator is a stress-testing tool, not a flood model.

### 18.8 Limitations

- Synthetic closures are not real events.
- The Ghana Meteorological Agency mainly publishes rainfall as daily totals, which cannot drive minute-level closures (Balstrøm et al., 2024).
- Proximity to drains and waterways is a proxy for low-lying ground, not a hydrodynamic model.
- The generator does not model water depth, flow velocity, or drainage capacity.
- Results therefore describe algorithm behaviour under simulated floods, not accuracy for real Accra floods.
- The generator's parameters are chosen by the team and could inadvertently favour one method. The leakage and sensitivity checks are designed to detect this.

---

## 19. Data Access and Licensing

### 19.1 OpenStreetMap

The road network and points of interest are derived from OpenStreetMap. OpenStreetMap data are licensed under the Open Database License (ODbL) 1.0. The project will:

- Attribute OpenStreetMap contributors in the README, the report, and any map output.
- State the ODbL licence and link to the licence text.
- Keep any shared derived database under the same licence, subject to confirmation of the share-alike interpretation.
- Record the extract date, query, and area boundary.
- Avoid implying that OpenStreetMap endorses the project.

The share-alike treatment of a derived routing graph is a legal detail that the team will confirm. This report does not provide legal advice.

### 19.2 Stations and hospitals

Station and hospital locations are derived from OpenStreetMap points of interest, with any manual gaps documented as assumptions. They are subject to the same ODbL terms. The project does not claim that the list is authoritative or complete.

### 19.3 Synthetic data

The flood scenarios, closure reports, and incident locations are generated by the project. They contain no personal data. The generator code, parameters, and seeds will be documented so that the scenarios can be reproduced.

### 19.4 Data access evidence

The brief requires evidence that the OSM data can be accessed. The evidence must show the selected area, download date, node count, edge count, and a plotted map. This is **outstanding**. The team must insert a screenshot or script output and commit the script and output to the repository.

### 19.5 Data management

- Raw OSM data may be large; the team will decide whether to commit the extract or a reproducible download script plus a cached graph, subject to size and licence constraints.
- The brief's risk table suggests keeping a cached graph file in the repository; this will be done if the file size is reasonable.
- No secrets, credentials, or personal data are used.
- The decision log contains simulated case data only.
- Data and code will be retained for the course assessment period and shared according to course policy.

### 19.6 Licensing summary

| Asset | Licence / status | Attribution requirement | Notes |
|---|---|---|---|
| OSM road network | ODbL 1.0 | © OpenStreetMap contributors | Derived database share-alike to confirm |
| OSM points of interest | ODbL 1.0 | © OpenStreetMap contributors | Completeness to check |
| Synthetic flood scenarios | Project-generated | Cite the project | No personal data |
| Code | To be confirmed | Team decision | No licence file added yet |

---

## 20. Ethical Considerations and Safeguards

### 20.1 Human participants and personal data

The project uses no human participants, interviews, surveys, or personal data. Incident locations are simulated. If reviewer feedback is collected later for the Milestone 4 feedback log, only approved procedures will be used.

### 20.2 Ethics clearance

Ethics clearance is not expected to be needed for public map data and synthetic scenarios. This is an assumption that must be confirmed with the lecturer. The confirmation date and reply are **placeholders**:

- Date: [Insert]
- Reply: [Insert]

The project will not collect human-subject data before confirmation.

### 20.3 Human confirmation

No simulated alert is sent without human confirmation. The agent recommends; the dispatcher decides. This is both a safety safeguard and an accountability mechanism.

### 20.4 Abstention and referral

The agent abstains and refers when:

- No finite-cost route exists.
- The best route cost exceeds the threshold.
- The incident location cannot be snapped within the set distance.
- Reports conflict.

Abstention is a safety feature, but it is not cost-free. The evaluation tracks unnecessary abstentions as well as unsafe recommendations.

### 20.5 No real alerts or emergency numbers

The project does not contact any real emergency service, send real alerts, or use real emergency numbers. All alerts are simulated and labelled as such.

### 20.6 Non-authoritative outputs

Outputs are labelled as non-authoritative decision support. The project does not claim that a recommended route is safe in reality. The synthetic scenarios are not predictions.

### 20.7 False reports

False reports are modelled and tested. The agent's response to false reports is evaluated through abstention, travel time, and safe-arrival metrics. The project does not assume that reports are truthful.

### 20.8 Excluded uses

- Live operational use.
- Replacement of responder judgement.
- Surveillance or military use.
- Any use that presents synthetic results as real flood predictions.

### 20.9 Ethical risk table

| Risk | Affected stakeholders | Safeguard | Residual risk |
|---|---|---|---|
| Unsafe route recommendation | Responders, residents | Risk-aware cost, abstention, human confirmation | Synthetic validation cannot guarantee real safety |
| False confidence in synthetic results | Dispatchers, readers | Clear labelling, limitations, no live use | Readers may overgeneralise |
| OSM coverage bias | Under-mapped communities | Completeness check, documented gaps, area selection criteria | Some areas remain underrepresented |
| Unnecessary abstention | Residents waiting for help | Correct-abstention metric, human override | Trade-off cannot be eliminated |
| Privacy | None (synthetic data) | No personal data | Low |
| Dual use | Public | Decision-support framing, excluded uses | Cannot control all reuse |
| AI over-reliance | Team, readers | Human confirmation, explainability, AI-use log | Human factors not empirically tested |

### 20.10 Accountability

The team is accountable for the code, data, documentation, and claims. Roles are assigned in Section 24. Every member must be able to explain A* and the flood generator. Code review is rotated. The AI-use log records assistance and verification.

---

## 21. Experimental Design and Evaluation Metrics

### 21.1 Design

The evaluation is a paired comparison on a frozen test set. The same road graph, incident locations, flood scenarios, unit fleet, and seeds are used for each method. The primary comparison is B0 against P2. The ablation chain B0 → B1 → P1 → P2 isolates the heuristic, risk-aware costs, and replanning.

### 21.2 Test cases

- **Test set:** 200 cases (40 incident locations × 5 flood scenarios).
- **Development set:** 100 cases with different seeds.
- Case IDs and seeds are frozen and recorded before the final runs.
- The test set is not used for tuning.

The 40 incident locations will be selected to cover the study area, including locations near and far from responder bases and locations in flood-prone and less flood-prone parts of the graph. The exact selection procedure will be documented before the test set is frozen. Failure tests (for example, unsnappable locations) are reported separately and are not used to inflate the primary metric.

### 21.3 Metrics

| Metric | Definition | Unit | Role | Direction |
|---|---|---|---|---|
| Safe-arrival rate | Proportion of cases where the route reaches the incident without entering a truly closed road. | Proportion | Primary | Higher is better |
| Mean travel time of safe arrivals | Average travel time among safe arrivals. | Minutes | Secondary | Lower is better |
| Nodes expanded | Number of graph nodes expanded by the search. | Count | Secondary | Lower is better |
| Replans per trip | Number of replans triggered during a trip. | Count | Secondary | Context-dependent |
| Abstention rate | Proportion of all cases in which the agent abstains. | Proportion | Secondary | Context-dependent |
| Correct-abstention rate | Among cases with no passable route, proportion in which the agent abstains. | Proportion | Secondary | Higher is better |
| Runtime | Wall-clock time per case. | Seconds | Secondary | Lower is better |

### 21.4 Statistical analysis

- Report means with 95% bootstrap confidence intervals.
- Compare B0 and P2 with a paired test across cases.
- Use McNemar's test for the binary safe-arrival outcome.
- Use the Wilcoxon signed-rank test for continuous secondary metrics where appropriate.
- Report effect sizes (for example, risk difference and rank-biserial correlation) alongside p-values.
- Apply a Holm–Bonferroni correction to the secondary metric family.
- Use $\alpha = 0.05$.
- Report the number of cases, exclusions, and any missing data.

The analysis plan is proposed and will be fixed before the final runs. The sample size is fixed by the course milestone; the team will emphasise confidence intervals and effect sizes rather than relying only on statistical significance.

### 21.5 Ablations and sensitivity

| Analysis | What changes | What it tests |
|---|---|---|
| B0 → B1 | Add the heuristic | Effect of goal-directed search on nodes expanded and cost |
| B1 → P1 | Add risk-aware costs | Effect of risk avoidance on safe arrival and travel time |
| P1 → P2 | Add replanning | Effect of replanning when closures appear after dispatch |
| Speed sensitivity | Assumed speeds ±20% | Robustness to speed assumptions |
| Report-noise sensitivity | Vary miss, delay, and false-positive rates | Robustness to information quality |
| $\lambda$ sensitivity | Vary the risk-aversion weight | Sensitivity to risk preference |

### 21.6 Test classes

| Class | Examples | Expected behaviour |
|---|---|---|
| Normal | Clear incident; passable route; no conflicting reports | Recommend a unit and route. |
| Ambiguous | Noisy location; conflicting reports; stale reports | Recommend with caution or abstain and refer. |
| Failure | All routes blocked; location outside the map; likely false report | Abstain and refer with a reason. |

### 21.7 Error analysis

At Milestone 3, the team will log at least five failures and group them by cause. Proposed categories:

- Data and snapping errors.
- Graph or cost-model errors.
- Risk-estimation errors.
- Replanning errors.
- Abstention-rule errors.
- Implementation or reproducibility errors.

Each failure record will include the case ID, seed, inputs, expected behaviour, observed behaviour, and root cause. The error analysis will inform fixes and the final report.

### 21.8 Threats to validity

| Threat | Description | Mitigation |
|---|---|---|
| Internal validity | Implementation bugs or tuning on the test set could distort the comparison. | Unit tests, code review, frozen test set, leakage checks. |
| External validity | Synthetic scenarios and one small area may not generalise. | Explicit limitations; no claims beyond the study. |
| Construct validity | Safe arrival is a proxy for real safety. | Define it precisely; report unsafe recommendations and abstentions separately. |
| Statistical validity | 200 cases may be insufficient for small effects; multiple comparisons increase false positives. | Confidence intervals, effect sizes, Holm–Bonferroni correction. |
| Conclusion validity | A negative result may be overinterpreted. | Report H1 as supported or not supported; avoid claims of failure of the approach in general. |

### 21.9 No results yet

This section specifies a protocol. No experiments have been run. No metric values are reported. Any numeric example elsewhere in this document is labelled illustrative.

---

## 22. Automated Testing Strategy

### 22.1 Test pyramid

| Level | Purpose | Examples |
|---|---|---|
| Unit | Test individual functions and invariants. | Cost function, heuristic, parser, snapper, tie-breaker. |
| Property-based | Test general properties on generated graphs. | Non-negative costs, admissibility, consistency, A* optimality on small graphs. |
| Integration | Test component interactions. | Graph loader + router; report parser + risk estimator; replanner + selector. |
| End-to-end | Run a complete simulated case. | Report → recommendation → confirmation → outcome → log. |
| Regression | Prevent known failures from returning. | Frozen scenarios with expected outcomes. |

### 22.2 Required automated tests

The brief requires at least five automated tests. The project plans at least the following:

| ID | Test | Type | Expected result | Status |
|---|---|---|---|---|
| T1 | The graph loads with the expected node and edge counts. | Unit/integration | Counts match the recorded extract statistics. | Planned |
| T2 | Uniform-cost search and A* return equal cost on a static graph. | Property/integration | Costs are equal within floating-point tolerance. | Planned |
| T3 | A* expands no more nodes than uniform-cost search with an admissible heuristic. | Property | A* expansions ≤ UCS expansions on the test graphs. | Planned |
| T4 | A closed road never appears in a route. | Unit/integration | No recommended route uses an edge with infinite cost. | Planned |
| T5 | No passable route produces abstention. | Integration | A case with a finite safe route yields a recommendation. | Planned |
| T6 | A location outside the map produces referral. | Integration | The agent abstains with a snapping reason. | Planned |
| T7 | The same seed gives identical results. | Reproducibility | Ground truth, reports, routes, and metrics are identical. | Planned |
| T8 | Edge costs are non-negative. | Property | All costs are ≥ 0 or infinity. | Planned |
| T9 | The heuristic is admissible and consistent on random small graphs. | Property | No overestimation; consistency inequality holds. | Planned |
| T10 | Replanning is triggered only by a relevant closure. | Unit | Irrelevant reports do not change the route. | Planned |
| T11 | Unit selection is deterministic. | Unit | Ties resolve by the documented rule. | Planned |
| T12 | The JSONL decision log has the required schema. | Integration | Every record has the required fields. | Planned |
| T13 | Graph data pass validation checks. | Integration | CRS, connectivity, duplicates, and missing values are handled. | Planned |
| T14 | A performance smoke test completes within a documented budget. | Performance | The small graph runs within the budget. | Planned |

The status is "planned" because no implementation exists yet. The checklist records that test evidence is outstanding.

### 22.3 Test fixtures

- A small hand-built graph with a known optimal path.
- A graph with a reported closure that forces a detour.
- A graph with no passable route.
- A graph with a disconnected component.
- A scenario with a conflicting report.
- A scenario with a false-positive report.
- A scenario with a delayed report.

### 22.4 Continuous integration

The planned CI pipeline runs formatting, linting, type checking, and automated tests on every change. The exact tooling will be chosen with the implementation stack. Coverage will be reported, but no arbitrary coverage threshold is fixed in this proposal.

### 22.5 Manual acceptance tests

Before the Milestone 4 demo, the team will run a scripted set of acceptance scenarios:

- A clear route.
- A route affected by a closure.
- A replan after dispatch.
- An unsnappable location.
- A case with no safe route.
- A false report.

The demo will show the recommendation, the human confirmation, and the log.

### 22.6 Test evidence

Test results, logs, and failure analyses will be committed or linked in the final report. At the time of writing, there are no test results.

---

## 23. Data Leakage Prevention

### 23.1 Why leakage matters

The experiment compares methods under uncertainty. If the agent can see the generator's ground truth, or if the test set influences tuning, the comparison is invalid. Leakage could make P2 look better than it is, or make abstention look more accurate than it is. The project therefore treats leakage prevention as a design requirement, not a post-hoc check.

### 23.2 Threat model and controls

| Threat | Description | Control | Verification |
|---|---|---|---|
| Ground-truth leakage | The agent reads the generator's true closures. | Separate modules and interfaces; the agent receives only reports. | Code review; test that generator parameters are not in agent input. |
| Test-set tuning | $\lambda$, thresholds, or features are tuned on the test set. | Tune on the development set only; freeze the test set. | Log tuning runs; compare run manifests. |
| Seed overlap | Development and test cases share seeds. | Disjoint seed lists. | Automated check that seed sets are disjoint. |
| Spatial leakage | The same incident locations are used for tuning and testing. | Reserve test locations; document the split. | Case-list review. |
| Temporal leakage | Replanning uses future closure information. | Only reports available at decision time are used. | Unit test with a delayed report. |
| Log leakage | Ground truth is written into a log that the agent can read. | Separate logs; agent input is read-only and restricted. | Interface review. |
| Metric leakage | The outcome simulator's result is fed back into the agent. | One-way flow from outcome to log, not to agent. | Architecture review. |

### 23.3 Separation of development and test

- Development set: 100 cases, different seeds, used for tuning.
- Test set: 200 cases, frozen before final runs.
- The test set is generated once and hashed or versioned.
- If a bug requires a change, the team documents the change, re-freezes the test set, and reports both runs.
- Test results are not used to select features or thresholds.

### 23.4 Agent–simulator interface

The interface is deliberately narrow. The agent receives:

- The distress report.
- The closure reports available at the decision time.
- The static graph.
- Simulated unit positions and availability.

The agent does not receive:

- The generator's seed.
- The generator's parameters.
- The true closure timeline.
- The outcome simulator's result.

The interface will be code-reviewed, and a test will assert that the agent's input object does not contain ground-truth fields.

### 23.5 Reproducibility

- Every run records the code version, graph version, generator version, seed, and parameters.
- The decision log is append-only.
- The test set is frozen before the final runs.
- The analysis plan is fixed before the final runs.
- Deviations are documented in the final report.

### 23.6 If leakage is found

If leakage is found, the team will:

1. Stop the affected runs.
2. Fix the interface or the tuning procedure.
3. Re-freeze the test set if necessary.
4. Re-run the comparison.
5. Report the incident and the corrected results.

No result will be reported from a run with known leakage.

---

## 24. Sprint Plan and Team Responsibilities

### 24.1 Team roles

| Member | Student ID | Main role | Supporting role |
|---|---|---|---|
| Akuffo Samuel | 22324067 | Agent and System Lead | Checks that the agent never sees generator rules |
| Eugene Eduful | 22383968 | Data and Evaluation Lead | Builds the baseline and runs the ablations |
| Henry Jagoi | 22394283 | Software and Testing Lead | Demo and code review of the planner |
| Francis Akuamoah | 22301634 | Research and Reporting Lead | Error analysis |
| Agyeman Benedict Nana Obeng | 22395054 | Problem and Ethics Lead | Writes the ambiguous and failure test cases |

Roles are proposed and to be confirmed by the team. Every member must be able to explain A* and the flood generator.

### 24.2 Timeline

| Period | Deliverable |
|---|---|
| Thursday, 26 November | Milestone 2: proposal, repository, evidence of data access |
| 27 November – 3 December | Final OSM area; generator v1; uniform-cost search and A* implemented; first unit tests |
| 4 – 10 December | Development and test cases generated and frozen; B0 and B1 runs; datasheet draft; leakage checks |
| By Thursday, 17 December | Milestone 3: baseline code, datasheet, frozen case list, first results, at least five logged failures |
| 18 December – 1 January | P1 and P2, ablations, abstention logic |
| By Friday, 8 January | Milestone 4: working prototype, demo recording, at least five passing tests, feedback log, safety and abstention demo (no in-person session on 7 January) |
| 9 – 13 January | Report, system card, datasheet, contribution and AI-use log, viva rehearsal |
| 14 – 15 January | Final demonstration and individual viva |

### 24.3 Sprint breakdown

| Sprint | Dates | Focus | Primary owner | Exit criteria |
|---|---|---|---|---|
| Sprint 0 | By 26 November | Milestone 2 documentation, repository, data-access evidence | All | Proposal, README, pitch, checklist, repository created; evidence captured or flagged |
| Sprint 1 | 27 November – 3 December | OSM area, generator v1, B0/B1, first tests | Data and Evaluation Lead; Agent and System Lead | Graph loads; B0/B1 pass basic tests; generator produces seeded scenarios |
| Sprint 2 | 4 – 10 December | Development/test cases, B0/B1 runs, datasheet, leakage checks | Data and Evaluation Lead; Software and Testing Lead | Case lists frozen; datasheet draft; leakage checks pass |
| Sprint 3 | By 17 December | Milestone 3: baseline results, error analysis | Research and Reporting Lead; all | Baseline code, datasheet, frozen cases, first results, ≥5 failures logged |
| Sprint 4 | 18 December – 1 January | P1/P2, ablations, abstention | Agent and System Lead; Software and Testing Lead | Risk-aware A* and replanning implemented; ablations run |
| Sprint 5 | By 8 January | Milestone 4: prototype, demo, tests | Software and Testing Lead; all | Working prototype; demo recording; ≥5 passing tests; feedback log |
| Sprint 6 | 9 – 13 January | Final report, system card, viva rehearsal | Research and Reporting Lead; all | Report, system card, datasheet, contribution/AI-use log, rehearsal complete |
| Final | 14 – 15 January | Demonstration and individual viva | All | Demo and viva completed |

### 24.4 Responsibilities matrix

| Area | Lead | Supporting roles |
|---|---|---|
| Agent design and integration | Akuffo Samuel | Henry Jagoi; Eugene Eduful |
| Data pipeline and OSM graph | Eugene Eduful | Akuffo Samuel |
| Baseline and ablations | Eugene Eduful | Henry Jagoi |
| Software engineering and tests | Henry Jagoi | Akuffo Samuel |
| Research, writing, and error analysis | Francis Akuamoah | Agyeman Benedict Nana Obeng |
| Ethics, ambiguous cases, and failure tests | Agyeman Benedict Nana Obeng | Francis Akuamoah |
| Demo and code review | Henry Jagoi | All |
| Leakage checks | Akuffo Samuel | Henry Jagoi; Eugene Eduful |

### 24.5 Team practices

- Weekly team log.
- Code review rotated each week.
- Every member runs the full pipeline at least once.
- Decisions recorded in a shared log or issue tracker.
- No member is the sole owner of a critical component without a backup.
- The team reviews the AI-use log before submission.

---

## 25. Risk Assessment and Mitigation

### 25.1 Project risks

| Risk | Mitigation |
|---|---|
| OSM roads or stations are incomplete in the chosen area | Check coverage first; choose another mapped area; document manual fixes as assumptions |
| Circularity: the agent's risk model mirrors the generator | Hide generator rules; give the agent only noisy, delayed and partial reports; sensitivity tests |
| Computed routes may be unsuitable in real floods (Kofie et al., 2024) | State the limit plainly; claim only simulated results; keep human confirmation |
| Synthetic data limits generalisation | Disclose generator rules; report threats to validity |
| Overlap with existing national systems | Position as route support for a human dispatcher; document current practice in the final report |
| False or conflicting reports | Model and test them; abstain or refer |
| Scope creep (apps, live monitoring, real alerts) | Command-line or notebook demo only; no live monitoring; no real alerts |
| OSMnx or geospatial packages fail to install on a member's machine | Test early; pin versions; keep a cached graph file in the repository |
| One member becomes the only person who understands the code | Rotate code review and demos; all members trace one case in the viva rehearsal |

### 25.2 Additional documentation and submission risks

| Risk | Mitigation | Owner |
|---|---|---|
| Citations contain errors or cannot be verified | Check every reference against its original source; record the verification in the checklist | Research and Reporting Lead |
| Data-access evidence is missing from the submission | Capture the OSM loading output and screenshot before submission; commit the script and output | Data and Evaluation Lead |
| AI-use policy is not followed | Confirm the course policy; maintain `ai_use_log.md`; disclose assistance | Problem and Ethics Lead |
| Placeholders remain in the final submission | Run the placeholder audit in the checklist; assign an owner to each item | Research and Reporting Lead |
| Team roles are not confirmed | Confirm roles at the next team meeting; update the report and README | All |

### 25.3 Residual risks

Even with mitigation, the project retains residual risks:

- Synthetic scenarios may not reflect real flood behaviour.
- OSM data may be incomplete or inaccurate.
- The safe-arrival metric may not capture all aspects of operational safety.
- The sample size may be too small to detect small effects.
- The prototype may not be usable in a real dispatch centre.

These risks are disclosed in the report and do not invalidate the proposed contribution, which is a controlled comparison under documented simulated conditions.

### 25.4 Contingency plans

- **OSM area fails the completeness check:** choose another Open Cities Accra neighbourhood and document the change.
- **Geospatial packages fail:** use a cached graph and pinned versions; reduce the study area if necessary.
- **Generator produces implausible scenarios:** revise the parameterisation, document the change, and re-freeze the test set.
- **P2 cannot be completed:** report P1 results and the replanning design as future work.
- **Team capacity is reduced:** prioritise B0, B1, P1, and the core metrics; defer D* Lite and optional extensions.

---

## 26. References

All references below were supplied in the team brief. The team must verify each entry against its original source before submission. See the submission checklist for verification status. APA 7 style is used; where the brief did not supply a DOI or page range, the entry is left as supplied rather than invented.

Balstrøm, T., Hasholt, B., Allotey, A. N. M., & Gyekye, P. M. (2024). The identification of flood-prone areas in Accra, Ghana using a hydrological screening method. *GeoHazards, 5*(3), 755–779. https://doi.org/10.3390/geohazards5030038

Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems, 65*, 126–139.

Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik, 1*, 269–271.

Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics, 4*(2), 100–107.

Koenig, S., & Likhachev, M. (2002). D* Lite. In *Proceedings of the 18th National Conference on Artificial Intelligence (AAAI-02)* (pp. 476–483). AAAI Press.

Kofie, R. Y., Allotey, A. N.-M., Møller-Jensen, L., & Yiran, G. A. B. (2024). A geospatial perspective of flood risk hotspots, transport networks and emergency response services in Accra, Ghana. *Danish Journal of Geography*. https://doi.org/10.1080/00167223.2024.2354352

Russell, S., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.

Yiran, G. A. B., Oteng Ababio, M., Allotey, A. N. M., Kofie, R. Y., & Møller-Jensen, L. (2024). Spatial analysis of exposure of roads to flooding and its implications for mobility in urban/peri-urban Accra. *ISPRS International Journal of Geo-Information, 13*(4), 111. https://doi.org/10.3390/ijgi13040111

### Citation verification note

The following details require confirmation against the original sources:

- Kofie et al. (2024): volume, issue, and page range were not supplied in the brief.
- Boeing (2017), Dijkstra (1959), and Hart et al. (1968): DOIs were not supplied in the brief.
- All DOI links should be resolved and checked.
- The spelling of author names and the journal title should be checked against the published record.
- The page range for Balstrøm et al. (2024) should be checked.

The project does not claim that these references have been verified.

---

## 27. AI-Use Declaration

### 27.1 Team declaration

The team brief states:

> Brainstorming, structuring and drafting of this proposal were assisted by Claude (Anthropic). The team is responsible for checking every citation against its original source and for the final content. Details are recorded in `ai_use_log.md` in the repository.

### 27.2 Documentation preparation

This Markdown edition of the Milestone 2 documentation was prepared with OpenCode using a DeepSeek model for restructuring, consistency checking, link checking, and quality assurance. The tool worked from the team's supplied brief. It did not generate experimental results, invent citations, or produce implementation code. The team remains responsible for every claim, citation, and placeholder in this document.

### 27.3 What AI assistance was used for

- Organising the brief into the required 27-section report structure.
- Expanding the brief into formal academic prose while preserving its facts, research question, and hypotheses.
- Producing the README, pitch, checklist, and AI-use log from the same source.
- Checking consistency of names, IDs, dates, metrics, and scope across documents.
- Checking internal links and reviewing Mermaid diagram syntax.
- Identifying placeholders and outstanding evidence.

### 27.4 What AI assistance was not used for

- Generating flood data or experimental results.
- Inventing citations, statistics, approvals, or data-access evidence.
- Implementing the search algorithms, flood simulator, or application.
- Making ethical or academic judgements on behalf of the team.

### 27.5 Verification and accountability

Every team member must review the documents before submission. The team must:

- Verify each citation against its original source.
- Confirm the team ID, repository URL, roles, and ethics status.
- Insert the required data-access evidence.
- Confirm that the AI-use declaration matches the course policy.
- Update `ai_use_log.md` with any further AI assistance.

The detailed log is maintained in [`ai_use_log.md`](../ai_use_log.md).

---

## Appendix A. Glossary

| Term | Definition |
|---|---|
| **A*** | A heuristic search algorithm that orders the frontier by $f(n) = g(n) + h(n)$. |
| **Abstention** | The agent declines to recommend a route and refers the case to a human. |
| **Admissible heuristic** | A heuristic that never overestimates the true remaining cost. |
| **B0** | Distance-only uniform-cost search baseline. |
| **B1** | A* on distance with a straight-line heuristic. |
| **Consistent heuristic** | A heuristic satisfying $h(n) \le c(n,n') + h(n')$ for every edge. |
| **Correct-abstention rate** | Among cases with no passable route, the proportion in which the agent abstains. |
| **D* Lite** | An incremental replanning algorithm; optional extension in this project. |
| **Development set** | 100 cases with different seeds, used for tuning. |
| **Frozen test set** | The 200 cases whose IDs and seeds are recorded before the final runs. |
| **Ground truth** | The generator's hidden record of true closures; never visible to the agent. |
| **ODbL** | Open Database License, the licence for OpenStreetMap data. |
| **OSM** | OpenStreetMap. |
| **P1** | A* with risk-aware costs, without replanning. |
| **P2** | A* with risk-aware costs and replanning; the full FloodRoute method. |
| **PEAS** | Performance measure, Environment, Actuators, Sensors. |
| **Safe arrival** | The route reaches the incident without entering a truly closed road. |
| **UCS** | Uniform-cost search. |
