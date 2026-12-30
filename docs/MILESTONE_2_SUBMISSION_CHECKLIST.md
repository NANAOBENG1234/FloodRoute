# Milestone 2 — Submission Checklist

**Project:** FloodRoute — A Human-in-the-Loop Route and Unit Recommender for Dispatch Officers During Accra Floods  
**Course:** DCIT 313 — Artificial Intelligence  
**Milestone:** 2 — Project Proposal and Design  
**Route:** A — Search/Planning Agent  
**Team ID:** G## (insert team number)  
**Date:** Thursday, 26 November 2026

This checklist separates what is **completed** from what is **still outstanding**. It is a working document, not a claim that the milestone is ready. The current verdict is **NOT YET SUBMISSION-READY** because required evidence and confirmations are missing.

---

## 1. Document inventory

| Document | Path | Status | Notes |
|---|---|---|---|
| Milestone 2 proposal | [`docs/DCIT313_Milestone_2_Proposal.md`](DCIT313_Milestone_2_Proposal.md) | Complete draft | 27 required sections plus a glossary; team review required. |
| Root README | [`README.md`](../README.md) | Complete draft | 18 required sections; planned features are labelled. |
| Project pitch | [`docs/FloodRoute_Project_Pitch.md`](FloodRoute_Project_Pitch.md) | Complete draft | Three versions (A, B, C) plus defence notes. |
| AI-use log | [`ai_use_log.md`](../ai_use_log.md) | Complete draft | Team sign-off and course-policy reference outstanding. |
| Submission checklist | `docs/MILESTONE_2_SUBMISSION_CHECKLIST.md` | This file | Working checklist. |

**Word counts (approximate, including tables):** proposal ~16,300; README ~3,900; pitch ~3,100; AI-use log ~700. These counts are informational only.

---

## 2. Completed documentation

### 2.1 Proposal sections

| # | Required section | Status |
|---|---|---|
| 1 | Title page and project identification | Complete |
| 2 | Executive summary | Complete |
| 3 | Background and problem statement | Complete |
| 4 | Problem justification and beneficiaries | Complete |
| 5 | Project objectives | Complete |
| 6 | Scope, boundaries and exclusions | Complete |
| 7 | Related work and literature review | Complete |
| 8 | Novelty and research gap | Complete |
| 9 | Research question and hypotheses | Complete; reproduced verbatim from the brief |
| 10 | Intelligent agent specification using PEAS | Complete |
| 11 | System architecture and component descriptions | Complete |
| 12 | Agent workflow | Complete |
| 13 | Baseline and proposed search algorithms | Complete |
| 14 | Risk-aware cost model and heuristic justification | Complete |
| 15 | Emergency unit selection | Complete |
| 16 | Dynamic replanning and abstention strategy | Complete |
| 17 | Dataset and geographical area selection | Complete; final area and graph statistics outstanding |
| 18 | Synthetic flood scenario generation | Complete; parameters to be frozen in the datasheet |
| 19 | Data access and licensing | Complete; evidence outstanding |
| 20 | Ethical considerations and safeguards | Complete; lecturer confirmation outstanding |
| 21 | Experimental design and evaluation metrics | Complete |
| 22 | Automated testing strategy | Complete; tests not yet implemented |
| 23 | Data leakage prevention | Complete |
| 24 | Sprint plan and team responsibilities | Complete; roles to be confirmed |
| 25 | Risk assessment and mitigation | Complete |
| 26 | References | Complete; verification outstanding |
| 27 | AI-use declaration | Complete; team and course-policy confirmation outstanding |
| — | Appendix A: Glossary | Complete |

### 2.2 README sections

- [x] Project name and description.
- [x] Problem overview.
- [x] Why FloodRoute matters.
- [x] Project objectives.
- [x] Key capabilities, with planned/documented status.
- [x] How the intelligent agent works.
- [x] System architecture, with a Mermaid diagram.
- [x] Search algorithms: UCS, A*, risk-aware planning, replanning, abstention.
- [x] Technology stack, marked as proposed.
- [x] Data sources and OSM attribution.
- [x] Project boundaries and limitations.
- [x] Proposed repository structure, with planned directories labelled.
- [x] Development roadmap.
- [x] Team members and responsibilities.
- [x] Testing and evaluation strategy.
- [x] Research references.
- [x] AI-use declaration.
- [x] Current development status.
- [x] No fake installation or run instructions.
- [x] No claim that the system is production-ready.

