# R-11 — Demonstration, Final Report and Academic Submission Requirements

**GitHub issue:** [#37](https://github.com/NANAOBENG1234/FloodRoute/issues/37)  
**Proposed primary researcher:** Nana Obeng Agyeman — Group Leader  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — research/verification specification only; no DR-11 submission-format decision is approved

> **Critical evidence boundary:** This report distinguishes public University of Ghana facts, project-repository plans and items requiring lecturer confirmation. It does not present an unverified rubric, deadline, presentation length or handbook requirement as fact.

## 1. Executive summary

The official University of Ghana timetable contains a DCIT313 — Introduction to Artificial Intelligence (Supplementary) entry dated 1 October 2026 and labels the course Level 300. This verifies the code, title and level in that timetable entry; it does not verify the current project marking rubric or the requirements for this team's submission.

The repository contains a detailed team proposal, project specification, architecture, algorithms, data/simulation plan, testing/evaluation plan and submission checklist. Those documents define the team's current project plan; they are not by themselves proof of lecturer-mandated requirements. A 2026/2027 DCIT 313 project handbook was previously referenced in project research, but its source copy is not available in the current repository or accessible project files for line-by-line verification. No current official marking rubric, exact final deadline, required file format, presentation duration or written lecturer confirmation was found in the inspected evidence.

The recommended deliverable is a reproducible academic report plus a demonstrated offline decision-support prototype. Demonstration should distinguish the **minimum working dispatch vertical slice** from the **full P2 replanning demonstration**. The immediate target is the dispatch workflow on a small deterministic local graph; a fully featured 3D environment must not delay proving that vertical slice.

## 2. Verified course and university information

| Claim | Evidence | Status |
|---|---|---|
| Course code/title is DCIT313 — Introduction to Artificial Intelligence | Official University of Ghana timetable entry | **Verified timetable entry** |
| Course is Level 300 | Same official University of Ghana timetable entry | **Verified timetable entry** |
| University timetable contains a DCIT313 course entry | Official UG timetable page for a supplementary exam on 1 October 2026 | **Verified timetable entry only** |
| Specific 2026/2027 project rubric | No official rubric found in inspected public sources or repository | **Not verified** |
| Final report format, page/word count and citation style | Repository proposal uses APA 7; no official current lecturer instruction found | **Not verified as a course requirement** |
| Demo duration, presentation date and viva format | No current official instruction found | **Not verified** |
| Ethics/AI-use declaration format | Project checklist records lecturer confirmation as outstanding | **Not verified** |
| Required system card/model card and datasheet | Mentioned in team project planning/handbook notes; primary source copy unavailable for audit | **Project-reported; verify against handbook/lecturer** |

A publicly shared 2024/2025 course syllabus was found on a third-party document-sharing site, but it is not an official current 2026/2027 source and is not used to assert current requirements. The 2026/2027 handbook referenced in earlier project research must be retrieved from the course's authoritative channel and checked before final submission.

## 3. Evidence hierarchy

Use this hierarchy in the final report:

1. **Official university/lecturer evidence:** current course handbook, Sakai notice, lecturer email/announcement, rubric or signed-off instruction. Describe only after the original is available and verified.
2. **Repository evidence:** committed proposal, issue requirements, project specification and test protocol. These prove the team's documented design, not necessarily what the lecturer mandates.
3. **Research recommendations:** this report's suggested structure, demonstration sequence, diagrams and checklist. Label them recommendations.
4. **Unverified assumptions:** page count, presentation duration, exact submission platform, grading weights, team-ID format and ethics exemption. Leave them as questions until confirmed.

## 4. Recommended final report structure

1. Title page and project/team/course identification.
2. Abstract or executive summary.
3. Introduction, context and problem statement.
4. Research gap and related work.
5. Research question, hypotheses and objectives.
6. Scope, assumptions and exclusions.
7. Study area, graph data, provenance and licensing.
8. Agent/environment specification and system architecture.
9. Synthetic scenario generator, truth/observation separation and report model.
10. Search methods B0/B1/P1/P2 and mathematical justification.
11. Unit selection, replanning, abstention and human confirmation.
12. Implementation and software design, with repository/commit references.
13. Testing strategy and actual test evidence.
14. Experimental design, metrics and statistical methods.
15. Results, uncertainty, ablations and sensitivity analysis.
16. Failure analysis and discussion.
17. Ethics, AI-use disclosure, privacy, licensing and safety boundaries.
18. Limitations, threats to validity and future work.
19. Conclusion.
20. References.
21. Appendices: configuration/seed manifest, scenario datasheet, system/model card, test matrix, selected logs, contribution record and AI-use log.

This is a recommended technical-report structure, not a verified lecturer-mandated template. If the official rubric prescribes another structure, map every criterion to a section and preserve the required ordering.

## 5. Demonstration objectives

The demonstration should prove:
- the local graph loads deterministically;
- a synthetic incident is created;
- at least one simulated responder unit is available;
- a closure report is generated and shown with its availability time;
- the selected search method calculates a route;
- the system explains its route and unit recommendation;
- the simulated dispatcher can confirm, reject or override;
- the final decision and simulated outcome are recorded;
- no real alert or external contact occurs.

The demonstration is not proof of real-world dispatch suitability, hydrological accuracy or operational safety.

## 6. Minimum baseline demonstration — dispatch vertical slice

Recommended sequence:

1. Start the local CLI/application with a versioned configuration.
2. Load a small deterministic hand-built road graph and display its nodes/edges.
3. Create one synthetic flood incident.
4. Mark at least one homogeneous responder unit available.
5. Generate and display a closure report, including event and availability time.
6. Run the selected baseline route search from the unit to the incident.
7. Show the route, objective/cost units, estimated travel time and explanation.
8. Present the recommendation to the simulated dispatcher.
9. Exercise confirm, reject and override paths.
10. Create a local simulated alert draft only after confirmation/validated override.
11. Evaluate the route against hidden truth and append a decision/outcome record.
12. Re-run the same case and demonstrate reproducibility.

This sequence is the immediate prototype target. It is deliberately smaller than the full planned system and should be completed before building a fully featured 3D interface.

## 7. Full P2 demonstration

After the baseline vertical slice works, demonstrate:
- a closure report that affects the active route;
- a report that is irrelevant and causes no replan;
- report delay or conflict and the R-07 handling;
- P2 replanning from the unit's simulated current position;
- revised recommendation version and rationale;
- dispatcher confirmation/rejection/override;
- explicit abstention when no feasible recommendation can be justified;
- hidden-truth outcome evaluation without truth leakage.

B0→B1→P1→P2 should be presented as an ablation sequence only after objective and cost semantics are reconciled. Do not claim the full P2 experiment is complete when only the baseline vertical slice is working.

Phase 2 evacuation guidance and the planned Alajo 3D environment may be shown as a later scope extension, but neither is evidence of a functioning dispatch decision engine by itself.

## 8. Recommended diagrams and tables

| Evidence item | Purpose | Status/requirement |
|---|---|---|
| Study-area map and validated boundary | Establish geography and extraction scope | Requires validated geometry and OSM evidence |
| Road graph example | Explain nodes, directed edges and edge identity | Use a local reproducible graph |
| System architecture diagram | Show module boundaries and trust zones | Recommended |
| Truth/observation boundary diagram | Demonstrate no-leakage architecture | Required for credible methodology |
| Scenario event timeline | Show closure, report creation/availability and decision time | Recommended |
| Agent workflow/state diagram | Show route, abstention and human decision | Recommended |
| P2 replanning sequence | Show trigger and current-position route update | Recommended |
| Metric definition table | Make results interpretable | Required for evaluation claims |
| B0/B1/P1/P2 comparison table | Show what changes at each stage | Recommended |
| Results charts with uncertainty | Show paired outcomes and uncertainty | Only after actual runs |
| Failure-analysis table | Explain unsuccessful cases | Only from recorded failures |
| System/model card and generator datasheet | Document intended use, limitations and synthetic data | Recommended; verify course requirement |

Do not insert fabricated screenshots, maps, test results or performance charts. Label illustrative diagrams and hand-constructed examples.

## 9. Required technical and reproducibility evidence

For every reported implementation/test result, retain repository URL, branch and commit SHA; Python/dependency versions; graph source, acquisition date, licence/attribution, CRS, node/edge counts and digest; generator version, seed manifest, parameter/config digest and case IDs; test command and exact pass/fail summary; per-case logs and outcome records; statistical analysis code/version and output; failure records and corrective commits; and screenshots/recording showing the actual system at the recorded commit.

No result may precede the implementation or run that produced it. If an artifact cannot be reproduced, label it and explain the limitation.

## 10. Presentation outline

A concise presentation can follow this sequence; exact duration and slide count require lecturer confirmation:

1. Problem and Ghana/Accra context.
2. Research question and measurable hypothesis.
3. Scope: synthetic offline prototype and human authority.
4. Study area and graph/data provenance.
5. Architecture and truth/observation separation.
6. B0/B1/P1/P2 methods and controlled ablation.
7. Live minimum dispatch vertical-slice demonstration.
8. P2 replanning and abstention demonstration, if implemented.
9. Evaluation design and actual results, with uncertainty.
10. Failures, limitations, ethics, AI-use and conclusion.

Every team member should be able to explain the project question, graph representation, search/cost assumptions, truth boundary, one failure case and the limits of the results. Do not claim that the presentation length or viva structure above is official.

## 11. Limitations, ethics and claims boundaries

- Synthetic flood/closure data are not observations of real Accra events.
- OSM coverage and geometry limitations must be reported.
- No real emergency-service integration, alert, tracking or public use is permitted.
- Human confirmation is part of the simulation; it does not validate operational usability.
- Do not use personal data or human-subject feedback without the required approval.
- Cite OSM and comply with its licence obligations as determined in R-03.
- Disclose use of ChatGPT, Claude, OpenCode and other assistance accurately under current course policy; human members remain responsible for verification and final work.
- Do not claim that AI tools independently authored, tested or approved the system.
- A negative or inconclusive experimental result is valid.
- No causal or real-world safety claim may be inferred from synthetic tests.

## 12. Submission-readiness checklist

### Course and administration
- [ ] Retrieve and verify the current DCIT 313 2026/2027 handbook/rubric from an authoritative course channel.
- [ ] Confirm exact team ID and member names/IDs.
- [ ] Confirm submission platform, file formats, deadline and naming convention.
- [ ] Confirm presentation date, duration, slide expectations and viva format.
- [ ] Confirm ethics pathway and whether developer-only synthetic work requires any additional declaration.
- [ ] Confirm current AI-use policy and required disclosure format.

### Technical artifact
- [ ] Working local baseline vertical slice.
- [ ] Full P2 path/replanning implemented or explicitly identified as incomplete.
- [ ] Graph/data provenance, licence and validation evidence.
- [ ] Generator datasheet and frozen seed/case manifest.
- [ ] Test output and failure analysis.
- [ ] Actual evaluation results with paired estimates and uncertainty.
- [ ] Reproducibility commands, environment and commit SHA.
- [ ] No live network, external alert or real dispatch functionality.

### Academic report and presentation
- [ ] Every requirement mapped to evidence.
- [ ] All citations checked against original sources.
- [ ] Figures/tables are readable, labelled and sourced.
- [ ] Claims distinguish verified results, assumptions and recommendations.
- [ ] Limitations, ethics, AI-use and contribution records included.
- [ ] All team members review and sign off.
- [ ] Presentation shows a real run from the cited commit.

## 13. Outstanding lecturer-confirmation questions

1. Can the team obtain the current DCIT 313 2026/2027 project handbook and marking rubric, including authoritative version/date?
2. What are the required report format, section order, length/page limit, citation style and file naming convention?
3. What are the exact submission deadline, platform and required repository/archive evidence?
4. What are the required presentation/demo duration, date, slide count and individual viva expectations?
5. Is a functioning software prototype mandatory at final submission, and what is the minimum acceptable demonstration?
6. Is a system/model card and generator datasheet explicitly required, or are they recommended supporting artifacts?
7. What AI-use disclosure format is required, and are there restrictions on ChatGPT, Claude and OpenCode for research, drafting, coding and testing?
8. Does developer-operated simulation using public OSM data and synthetic incidents require an ethics application or written exemption?
9. What team contribution, source-code ownership/licensing and repository-visibility declarations are required?
10. Are the proposed 100 development / 200 test cases, five scenario categories and evaluation metrics acceptable, or must the lecturer approve a different protocol?

Until answered in writing or supported by the official handbook, these remain questions—not course requirements.

## 14. Recommended decision and unresolved questions

**Recommendation:** use the report structure and evidence checklist above as the team's working submission plan; demonstrate the dispatch vertical slice first; present full P2 separately; maintain evidence provenance; and map every final claim to a committed artifact or measured run.

**Unresolved:** official handbook/rubric copy; current submission format/deadline/platform; presentation/viva requirements; ethics pathway; AI-use policy; team ID; final study-area/data evidence; and whether system card/datasheet are mandatory. The official course identity is verified, but current assessment requirements are not fully verified.

## 15. References and source register

1. University of Ghana. *Official timetable: DCIT313 — Introduction to Artificial Intelligence (Supplementary), 1 October 2026; course level 300.* https://sts.ug.edu.gh/timetable/details/DCIT313/2026-10-01
2. University of Ghana, Department of Computer Science. *Undergraduate Programmes* (BSc Information Technology, Level 300; DCIT313 — Introduction to Artificial Intelligence). https://dcs.ug.edu.gh/programmes/665f404432a78958efb7fa3f
3. FloodRoute. (2026). *Milestone 2 — Submission and Development Checklist.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/MILESTONE_2_SUBMISSION_CHECKLIST.md
4. FloodRoute. (2026). *Project Specification.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/PROJECT_SPECIFICATION.md
5. FloodRoute. (2026). *Testing and Evaluation.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/TESTING_AND_EVALUATION.md

**Verification note:** the official UG timetable was checked on 30 December 2026 and the official Department of Computer Science programme listing was independently rechecked on 2 January 2027. Together, these sources support the course code/title and its Level 300 listing; the supplementary timetable entry does not establish current project-assessment requirements. The 2026/2027 project handbook referenced in earlier R-02 work was not available in inspected repository/project files for this review. A third-party-hosted 2024/2025 syllabus was found but is not treated as current official evidence. No rubric, deadline, presentation format or lecturer approval is invented.
