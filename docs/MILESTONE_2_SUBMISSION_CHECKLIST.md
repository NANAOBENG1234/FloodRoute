# Milestone 2 — Submission and Development Checklist

**Project:** FloodRoute — A Human-in-the-Loop Route and Unit Recommender for Dispatch Officers During Accra Floods  
**Course:** DCIT 313 — Artificial Intelligence  
**Milestone:** 2 — Project Proposal and Design  
**Route:** A — Search/Planning Agent  
**Team ID:** `G## (insert team number)`  
**Milestone date:** Thursday, 26 November 2026  
**Last updated:** 8 December 2026  
**Repository:** <https://github.com/NANAOBENG1234/FloodRoute>

**Verdict:** **NOT YET VERIFIED FOR SUBMISSION.** The documentation set is complete as a draft and the development foundation is being established. Required evidence, external confirmations and team sign-off remain outstanding.

### Status labels

| Label | Meaning |
|---|---|
| **Completed** | Done and verified in this repository. |
| **In progress** | Started but not yet verified or committed. |
| **Not started** | No work has begun. |
| **Awaiting confirmation** | Depends on the team, lecturer or repository owner. |
| **Blocked** | Cannot proceed until a stated dependency is resolved. |

---

## 1. Document inventory

| Document | Path | Status | Notes |
|---|---|---|---|
| Milestone 2 proposal | [`docs/DCIT313_Milestone_2_Proposal.md`](DCIT313_Milestone_2_Proposal.md) | **Completed** | 27 required sections plus glossary; design record for Milestone 2. |
| Project specification | [`docs/PROJECT_SPECIFICATION.md`](PROJECT_SPECIFICATION.md) | **Completed** | Implementation-facing requirements, scope, human oversight and open decisions. |
| System architecture | [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) | **Completed** | Components, data boundary, interfaces, sequences and technology posture. |
| Algorithms and decision logic | [`docs/ALGORITHMS.md`](ALGORITHMS.md) | **Completed** | B0, B1, P1, P2, cost model, heuristic, unit selection, replanning and abstention. |
| Data and simulation | [`docs/DATA_AND_SIMULATION.md`](DATA_AND_SIMULATION.md) | **Completed** | Study-area requirements, OSM plan, graph schema, generator and unresolved evidence. |
| Testing and evaluation | [`docs/TESTING_AND_EVALUATION.md`](TESTING_AND_EVALUATION.md) | **Completed** | Test plan, evaluation design, metrics, statistics and leakage controls. |
| Root README | [`README.md`](../README.md) | **Completed** | Project overview, status, structure, technology, contribution and links. |
| Project pitch | [`docs/FloodRoute_Project_Pitch.md`](FloodRoute_Project_Pitch.md) | **Completed** | Three timed versions plus defence notes. |
| AI-use log | [`ai_use_log.md`](../ai_use_log.md) | **Completed** | Assistance record, verification owners and sign-off table. |
| Submission checklist | `docs/MILESTONE_2_SUBMISSION_CHECKLIST.md` | This file | Living status document. |

**Word counts:** omitted deliberately; they change with editing and are not a quality measure.

---

## 2. Completed documentation

### 2.1 Proposal sections