### 2.3 Pitch

- [x] Version A: elevator pitch, 30–45 seconds.
- [x] Version B: academic pitch, 2–3 minutes.
- [x] Version C: technical pitch, 3–5 minutes.
- [x] Delivery notes and timing.
- [x] Defence questions and suggested answers.
- [x] Claim-discipline table.
- [x] One-page pitch grid.
- [x] References cited in the pitch.

### 2.4 Repository and documentation controls

- [x] Standalone project directory created outside the unrelated Muselite repository.
- [x] Local Git repository initialized.
- [x] Dedicated documentation branch `docs/milestone-2` created.
- [x] No remote added, no push performed, no merge into `main`.
- [x] No secrets, credentials, or personal data included.
- [x] Placeholders preserved rather than invented.
- [x] Planned functionality distinguished from implemented functionality.
- [x] Illustrative examples labelled as illustrative.
- [x] AI-use log created and linked from the proposal and README.

---

## 3. Outstanding information

| Item | Where it appears | Owner | Action | Status |
|---|---|---|---|---|
| Team ID | Proposal title page, source note, Section 1; pitch; AI log; this checklist | All | Replace `G## (insert team number)` with the assigned team number. | Outstanding |
| Repository URL or archive name | Proposal title page, source note, Section 1; README status table | All | Insert the final repository link or archive name. | Outstanding |
| Final study area | Proposal Section 17; README data sources | Data and Evaluation Lead | Choose the final area after the road-completeness check; record the boundary. | Partially recorded: Alajo parent boundary + Alajo Central experimental-core (project-owner-selected, individual decision 2026-12-30, not team/lecturer approval) recorded in `data/study_area/` and `docs/DATA_AND_SIMULATION.md`. Outstanding: fresh 4-area comparison, justified extraction buffer, route-ready directed graph, independent facility verification, team sign-off, and full Issue #1 acceptance. |
| OSM download date | Proposal Section 17; README data sources | Data and Evaluation Lead | Record the exact date of the extract. | Recorded in `data/study_area/alajo_osm_source_and_validation_manifest.json` / `docs/DATA_AND_SIMULATION.md` (snapshot filename date 2026-12-29; PBF replication timestamp 2026-12-29T21:22:51Z UTC; Geofabrik Ghana extract). |
| OSM node and edge counts | Proposal Section 17; README data sources | Data and Evaluation Lead | Record the counts from the loading script; do not estimate. | Partially recorded: undirected topological screening counts recorded in `data/study_area/alajo_road_network_summary.json` / manifest (not route-ready directed graph counts; one-way/turn/access not fully modelled). Final route-ready graph counts remain outstanding. |
| OSM data-access evidence | Proposal Sections 17 and 19; README status | Data and Evaluation Lead | Capture the script output and a plotted map; commit both. | Partially recorded: source manifest + boundary/road-summary artifacts in `data/study_area/`; loading-script output and plotted map still required. |
| Ethics confirmation date and reply | Proposal Section 20.2 | Problem and Ethics Lead | Confirm with the lecturer; insert the date and reply. | Outstanding |
| Citation verification | Proposal Section 26; README references; pitch references | Research and Reporting Lead | Check every entry against its original source. | Outstanding |
| Team role confirmation | Proposal Section 24; README team table | All | Confirm the proposed roles at the next team meeting. | Outstanding |
| AI-use policy | AI-use log Section 6; proposal Section 27; README Section 17 | Problem and Ethics Lead | Confirm the course policy and adjust the declarations if needed. | Outstanding |
| Code licence | README licence section | All | Decide whether to add a code licence; do not imply one exists. | Outstanding |
| OSM share-alike interpretation | Proposal Section 19; README licence section | Data and Evaluation Lead | Confirm how the derived database will be shared. | Partially recorded: project-owner decision (Agyeman Benedict Nana Obeng, individual decision, 2026-12-30; not team/lecturer approval) applies ODbL 1.0 to the three specified OSM-derived DB artifacts in `data/study_area/` with OSM attribution/provenance retained. Not legal advice. Issue #2 remains open for unrelated governance items. |
| GitHub remote, collaborators, and push | Repository | Group owner | Create or connect the remote only after approval; invite members personally; do not push without permission. | Not performed |

---

## 4. Evidence still required

| Evidence | Purpose | Where to store | Status |
|---|---|---|---|
| OSM loading script | Show how the study-area graph was produced. | `scripts/` or `data/` (planned) | Required |
| OSM loading output | Show the selected area, download date, node count, and edge count. | Repository output file or screenshot in `docs/` | Required |
| Plotted map | Visually confirm the selected area and graph. | `docs/` or `assets/` | Required |
| Committed data-access evidence | Satisfy the brief's evidence requirement. | Repository | Required |
| Cached graph or reproducible download instructions | Support reproducibility and avoid repeated downloads. | `data/` or `scripts/` | Required if size permits |
| Generator datasheet | Document flood parameters, seeds, and report-noise model. | `docs/` | Milestone 3 |
| Frozen case list | Record the 200 test cases and 100 development cases before final runs. | `docs/` or `data/` | Milestone 3 |
| Baseline results | Report B0 and B1 results with metrics. | Final report / results directory | Milestone 3 |
| Automated test results | Show the required tests and their outcomes. | CI output or `docs/` | Milestone 3–4 |
| Error analysis | Log at least five failures and group them by cause. | Final report / `docs/` | Milestone 3 |
| Demo recording | Show the prototype, recommendation, and human confirmation. | Course submission | Milestone 4 |
| Feedback log | Record reviewer feedback if collected under approved procedures. | `docs/` | Milestone 4 |
| System card | Summarise intended use, limitations, and ethical safeguards. | `docs/` | Milestone 4 |
| Contribution log | Record individual contributions. | `docs/` | Milestone 4 |

---

## 5. Items requiring lecturer confirmation

| Item | Why it needs confirmation | Status |
|---|---|---|
| Ethics clearance is not required for public OSM data plus synthetic scenarios | The project assumes no human-subject review is needed; this must be confirmed, not assumed. | Pending |
| AI-use policy and declaration format | The course may require a specific disclosure format or restrict certain uses. | Pending |
| Whether a preliminary repository link or archive is required for Milestone 2 | The brief leaves the repository field as a placeholder. | Pending |
| Whether a screenshot or script output is acceptable as data-access evidence | The brief asks for a screenshot or output; confirm the expected format. | Pending |
| Team ID format | The brief uses `G##`; confirm the exact format. | Pending |
| Citation style | The report uses APA 7; confirm that this is acceptable. | Pending |
| Whether the five flood scenarios must be named in the proposal or can be frozen in the datasheet | The brief fixes the count but not the labels. | Pending |

---

## 6. Citation verification

All references were supplied in the team brief. **None has been independently verified in this documentation pass.** The team must check each entry against its original source before submission.

| # | Reference | In-text citation | Verification status | Specific checks |
|---|---|---|---|---|
| 1 | Balstrøm et al. (2024) | Balstrøm et al. (2024) | Supplied; not verified | DOI, page range 755–779, author names, journal title. |
| 2 | Boeing (2017) | Boeing (2017) | Supplied; not verified | DOI was not supplied in the brief; volume and pages. |
| 3 | Dijkstra (1959) | Dijkstra (1959) | Supplied; not verified | DOI was not supplied in the brief; volume and pages. |
| 4 | Hart et al. (1968) | Hart et al. (1968) | Supplied; not verified | DOI was not supplied in the brief; volume, issue, pages. |
| 5 | Koenig and Likhachev (2002) | Koenig and Likhachev (2002) | Supplied; not verified | Proceedings title, page range 476–483, publisher. |
| 6 | Kofie et al. (2024) | Kofie et al. (2024) | Supplied; not verified | Volume, issue, and page range were not supplied; journal title and DOI. |
| 7 | Russell and Norvig (2021) | Russell and Norvig (2021) | Supplied; not verified | Edition (4th), publisher, year. |
| 8 | Yiran et al. (2024) | Yiran et al. (2024) | Supplied; not verified | DOI, volume 13, issue 4, article 111. |

**Citation-reference pairing:** all eight references in the proposal are cited in the text, and all in-text citations have a reference entry. The pitch cites Balstrøm et al. (2024) and Kofie et al. (2024), and both appear in its short reference list. The README reproduces the full list.

**Action:** resolve every DOI, check every author name and page range, and record the verification date and verifier in this table before submission.

---

## 7. Consistency checks