| # | Required section | Status |
|---|---|---|
| 1 | Title page and project identification | **Completed** |
| 2 | Executive summary | **Completed** |
| 3 | Background and problem statement | **Completed** |
| 4 | Problem justification and beneficiaries | **Completed** |
| 5 | Project objectives | **Completed** |
| 6 | Scope, boundaries and exclusions | **Completed** |
| 7 | Related work and literature review | **Completed** |
| 8 | Novelty and research gap | **Completed** |
| 9 | Research question and hypotheses | **Completed**; reproduced verbatim from the brief |
| 10 | Intelligent agent specification using PEAS | **Completed** |
| 11 | System architecture and component descriptions | **Completed** |
| 12 | Agent workflow | **Completed** |
| 13 | Baseline and proposed search algorithms | **Completed** |
| 14 | Risk-aware cost model and heuristic justification | **Completed** |
| 15 | Emergency unit selection | **Completed** |
| 16 | Dynamic replanning and abstention strategy | **Completed** |
| 17 | Dataset and geographical area selection | **Completed** as design; final area and graph statistics outstanding |
| 18 | Synthetic flood scenario generation | **Completed** as design; parameters to be frozen |
| 19 | Data access and licensing | **Completed** as design; evidence outstanding |
| 20 | Ethical considerations and safeguards | **Completed** as design; lecturer confirmation outstanding |
| 21 | Experimental design and evaluation metrics | **Completed** |
| 22 | Automated testing strategy | **Completed**; tests not implemented |
| 23 | Data leakage prevention | **Completed** |
| 24 | Sprint plan and team responsibilities | **Completed**; roles unconfirmed |
| 25 | Risk assessment and mitigation | **Completed** |
| 26 | References | **Completed**; verification outstanding |
| 27 | AI-use declaration | **Completed**; course-policy confirmation outstanding |
| — | Appendix A: Glossary | **Completed** |

### 2.2 README coverage

- [x] Project name and purpose.
- [x] Problem overview and evidence.
- [x] Project objectives and success conditions.
- [x] Scope and limitations.
- [x] Human-in-the-loop operating principle.
- [x] Current project status.
- [x] Repository structure.
- [x] Technology stack and development setup.
- [x] How to contribute.
- [x] Links to the specification, architecture, algorithms, data, testing, proposal, pitch, checklist and AI-use log.
- [x] No claim that the system is implemented, deployed or production-ready.

### 2.3 Implementation-facing documents