| Check | Method | Result |
|---|---|---|
| Project title is identical across documents | String comparison | Pass |
| Course, milestone, route, and date are consistent | String comparison | Pass |
| Team names and student IDs match the brief | Manual comparison | Pass: five members, five IDs |
| Research question is reproduced verbatim | String comparison | Pass |
| H1, H0, and secondary hypotheses are reproduced verbatim | String comparison | Pass |
| Scope and objectives agree across documents | Manual review | Pass |
| Test-set counts agree: 200 test cases, 40 locations × 5 scenarios, 100 development cases | Manual review | Pass |
| Metrics agree: safe-arrival rate primary; secondary metrics as listed | Manual review | Pass |
| Dates in the roadmap agree with the brief | Manual review | Pass |
| No document claims implementation or results | Manual review and claim audit | Pass |
| Illustrative examples are labelled | Manual review | Pass |
| Planned features are labelled as planned | Manual review | Pass |
| Placeholders are preserved, not invented | Placeholder audit | Pass |
| README and proposal describe the same scope | Manual review | Pass |
| Pitch and proposal describe the same method | Manual review | Pass |

---

## 8. Link validation

| Link | Target | Result |
|---|---|---|
| README → proposal | `docs/DCIT313_Milestone_2_Proposal.md` | Pass |
| README → pitch | `docs/FloodRoute_Project_Pitch.md` | Pass |
| README → checklist | `docs/MILESTONE_2_SUBMISSION_CHECKLIST.md` | Pass (this file) |
| README → AI-use log | `ai_use_log.md` | Pass |
| Proposal → AI-use log | `../ai_use_log.md` | Pass |
| Pitch → proposal references | `DCIT313_Milestone_2_Proposal.md#26-references` | Pass |
| Proposal table of contents | Section anchors | Pass (automated anchor check) |
| External DOI and ODbL links | Publisher and OpenStreetMap pages | Not fetched; verify manually |

**Link-check method:** a local script extracted all Markdown links, resolved relative file paths, and compared in-page anchors against GitHub-style heading slugs. All internal links resolved after this checklist was created. External links were not fetched and are not claimed to be valid.

---

## 9. Mermaid validation

| Diagram | Location | Syntax review | Render check |
|---|---|---|---|
| Architecture | Proposal Section 11.3 | Pass (manual) | Not rendered |
| Agent workflow | Proposal Section 12.2 | Pass (manual) | Not rendered |
| Architecture | README Section 7 | Pass (manual) | Not rendered |
| Agent workflow | README Section 6 | Pass (manual) | Not rendered |

**Method:** each block was checked for balanced brackets and braces, matched `subgraph`/`end` pairs, valid edge syntax, and consistent node identifiers. An automated Mermaid parser could not be used because the local Node ESM installation failed with a directory-import error. **Action:** open the README and proposal on GitHub (or a Mermaid live editor) and confirm that all four diagrams render before submission.

---

## 10. Language and formatting QA

| Check | Result | Notes |
|---|---|---|
| Spelling | Manual review | No automated spellchecker was used; the team should proofread once more. |
| Grammar | Manual review | Formal academic register maintained. |
| Heading numbering | Pass | Proposal 1–27 plus Appendix A; README 1–18. |
| Table consistency | Pass | Tables use consistent headers and alignment. |
| Terminology | Pass | UCS, A*, P1, P2, B0, B1, safe-arrival rate, abstention, and ground truth are used consistently. |
| APA in-text citations | Pass with caveats | Author–date format; all citations have reference entries. |
| APA reference list | Partial | Some volume/page/DOI details were not supplied in the brief and are flagged in Section 6. |
| Markdown links | Pass | Internal links resolved; external links not fetched. |
| Math rendering | Pending | Equations use `$`/`$$` for GitHub compatibility; render check outstanding. |
| Code blocks | Pass | Pseudocode and diagrams are fenced. |
| No decorative clutter | Pass | No badges or unsupported claims. |

---

## 11. Planned-versus-implemented audit

The following phrases were searched across all documents: "we implemented", "we built", "we achieved", "we deployed", "our results show", "production-ready", "real-time", "first study", and "best algorithm".