| Area required by the development brief | Where covered | Status |
|---|---|---|
| Problem, target users, context | [Specification §2–§3](PROJECT_SPECIFICATION.md#2-problem-statement) | **Completed** |
| Inputs and expected outputs | [Specification §4–§5](PROJECT_SPECIFICATION.md#4-inputs) | **Completed** |
| Goal, success and failure conditions | [Specification §6](PROJECT_SPECIFICATION.md#6-goal-and-success-conditions), [§10](PROJECT_SPECIFICATION.md#10-constraints-and-unacceptable-failure-conditions) | **Completed** |
| Human confirmation and override | [Specification §8](PROJECT_SPECIFICATION.md#8-human-confirmation-rejection-and-override) | **Completed** |
| Abstention and referral | [Specification §9](PROJECT_SPECIFICATION.md#9-abstention-and-referral) | **Completed** |
| Scope and exclusions | [Specification §11](PROJECT_SPECIFICATION.md#11-scope-and-exclusions) | **Completed** |
| Architecture and component interactions | [Architecture](ARCHITECTURE.md) | **Completed** as proposed design |
| B0/B1/P1/P2 and decision criteria | [Algorithms](ALGORITHMS.md) | **Completed** as design |
| Study area, OSM, graph, closures, reports, truth | [Data and Simulation](DATA_AND_SIMULATION.md) | **Completed** as design; no data acquired |
| Test and evaluation methodology | [Testing and Evaluation](TESTING_AND_EVALUATION.md) | **Completed** as methodology |
| Team roster and governance | [README §14](../README.md#14-team-members-and-responsibilities), [Proposal §24](DCIT313_Milestone_2_Proposal.md#24-sprint-plan-and-team-responsibilities) | **Completed**; roles unconfirmed |
| Ethics, limitations and AI use | [Proposal §20](DCIT313_Milestone_2_Proposal.md#20-ethical-considerations-and-safeguards), [§27](DCIT313_Milestone_2_Proposal.md#27-ai-use-declaration), [AI-use log](../ai_use_log.md) | **Completed**; confirmations outstanding |

### 2.4 Pitch

- [x] Version A: elevator pitch, 30–45 seconds.
- [x] Version B: academic pitch, 2–3 minutes.
- [x] Version C: technical pitch, 3–5 minutes.
- [x] Delivery notes and timing.
- [x] Defence questions and suggested answers.
- [x] Claim-discipline table.
- [x] One-page pitch grid.
- [x] References cited in the pitch.

### 2.5 Repository and documentation controls

- [x] Standalone FloodRoute project, separate from the unrelated Muselite repository.
- [x] Local Git repository initialized.
- [x] Documentation branch `docs/milestone-2` created and published with owner approval.
- [x] Development branch `chore/development-foundation` created for this work.
- [x] Python package scaffold, `uv.lock`, Ruff configuration and smoke test added.
- [x] 23 GitHub issues created across four milestones; none assigned.
- [x] No merge into `main`; no `main` branch has been created.
- [x] No collaborators invited, no permissions changed and no issues assigned.
- [x] No secrets, credentials or real emergency data included.
- [x] Placeholders preserved rather than invented.
- [x] Planned functionality distinguished from implemented functionality.
- [x] Illustrative examples labelled as illustrative.
- [x] AI-use log created and linked from the proposal and README.

### 2.6 Documentation validation

| Check | Result |
|---|---|
| Internal links and anchors | Pass in the documentation validation run recorded on 8 December 2026 |
| Heading structure | Pass |
| Mermaid block balance | Pass (manual/structural check) |
| Mermaid rendering on GitHub | **Not verified** |
| Required sections present | Pass |
| Research question and hypotheses verbatim | Pass |
| Team names and IDs consistent | Pass |
| New documents linked from README | Pass |
| Placeholder audit | Pass; remaining placeholders registered in §13 |

---

## 3. Status by work area

| Area | Status | Notes |
|---|---|---|
| Milestone 2 documentation | **Completed** | Complete draft; team review pending. |
| Repository and remote | **Completed** | Public repository; documentation branch pushed. |
| Document link and anchor validation | **Completed** | Local validation; external links not fetched. |
| Development environment | **Completed** | `uv` environment, `uv.lock`, Ruff and pytest smoke test verified on Python 3.13.13. |
| GitHub issue backlog | **Completed** | 23 unassigned issues across four milestones. |
| Study-area selection | **Not started** | Four candidate neighbourhoods; no boundary chosen. |
| OSM acquisition and evidence | **Not started** | No download, counts or plot. |
| Graph loader and preprocessing | **Not started** | Design only. |
| B0 uniform-cost search | **Not started** | Design only. |
| B1 A* | **Not started** | Design only. |
| Flood scenario generator | **Not started** | Design only; parameters unresolved. |
| Risk estimator | **Not started** | Design only. |
| P1 risk-aware A* | **Not started** | Design only. |
| Unit selection | **Not started** | Design only. |
| P2 replanning | **Not started** | Design only. |
| Abstention and human workflow | **Not started** | Design only. |
| Outcome simulator and decision log | **Not started** | Design only. |
| Evaluation harness | **Not started** | Methodology only. |
| Automated tests and CI | **In progress** | Environment smoke test passes; domain tests and CI are not started. |
| Experiments and results | **Not started** | None. |
| Demonstration | **Not started** | None. |
| Final report and artefacts | **Not started** | None. |
| Submission evidence | **Awaiting confirmation** | Depends on the team, data and lecturer. |

---

## 4. Outstanding information

| Item | Where it appears | Owner | Action | Status |
|---|---|---|---|---|
| Team ID | Proposal title page, source note, Section 1; pitch; AI log; this checklist | All | Replace `G## (insert team number)` with the assigned team number. | **Awaiting confirmation** |
| Repository URL or archive name | Proposal; README | All | **Resolved:** <https://github.com/NANAOBENG1234/FloodRoute> | **Completed** |
| Final study area | Proposal §17; README; Data and Simulation §2 | Data and Evaluation Lead | Choose the final area after the road-completeness check; record the boundary. | **Not started** |
| OSM download date | Proposal §17; Data and Simulation §3 | Data and Evaluation Lead | Record the exact date of the extract. | **Not started** |
| OSM node and edge counts | Proposal §17; Data and Simulation §3 | Data and Evaluation Lead | Record the counts from the loading script; do not estimate. | **Not started** |
| OSM data-access evidence | Proposal §17 and §19; Data and Simulation §3 | Data and Evaluation Lead | Capture the script output and a plotted map; commit both. | **Not started** |
| Ethics confirmation date and reply | Proposal §20.2 | Problem and Ethics Lead | Confirm with the lecturer; insert the date and reply. | **Awaiting confirmation** |
| Citation verification | Proposal §26; README; pitch | Research and Reporting Lead | Check every entry against its original source. | **Not started** |
| Team role confirmation | Proposal §24; README §14 | All | Confirm the proposed roles at the next team meeting. | **Awaiting confirmation** |
| AI-use policy | AI-use log §6; proposal §27; README §17 | Problem and Ethics Lead | Confirm the course policy and adjust the declarations if needed. | **Awaiting confirmation** |
| Code licence | README licence section | All | Decide whether to add a code licence; do not imply one exists. | **Not started** |
| OSM share-alike interpretation | Proposal §19; README licence section | Data and Evaluation Lead | Confirm how the derived database will be shared. | **Awaiting confirmation** |
| Repository visibility | This checklist; Architecture §11 | Repository owner | The repository is **public** and the documents contain names and student IDs; confirm this is intended or change visibility. | **Awaiting confirmation** |
| GitHub issues | Repository | Team | Create the unassigned backlog after documentation validation. | **Not started** |

---

## 5. Evidence still required

| Evidence | Purpose | Where to store | Status |
|---|---|---|---|
| OSM loading script | Show how the study-area graph was produced. | `scripts/` or `src/floodroute/graph/` | **Not started** |
| OSM loading output | Show the selected area, download date, node count and edge count. | Repository output file or screenshot in `docs/` | **Not started** |
| Plotted map | Visually confirm the selected area and graph. | `docs/` or `assets/` | **Not started** |
| Cached graph or reproducible download instructions | Support reproducibility and avoid repeated downloads. | `data/` or `scripts/` | **Not started** |
| Generator datasheet | Document flood parameters, seeds and report-noise model. | `docs/` | **Not started** |
| Frozen case list | Record the 200 test cases and 100 development cases before final runs. | `docs/` or `data/` | **Not started** |
| Baseline results | Report B0 and B1 results with metrics. | Results directory or final report | **Not started** |
| Automated test results | Show the required tests and their outcomes. | CI output or `docs/` | **Not started** |
| Error analysis | Log at least five failures and group them by cause. | Final report or `docs/` | **Not started** |
| Demo recording | Show the prototype, recommendation and human confirmation. | Course submission | **Not started** |
| Feedback log | Record reviewer feedback if collected under approved procedures. | `docs/` | **Not started** |
| System card | Summarise intended use, limitations and ethical safeguards. | `docs/` | **Not started** |
| Contribution log | Record individual contributions. | `docs/` | **Not started** |

---

## 6. Items requiring lecturer confirmation

| Item | Why it needs confirmation | Status |
|---|---|---|
| Ethics clearance is not required for public OSM data plus synthetic scenarios | The project assumes no human-subject review is needed; this must be confirmed, not assumed. | **Awaiting confirmation** |
| AI-use policy and declaration format | The course may require a specific disclosure format or restrict certain uses. | **Awaiting confirmation** |
| Whether a preliminary repository link or archive is required for Milestone 2 | The repository link is now available; confirm the required submission format. | **Awaiting confirmation** |
| Whether a screenshot or script output is acceptable as data-access evidence | The brief asks for a screenshot or output; confirm the expected format. | **Awaiting confirmation** |
| Team ID format | The brief uses `G##`; confirm the exact format. | **Awaiting confirmation** |
| Citation style | The report uses APA 7; confirm that this is acceptable. | **Awaiting confirmation** |
| Whether the five flood scenarios must be named in the proposal or can be frozen in the datasheet | The brief fixes the count but not the labels. | **Awaiting confirmation** |

---

## 7. Citation verification

All references were supplied in the team brief. **None has been independently verified.** The team must check each entry against its original source before submission.

| # | Reference | In-text citation | Verification status | Specific checks |
|---|---|---|---|---|
| 1 | Balstrøm et al. (2024) | Balstrøm et al. (2024) | Supplied; not verified | DOI, page range 755–779, author names, journal title. |
| 2 | Boeing (2017) | Boeing (2017) | Supplied; not verified | DOI was not supplied; volume and pages. |
| 3 | Dijkstra (1959) | Dijkstra (1959) | Supplied; not verified | DOI was not supplied; volume and pages. |
| 4 | Hart et al. (1968) | Hart et al. (1968) | Supplied; not verified | DOI was not supplied; volume, issue, pages. |
| 5 | Koenig and Likhachev (2002) | Koenig and Likhachev (2002) | Supplied; not verified | Proceedings title, page range 476–483, publisher. |
| 6 | Kofie et al. (2024) | Kofie et al. (2024) | Supplied; not verified | Volume, issue and page range were not supplied; journal title and DOI. |
| 7 | Russell and Norvig (2021) | Russell and Norvig (2021) | Supplied; not verified | Edition (4th), publisher, year. |
| 8 | Yiran et al. (2024) | Yiran et al. (2024) | Supplied; not verified | DOI, volume 13, issue 4, article 111. |

**Citation–reference pairing:** all eight references in the proposal are cited in the text, and all in-text citations have a reference entry. The pitch cites Balstrøm et al. (2024) and Kofie et al. (2024), and both appear in its short reference list. The README reproduces the full list.

**Action:** resolve every DOI, check every author name and page range, and record the verification date and verifier in this table before submission.

---

## 8. Consistency checks

| Check | Method | Result |
|---|---|---|
| Project title is identical across documents | String comparison | Pass |
| Course, milestone, route and date are consistent | String comparison | Pass |
| Team names and student IDs match the brief | Manual comparison | Pass: five members, five IDs |
| Research question is reproduced verbatim | String comparison | Pass |
| H1, H0 and secondary hypotheses are reproduced verbatim | String comparison | Pass |
| Scope and objectives agree across documents | Manual review | Pass |
| Test-set counts agree: 200 test cases, 40 locations × 5 scenarios, 100 development cases | Manual review | Pass |
| Metrics agree: safe-arrival rate primary; secondary metrics as listed | Manual review | Pass |
| Repository URL is consistent | String comparison | Pass |
| No document claims implementation or results | Manual review and claim audit | Pass |
| Planned features are labelled as planned | Manual review | Pass |
| Placeholders are preserved, not invented | Placeholder audit | Pass |
| README and proposal describe the same scope | Manual review | Pass |
| Pitch and proposal describe the same method | Manual review | Pass |
| New implementation documents match the proposal | Manual review | Pass |

---

## 9. Link validation

| Link | Target | Result |
|---|---|---|
| README → specification | `docs/PROJECT_SPECIFICATION.md` | Pass |
| README → architecture | `docs/ARCHITECTURE.md` | Pass |
| README → algorithms | `docs/ALGORITHMS.md` | Pass |
| README → data and simulation | `docs/DATA_AND_SIMULATION.md` | Pass |
| README → testing and evaluation | `docs/TESTING_AND_EVALUATION.md` | Pass |
| README → proposal | `docs/DCIT313_Milestone_2_Proposal.md` | Pass |
| README → pitch | `docs/FloodRoute_Project_Pitch.md` | Pass |
| README → checklist | `docs/MILESTONE_2_SUBMISSION_CHECKLIST.md` | Pass |
| README → AI-use log | `ai_use_log.md` | Pass |
| Proposal → AI-use log | `../ai_use_log.md` | Pass |
| Pitch → proposal references | `DCIT313_Milestone_2_Proposal.md#26-references` | Pass |
| Proposal table of contents | Section anchors | Pass (automated anchor check) |
| New documents' internal links | Relative files and anchors | Pass (automated anchor check) |
| External DOI and ODbL links | Publisher and OpenStreetMap pages | Not fetched; verify manually |

**Link-check method:** a local script extracted all Markdown links, resolved relative file paths and compared in-page anchors against GitHub-style heading slugs. External links were not fetched and are not claimed to be valid.

---

## 10. Mermaid validation

| Diagram | Location | Syntax review | Render check |
|---|---|---|---|
| Architecture | Proposal §11.3 | Pass (manual) | Not rendered |
| Agent workflow | Proposal §12.2 | Pass (manual) | Not rendered |
| Architecture | README §7 | Pass (manual) | Not rendered |
| Agent workflow | README §6 | Pass (manual) | Not rendered |
| System context | Architecture §2 | Pass (structural) | Not rendered |
| Component architecture | Architecture §3 | Pass (structural) | Not rendered |
| Recommendation sequence | Architecture §7 | Pass (structural) | Not rendered |
| Replanning sequence | Architecture §8 | Pass (structural) | Not rendered |

**Method:** each block was checked for balanced brackets and braces, matched `subgraph`/`end` and `alt`/`end` pairs, valid edge syntax and consistent node identifiers. **Action:** render all diagrams on GitHub or a Mermaid editor and record the result before submission.

---

## 11. Language and formatting QA

| Check | Result | Notes |
|---|---|---|
| Spelling | Manual review | No automated spellchecker was used; proofread once more. |
| Grammar | Manual review | Formal academic register maintained. |
| Heading numbering | Pass | Proposal 1–27 plus Appendix A; README sections 1–18 plus Contributing. |
| Table consistency | Pass | Tables use consistent headers and alignment. |
| Terminology | Pass | UCS, A*, P1, P2, B0, B1, safe-arrival rate, abstention and ground truth are consistent. |
| APA in-text citations | Pass with caveats | Author–date format; all citations have reference entries. |
| APA reference list | Partial | Some volume/page/DOI details were not supplied and are flagged in §7. |
| Markdown links | Pass | Internal links resolved; external links not fetched. |
| Math rendering | Pending | Equations use `$`/`$$`; render check outstanding. |
| Code blocks | Pass | Pseudocode and diagrams are fenced. |
| No decorative clutter | Pass | No badges or unsupported claims. |

---

## 12. Planned-versus-implemented audit

Phrases searched across all documents: "we implemented", "we built", "we achieved", "we deployed", "our results show", "production-ready", "real-time", "first study" and "best algorithm".

| Finding | Context | Verdict |
|---|---|---|
| "not production-ready" | README limitations | Correct: a negative statement. |
| "Do not call the project real-time or deployed" | Pitch delivery notes | Correct: guidance, not a claim. |
| "Why not use real-time weather..." | Pitch defence notes | Correct: scope explanation. |
| "We built / we achieved / our results show" | Pitch claim-discipline table | Correct: examples of what not to say. |
| "not ... real-time closure data" | Proposal §7.1 | Correct: a limitation. |
| "does not claim to be the first study" | Proposal §8.3 | Correct: a disclaimer. |
| "does not claim to be the best algorithm" | Proposal §8.3 | Correct: a disclaimer. |
| "development foundation initialized" | README status | Correct: documentation and scaffold only; no planner. |

**Result:** no document claims that a planning method, simulator, evaluation or application is implemented, deployed or validated by results.

---

## 13. Placeholder register

| Placeholder | Location(s) | Replace with | Owner | Status |
|---|---|---|---|---|
| `G## (insert team number)` | Proposal title page, source note, Section 1; pitch; AI-use log; this checklist | Assigned team number | All | **Awaiting confirmation** |
| `[Insert]` (ethics date) | Proposal §20.2 | Confirmation date | Problem and Ethics Lead | **Awaiting confirmation** |
| `[Insert]` (ethics reply) | Proposal §20.2 | Lecturer reply summary | Problem and Ethics Lead | **Awaiting confirmation** |
| `[Insert course policy reference]` | AI-use log §6 | Course policy reference | Problem and Ethics Lead | **Awaiting confirmation** |
| `[Insert]` (policy confirmation date) | AI-use log §6 | Confirmation date | Problem and Ethics Lead | **Awaiting confirmation** |
| `[Insert]` (policy confirmed by) | AI-use log §6 | Name or role | Problem and Ethics Lead | **Awaiting confirmation** |
| `[Insert]` (sign-off table) | AI-use log §8; this checklist §16 | Member confirmation and date | Each member | **Awaiting confirmation** |

**Resolved placeholders:** the repository URL is now <https://github.com/NANAOBENG1234/FloodRoute>. **Rule:** do not replace a placeholder with an estimate. If the information is unavailable, leave the placeholder and record the dependency here.

---

## 14. Git and repository status

| Item | Status |
|---|---|
| Repository | Public GitHub repository at <https://github.com/NANAOBENG1234/FloodRoute> |
| Local path | `C:\Users\Nana Obeng\Documents\FloodRoute` |
| Published branch | `docs/milestone-2`; default branch on GitHub |
| Documentation commit | `21649d1` — `docs: add FloodRoute Milestone 2 proposal and supporting documentation` |
| Development branch | `chore/development-foundation`; local only, not pushed |
| Remote | `origin` → `https://github.com/NANAOBENG1234/FloodRoute.git` |
| Push of development branch | **Not performed**; requires explicit authorisation |
| Merge into `main` | **Not performed**; no `main` branch created |
| Collaborators or permissions | **Not changed** |
| Issues | **23 created**; all unassigned, across four milestones |
| Working tree | Clean after the foundation commit on the development branch |
| Unrelated repository | Muselite was inspected earlier and left untouched |
| Secrets | None included |
| Large data files | None committed |
| Visibility | **Public** (observed 8 December 2026); confirm intended |

**Git rule:** do not push, merge, open a pull request, invite collaborators or change visibility without explicit owner approval. The development branch must remain local until then.

---

## 15. Submission and development verdict

### 15.1 Milestone 2 documentation

**Status: complete draft.** The proposal, specification, architecture, algorithms, data, testing, README, pitch and AI-use log are written and internally consistent. Link and anchor validation pass; Mermaid rendering is not yet verified.

### 15.2 Milestone 2 submission

**Status: NOT YET VERIFIED FOR SUBMISSION.** The following must be resolved:

1. **Team ID** is inserted.
2. **OSM data-access evidence** is captured and committed: selected area, download date, node count, edge count and plotted map.
3. **Final study area** is chosen and documented.
4. **Ethics confirmation** is obtained from the lecturer and recorded.
5. **Every citation** is verified against its original source.
6. **Team roles** are confirmed.
7. **AI-use policy** is confirmed and the declarations are adjusted if needed.
8. **Repository visibility** is confirmed as intended, given the student IDs in the documents.
9. **Mermaid diagrams** are rendered and checked.
10. **The team has proofread** the final files and signed the AI-use log.

Until these items are complete, the correct description is: **documentation drafted, evidence and confirmations outstanding.**

### 15.3 Development foundation

**Status: complete for the foundation scope.** Documentation, the unassigned issue backlog and the minimal Python environment are in place. No planning algorithm, simulator or evaluation result exists.

---

## 16. Team sign-off

| Member | Student ID | Reviewed proposal and specification | Reviewed architecture, algorithms and data | Reviewed checklist | Date |
|---|---|---|---|---|---|
| Akuffo Samuel | 22324067 | [ ] | [ ] | [ ] | [Insert] |
| Eugene Eduful | 22383968 | [ ] | [ ] | [ ] | [Insert] |
| Henry Jagoi | 22394283 | [ ] | [ ] | [ ] | [Insert] |
| Francis Akuamoah | 22301634 | [ ] | [ ] | [ ] | [Insert] |
| Agyeman Benedict Nana Obeng | 22395054 | [ ] | [ ] | [ ] | [Insert] |

By signing off, each member confirms that they have reviewed the documents, checked the claims in their area of responsibility and accept the final content.