| Finding | Context | Verdict |
|---|---|---|
| "not production-ready" | README limitations | Correct: a negative statement. |
| "Do not call the project real-time or deployed" | Pitch delivery notes | Correct: guidance, not a claim. |
| "Why not use real-time weather..." | Pitch defence notes | Correct: scope explanation. |
| "We built / we achieved / our results show" | Pitch claim-discipline table | Correct: examples of what not to say. |
| "not ... real-time closure data" | Proposal Section 7.1 | Correct: a limitation. |
| "does not claim to be the first study" | Proposal Section 8.3 | Correct: a disclaimer. |
| "does not claim to be the best algorithm" | Proposal Section 8.3 | Correct: a disclaimer. |

**Result:** no document claims that the system is implemented, deployed, production-ready, or validated by results. The README's "Key capabilities" table labels planned items as planned, and the "Current development status" table states that no algorithms, simulator, or application exist.

---

## 12. Placeholder register

| Placeholder | Location(s) | Replace with | Owner |
|---|---|---|---|
| `G## (insert team number)` | Proposal title page, source note, Section 1; pitch; AI-use log; this checklist | Assigned team number | All |
| `[Insert link or archive name]` | Proposal title page, source note, Section 1 | Final repository URL or archive name | All |
| `[Insert]` (ethics date) | Proposal Section 20.2 | Confirmation date | Problem and Ethics Lead |
| `[Insert]` (ethics reply) | Proposal Section 20.2 | Lecturer reply summary | Problem and Ethics Lead |
| `[Insert course policy reference]` | AI-use log Section 6 | Course policy reference | Problem and Ethics Lead |
| `[Insert]` (policy confirmation date) | AI-use log Section 6 | Confirmation date | Problem and Ethics Lead |
| `[Insert]` (policy confirmed by) | AI-use log Section 6 | Name or role | Problem and Ethics Lead |
| `[Insert]` (sign-off table) | AI-use log Section 8 | Member confirmation and date | Each member |
| "Placeholders" (status) | README Section 18 | Actual team ID and repository URL | All |

**Rule:** do not replace a placeholder with an estimate. If the information is unavailable, leave the placeholder and record the dependency here.

---

## 13. Git and repository status

| Item | Status |
|---|---|
| Repository | Local Git repository at `C:\Users\Nana Obeng\Documents\FloodRoute` |
| Branch | `docs/milestone-2` |
| Remote | None |
| Push | Not performed |
| Merge into `main` | Not performed |
| Working tree | Initial documentation commit created; team review pending |
| Unrelated repository | The Muselite repository was inspected and left untouched |
| Secrets | None included |
| Large data files | None committed |

**Recommended next Git action:** review the documentation, then commit any revisions on `docs/milestone-2` with a conventional message. Do not add a remote, push, merge, or invite collaborators without the group owner's explicit approval.

---

## 14. Submission readiness verdict

**Status: NOT YET SUBMISSION-READY.**

The documentation set is complete as a **draft**, and the internal consistency, link, and claim audits pass. However, the milestone cannot be declared submission-ready until the following are resolved:

1. **Team ID** is inserted.
2. **Repository URL or archive name** is inserted.
3. **OSM data-access evidence** is captured and committed: selected area, download date, node count, edge count, and plotted map.
4. **Final study area** is chosen and documented.
5. **Ethics confirmation** is obtained from the lecturer and recorded.
6. **Every citation** is verified against its original source.
7. **Team roles** are confirmed.
8. **AI-use policy** is confirmed and the declarations are adjusted if needed.
9. **Mermaid diagrams** are rendered and checked on GitHub or a Mermaid editor.
10. **The team has proofread** the final files and signed the AI-use log.

Until these items are complete, the correct description is: **documentation drafted, evidence and confirmations outstanding.**

---

## 15. Team sign-off

| Member | Student ID | Reviewed proposal | Reviewed README and pitch | Reviewed checklist | Date |
|---|---|---|---|---|---|
| Akuffo Samuel | 22324067 | [ ] | [ ] | [ ] | [Insert] |
| Eugene Eduful | 22383968 | [ ] | [ ] | [ ] | [Insert] |
| Henry Jagoi | 22394283 | [ ] | [ ] | [ ] | [Insert] |
| Francis Akuamoah | 22301634 | [ ] | [ ] | [ ] | [Insert] |
| Agyeman Benedict Nana Obeng | 22395054 | [ ] | [ ] | [ ] | [Insert] |

By signing off, each member confirms that they have reviewed the documents, checked the claims in their area of responsibility, and accept the final content.
