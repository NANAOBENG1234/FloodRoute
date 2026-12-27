# FLOODROUTE — Research and Decision Register

> **Status:** Decision-register updated on 2026-12-24 to record R-02 draft/clarification proposals; updated on 2026-12-26 to record R-03 draft and R-01 draft plus scope-direction reconciliation note; updated on 2026-12-27 to record R-02 submission and group-leader acceptance for research completion, and to finalise DR-03 with the 27 Dec 2026 group-leader-confirmed direction decisions distinguished from pending researcher recommendations; updated again on 2026-12-27 to record submission of the revised R-01 report, its three editable SVG figures and Issue #27 submission comment for group-leader review, with DR-01's amended recommendation and open approval questions. **No project-wide technical decision has been approved.** R-01/R-02/R-03 technical recommendations remain pending; R-02 is accepted for research completion only; R-01 is **SUBMITTED for review — no `RESEARCH ACCEPTED` is recorded and Issue #27 remains open**; DR-01 remains **PENDING — no boundary source, exact buffer distance, incident taxonomy or responder/capability decision is `DECISION APPROVED`**. Lecturer-approved scope direction is recorded only as group-leader confirmation dated 26 Dec 2026 (no lecturer identity/written approval/ethics approval claimed); additional 27 Dec 2026 direction decisions are recorded as group-leader confirmations only.

## A. Project Information

- **Project:** FloodRoute — DCIT313 Introduction to Artificial Intelligence academic project.
- **Repository:** `NANAOBENG1234/FloodRoute` — `https://github.com/NANAOBENG1234/FloodRoute`
- **Purpose of this register:** Provide one traceable record of the eleven pre-implementation research packages (R-01 to R-11), their GitHub research issues, the proposed primary researchers, submission/review/approval states, and the approved project decisions (where and when made) that downstream implementation issues depend on.
- **Workflow:** Research question → **Proposed primary researcher** conducts research and submits a structured report and recommendation → group leader reviews the work (with the group as needed) → the recommendation is discussed and either accepted as research, sent for revision, or left pending → the group records an explicit **approved decision** (or rejection/pending status) with dates, evidence, reasons and limitations in this register → only then may dependent implementation tasks treat that decision as approved project specification. A submitted report or accepted research package does not by itself approve a decision, and creating/accepting an issue never assigns a member on GitHub.
- **Proposed-researcher caveat:** Every primary researcher in this register is a **proposal only**. GitHub issues are intentionally left unassigned pending group leader approval; no member's acceptance of a proposed assignment is assumed or recorded.
- **Current GitHub state at template creation:** Research issues #27–#37 are open, unassigned and have no milestone. The repository has no existing research/planning milestone; no milestone or label was created or changed.

## B. Research Issue Tracker

| Research ID | GitHub issue number | Title | Proposed primary researcher | Submission status | Review status | Approval status | Related implementation issues |
|---|---:|---|---|---|---|---|---|
| R-01 | [#27](https://github.com/NANAOBENG1234/FloodRoute/issues/27) | Research and Recommend the FloodRoute Study Area and Incident Scope | Nana Obeng Agyeman — Group Leader | SUBMITTED (revised report, 3 SVG figures and submission comment on 2026-12-27) | NOT STARTED — pending group-leader review (no `RESEARCH ACCEPTED` recorded) | NOT STARTED — DR-01 decisions PENDING (no `DECISION APPROVED`) | #1, #3, #5, #8, #10 |
| R-02 | [#28](https://github.com/NANAOBENG1234/FloodRoute/issues/28) | Research FloodRoute Ethics, AI-Use, Privacy, Data Governance and Licensing Requirements | Nana Obeng Agyeman — Group Leader | SUBMITTED (report committed and issue comment posted 2026-12-27) | ACCEPTED FOR RESEARCH COMPLETION by group leader 2026-12-27 | DECISION PENDING — institutional/owner confirmations remain outstanding | #2, #25 |
| R-03 | [#29](https://github.com/NANAOBENG1234/FloodRoute/issues/29) | Research Static OpenStreetMap Data Sources, Acquisition and Licensing for FloodRoute | Eugene Eduful — Data/Evaluation Lead | SUBMITTED (finalised report, 3 SVG diagrams and issue comment on 2026-12-27) | ACCEPTED FOR RESEARCH COMPLETION by group leader 2026-12-27 (closure of #29 authorised after verification of acceptance criteria; research acceptance only) | DECISION PENDING — Geofabrik source recommendation NOT approved; exact boundary/buffer, OSM role technical parameters, storage provider/LFS enablement, multi-agency rules and Python 3.12+ metadata update remain pending | #1, #3, #4, #24 |
| R-04 | [#30](https://github.com/NANAOBENG1234/FloodRoute/issues/30) | Research Road-Network Graph Modelling, Travel-Time Estimation and Spatial Data Handling | Henry Jagoi — Software/Testing Lead | NOT STARTED | NOT STARTED | NOT STARTED | #4, #5, #6, #7, #8 |
| R-05 | [#31](https://github.com/NANAOBENG1234/FloodRoute/issues/31) | Research Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute | Akuffo Samuel — Agent/System Lead | NOT STARTED | NOT STARTED | NOT STARTED | #6, #7, #8, #9, #12 |
| R-06 | [#32](https://github.com/NANAOBENG1234/FloodRoute/issues/32) | Research Synthetic Flood, Road-Closure, Incident and Responder Simulation | Eugene Eduful — Data/Evaluation Lead | NOT STARTED | NOT STARTED | NOT STARTED | #8, #10, #17, #18, #19 |
| R-07 | [#33](https://github.com/NANAOBENG1234/FloodRoute/issues/33) | Research Road-Risk Estimation, Report Reliability and Conflicting Information | Francis Akuamoah — Research/Reporting Lead | NOT STARTED | NOT STARTED | NOT STARTED | #9, #12, #13, #14, #15, #16 |
| R-08 | [#34](https://github.com/NANAOBENG1234/FloodRoute/issues/34) | Research FloodRoute Replanning, Responder-Unit Selection, Abstention and Human Confirmation | Akuffo Samuel — Agent/System Lead | NOT STARTED | NOT STARTED | NOT STARTED | #13, #14, #15, #16 |
| R-09 | [#35](https://github.com/NANAOBENG1234/FloodRoute/issues/35) | Research FloodRoute Software Architecture, Module Interfaces and Offline Testing Strategy | Henry Jagoi — Software/Testing Lead | NOT STARTED | NOT STARTED | NOT STARTED | #4, #11, #17, #23, #24 |
| R-10 | [#36](https://github.com/NANAOBENG1234/FloodRoute/issues/36) | Research FloodRoute Evaluation Metrics, Experimental Design and Statistical Analysis | Francis Akuamoah — Research/Reporting Lead | NOT STARTED | NOT STARTED | NOT STARTED | #18, #19, #20, #21, #22 |
| R-11 | [#37](https://github.com/NANAOBENG1234/FloodRoute/issues/37) | Research FloodRoute Demonstration, Final Report and Academic Submission Requirements | Nana Obeng Agyeman — Group Leader | NOT STARTED | NOT STARTED | NOT STARTED | #11, #17, #18, #19, #20, #21, #22, #23 |

**Proposed primary researcher totals:** Nana Obeng Agyeman — 3 (R-01, R-02, R-11); Eugene Eduful — 2 (R-03, R-06); Akuffo Samuel — 2 (R-05, R-08); Henry Jagoi — 2 (R-04, R-09); Francis Akuamoah — 2 (R-07, R-10). Every package has exactly one proposed primary researcher.

## C. Decision Register

The following entries are blank templates: one for each research package. Do not record an approved decision until the research has been reviewed and the group has explicitly decided. `NOT STARTED` / `PENDING` values in this section are not approvals.

### DR-01 — Study Area, Boundary and Simulation Scope (R-01 / #27)

- **Decision ID:** DR-01
- **Related research issue:** R-01 — [#27 Research and Recommend the FloodRoute Study Area and Incident Scope](https://github.com/NANAOBENG1234/FloodRoute/issues/27)
- **Decision question:** Which Accra study area, boundary, buffer, incident taxonomy and responder/resource assumptions should FloodRoute adopt for the approved simulation scope?
- **Research completion status:** **SUBMITTED for group-leader review on 2026-12-27** — revised report `research/submissions/R-01_Study_Area_Alajo_Boundary_and_Simulation_Scope.md`, three editable SVG figures (`research/figures/R01_alajo_experimental_area_boundary.svg`, `R01_incident_and_responder_scope.svg`, `R01_three_workflows_overview.svg`) and Issue #27 submission comment. Review status: **NOT STARTED / pending group-leader review**; **no `RESEARCH ACCEPTED` recorded**; Issue #27 remains **OPEN**. This submission is not an approval.
- **Group-leader-confirmed direction (recorded, not technical approval):** On 26–27 Dec 2026 the group leader reported direction: Alajo, Accra as study locality with a smaller selected experimental area, a distinct core simulation boundary and a larger extraction boundary/buffer (exact core polygon/OSM object/buffer distance unapproved); OSM three combined roles; developer-operated synthetic scenarios with no real participants/integrations; workflows A (evacuate away from hazard), B (travel to selected destination) and C (emergency-response dispatch); B0/B1/P1/P2 preserved as the four methods with only P1/P2 risk-aware; shortest distance, fastest estimated travel time and lowest-risk feasible route kept distinct; NADMO across all incidents, Fire Service for fire, medical/ambulance resources where medical need exists including relevant floods, mixed flood/fire may require all three; Python 3.12+; no initial Spark; hybrid storage with provider not selected. Exact boundary, buffer, taxonomy, rules and parameters remain pending R-01 review/decision. See `docs/PROJECT_SPECIFICATION.md` §11 and R-03 §12.1 for recorded direction wording.
- **Researcher recommendation (revised 2026-12-27; NOT approved):** See R-01 report §§1, 5–8 and 11. Summary (all proposed pending group review/approval): (1) retain Alajo as confirmed locality; (2) adopt **OSM relation 20423074 "Alajo" v1** as the **candidate core simulation boundary source**, reproducible via approved dated snapshot + relation/member-way versions + ring/self-intersection/area validation + GeoJSON SHA-256, with explicit fallback if validation fails; if "smaller experimental area" means a strict sub-polygon inside Alajo, the group must define a reproducible sub-area rule (no verified sub-polygon found — Alajo Central/Quaye Mensah are place nodes only, Alajo North not demonstrated nested); (3) define extraction boundary = core + **smallest evidence-fitted modest buffer** in a metric CRS meeting pre-registered road-continuity/access/3D-context criteria after an approved extract; **exact buffer distance unresolved; 500 m rejected as default**; buffer is not the experimental area or a hazard zone; (4) synthetic bounded incident scope: dispatch categories **INC-01–INC-05** (flood-threatened/affected people; flood-related medical emergency; fire emergency; mixed flood/fire emergency; stranded vehicle/occupants in flood), guidance cases **GUID-01/02** for Workflows A/B, and a separate event/condition layer; one incident per case, mixed = one incident/two hazards; (5) responder scope with distinct **agency, facility, unit, base/staging location, mobile response resource and capability requirement** concepts and minimal qualitative tags (`flood_response`, `fire_response`, `medical_care`, `patient_transport`, `disaster_coordination`, `evacuation_support`); agency relevance per confirmed direction; eligibility separate from ranking; (6) Workflows A/B/C as use cases, B0/B1/P1/P2 preserved as methods, route objectives distinct, Phase 1/Phase 2 metrics distinct, mixed multi-agency demonstration separate from primary baseline pending DR-08/DR-10; (7) explicitly flag homogeneous-unit, flood-only/single-incident/single-unit, Phase 2/3D pending-vs-direction and Python 3.11+ vs 3.12+ conflicts for authorised owners; R-01 edits none of them and acquires no data.
- **Supporting evidence:** R-01 revised report §§1–11 and references [1]–[29]. Directly accessed 26–27 Dec 2026: Owusu Twum & Abubakari (2019) PMC6407457 (historical flood/coping context only, not a map/boundary/incidence rate); human-facing OpenStreetMap metadata pages for relation 20423074 v1 (Alajo, `admin_level=9`, six outer ways, label node 132405342, changeset 181042765 with source tag `Esri World Imagery; AMA`), relation 20423073 v2 (Alajo North, shares way 1497643159), relation 12759089 v7 (Ayawaso Central Municipal District, `admin_level=6`), node 132405342 v7 (`place=suburb`, `wikidata=Q20644914`), place nodes 12806209012/12806209013, inspected ways 1497643164 v1 and 1497643159 v1, changesets 181042765/181094044; OpenAlfa Alajo/Alajo North page metadata (OSM-derived bbox only); HOT Open Cities Accra project/news pages (four-community aggregate outputs only); ACMA/MOFEP/NDPC municipal context documents (no Alajo neighbourhood polygon; ACMA `/about/` re-attempt 403 on 27 Dec); 1001 Smart Cities secondary aggregator not relied on; OSM Wiki boundary=administrative and OSMF/OSM copyright/attribution pages; repository docs, `pyproject.toml`, `uv.lock` and register. KNUST repository URL (HTTP 429) and World Bank PDF URL (HTTP 403) were inaccessible in the earlier pass; no substantive claims made from them. DCIT313 handbook unavailable locally; no handbook clause asserted. No OSM extract, elevation or hydrological data downloaded; polygon geometry/closure/validity/area/perimeter not verified.
- **Alternatives considered:** Candidate areas: Alajo (retained), Alogboshie/Nima/Akweteman (not selected under confirmed direction; no verified boundary/extract comparison performed), multi-neighbourhood/Ayawaso Central municipality (rejected as core, context only). Boundary options: OSM relation 20423074 v1 (recommended candidate source, conditional on approval/validation), official government polygon (unavailable; revisit only if supplied), Alajo North relation 20423073 (rejected as core — adjacent/not demonstrated nested), place-node radius/circle (rejected — arbitrary), manual provisional polygon (fallback only if relation fails and approved), Odaw/Onyasia corridor (rejected as core), municipality/four-community union (rejected as core). Buffer options: no buffer (0 m — not recommended unless validation shows no continuity need), small fixed buffer (candidate lower-bound test only), evidence-fitted smallest-passing modest buffer (recommended rule; exact distance TBD), large/municipality-wide buffer (not recommended), hazard polygon/corridor/rectangle substitutions (rejected). Incident options: flood-only set (insufficient vs confirmed direction; flagged), INC-01–INC-05 + GUID-01/02 + event layer (recommended), broader all-hazard taxonomy (not recommended now), no incidents/closure-only (rejected). Responder options: homogeneous units (preserve as original baseline concept but flagged as insufficient for confirmed multi-agency scope), minimal qualitative capability distinctions (recommended), detailed operational capability/fleet modelling (rejected — out of scope/no real data). Workflows/methods: Workflows A/B/C use cases + preserved B0/B1/P1/P2 methods (recommended mapping, technical rules pending) vs conflating workflows with methods/treating all methods as risk-aware (rejected).
- **Group discussion:** _Pending — no group-leader/group review of the revised R-01 submission is recorded; open approval questions are listed in R-01 report §11.2 (Q1–Q14)._
- **Final approved decision:** _Pending — no decision recorded and no `DECISION APPROVED`. Exact core boundary source/interpretation, extraction buffer distance/criteria, incident taxonomy, responder/capability/eligibility/ranking rules, workflow-objective parameterisation and documentation conflict resolutions remain pending group review and explicit approval._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** Core boundary source/rule not approved; interpretation of "smaller experimental area" (full Alajo relation vs strict sub-polygon) unresolved — no verified sub-polygon; OSM relation/way geometry, ring closure, self-intersection, orientation, area and perimeter unverified (no geometry/extract downloaded; requires approved dated snapshot + validation); relation v1 member ways may change independently — dated snapshot + way versions + hash required; no authoritative government Alajo polygon retrieved (ACMA `/about/` 403 on 27 Dec; KNUST/World Bank URLs unavailable earlier); exact buffer distance and criteria thresholds unresolved (no numeric radius invented; 500 m rejected as default); no OSM extract/elevation raster/hydrological dataset acquired; no road counts, connectivity, facility/drain counts, building/terrain coverage, graph metrics, 3D assets, simulation results or real incident/responder inventories; R-03 source/acquisition/storage/runtime recommendations remain pending (not approved by R-01); established repository conflicts unresolved and not edited by R-01 — homogeneous responder units (`docs/ALGORITHMS.md` §7 line 160; `docs/DATA_AND_SIMULATION.md` §5 lines 110–112; `docs/ARCHITECTURE.md` §12 line 258; `docs/PROJECT_SPECIFICATION.md` §12 line 185; Proposal §15.3 line 858), flood-only/single-incident/single-unit (`docs/PROJECT_SPECIFICATION.md` §10.1 line 139; Proposal §6.1 line 207), Phase 2/3D pending-vs-direction wording (`docs/PROJECT_SPECIFICATION.md` §11 lines 160–168), Python 3.11+ metadata vs confirmed 3.12+ (`pyproject.toml` lines 6/31; `uv.lock`; `docs/ARCHITECTURE.md` §10 line 232); capability eligibility/ranking, multi-agency coordination, scenario parameters, weights/`λ`/thresholds/speeds/seeds, facility/base/safe-destination anchors and Phase 1/2 evaluation metrics all unapproved; DCIT313 handbook not locally accessible; no lecturer identity/written approval/ethics approval claimed; revised R-01 submission not yet reviewed or accepted (`RESEARCH ACCEPTED` not recorded; Issue #27 remains open).
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#1](https://github.com/NANAOBENG1234/FloodRoute/issues/1), [#3](https://github.com/NANAOBENG1234/FloodRoute/issues/3), [#4](https://github.com/NANAOBENG1234/FloodRoute/issues/4), [#5](https://github.com/NANAOBENG1234/FloodRoute/issues/5), [#8](https://github.com/NANAOBENG1234/FloodRoute/issues/8), [#10](https://github.com/NANAOBENG1234/FloodRoute/issues/10). R-01 did not edit or implement any of these; see R-01 §11.3 for each issue's boundary of responsibility.

### DR-02 — Ethics, AI-Use, Privacy, Governance and Licensing (R-02 / #28)

- **Decision ID:** DR-02
- **Related research issue:** R-02 — [#28 Research FloodRoute Ethics, AI-Use, Privacy, Data Governance and Licensing Requirements](https://github.com/NANAOBENG1234/FloodRoute/issues/28)
- **Decision question:** Which academic, ethics, AI-use, privacy/data-minimization, OSM attribution/licensing, code-licence and public-repository governance requirements and controls should FloodRoute adopt and obtain confirmation for, given the clarified FloodRoute concept?
- **Scope-direction evidence (recorded, not technical approval):** Group leader confirmation dated **26 December 2026** that the lecturer approved the FloodRoute scope direction (modeled 3D Alajo environment; Phase 1 dispatch; Phase 2 evacuation guidance; developer-operated simulated scenarios; no real public participants). No lecturer name, written approval, meeting record, ethics approval/exemption, or technical-detail approval is recorded.
- **Researcher recommendation (draft, not approved):** See `research/submissions/R-02_Ethics_AI_Use_Privacy_Data_Governance_and_Licensing.md` (updated and submitted 2026-12-27; group leader accepted the research package for completion). Summary of proposed decisions:
  1. **Proposed 3D modeled Alajo environment (Proposed by group leader; group acceptance pending; lecturer clarification pending).** FloodRoute is intended as a controlled simulation with a modeled 3D representation of Alajo (roads, locations, terrain, incident locations, safe destinations, simulated emergency-response units). Not a live emergency map/service; 3D environment not implemented.
  2. **Two operational phases (Proposed by group leader; group acceptance pending; lecturer clarification pending).** Phase 1: emergency response/dispatch (simulated incident -> AI evaluates simulated units -> recommends unit/resource and route -> reassess/replan on changes -> present recommendation/reasoning). Phase 2: public evacuation guidance (evaluate routes from affected locations to safer destinations; developer-operated simulation only; no real residents receive live instructions). No additional capabilities invented.
  3. **Developer-led simulation testing, no external participants (Proposed by group leader; pending lecturer/University confirmation).** No external participant recruitment, interviews, surveys, or human-subject experiments. Developers operate/test simulated scenarios with simulated data; no real callers/responders/residents. Developer-led functional testing is not human-participant research; any future external participation/real personal data triggers ethics/privacy reassessment. No formal ethics exemption claimed/granted.
  4. **Scenario-generated/configured simulation data (Proposed by group leader; accepted by group pending; lecturer clarification pending where scope changes).** Distinguish geographical reference data (OSM only if adopted, under ODbL), 3D environment/model assets, simulated incidents/hazards, simulated units/represented people, agent-visible incident/road-condition reports, and evaluation-only scenario truth. Exclude Open Cities household-level flood-history layer unless separate permission/licensing/privacy/ethics conditions are established.
  5. **Project ownership intention (Proposed by group leader; pending University/rights-holder/contributor confirmation).** Team intends to retain ownership of FloodRoute original code and project materials rather than voluntarily transfer ownership to University. This is not legally confirmed ownership; University/course policy, contributor rights, and agreements must be checked before any licence/transfer/ownership claim.
  6. **AI assistance as collaborative human-reviewed process (Proposed by group leader; pending group/lecturer confirmation of disclosure format).** Tools identified: ChatGPT (research assistance, analysis, suggestions, drafting where applicable), Claude (research assistance, source discovery, analysis, drafting where applicable), OpenCode (development/repository workflow assistance where applicable). No model versions/dates/prompts/contributions invented; unknown details require confirmation. AI did not independently complete project; humans contribute ideas/research/implementation/review/corrections; suggestions may be accepted/modified/rejected/replaced; group leader makes final direction/approval decisions within authority; team remains responsible for submitted work/sources/code/results.
  7. **Existing governance conditions retained (Proposed by group leader; pending lecturer/owner/University confirmation as applicable).** OSM ODbL attribution/provenance where used; no household-level personal data; minimise repository identifiers; no secrets; no licence added until rights confirmed; Issue #25 exposure review before visibility/history remediation; no live dispatch/real alerts.
- **Supporting evidence:** R-02 report sections 1-11 and references [1]-[18] (handbook, UG ethics policy/ethics unit pages, Ghana DPC Act 843/status pages, OSM copyright/ODbL attribution guidance, UG IP policy page, GitHub docs, UG plagiarism/Turnitin guidance, Open Cities repo metadata observation). Link checks performed 2026-12-24 where reachable; ORID URL unresolved from execution environment and several legal/policy items require human confirmation.
- **Alternatives considered:** See R-02 report (repository exposure options, identifier-handling options, AI declaration options, ethics pathway options, OSM attribution/derived-data handling, licence options, data-scope options including exclusion of household flood-history layer).
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** Scope direction (3D Alajo + two phases + developer-operated simulation, no real public participants) was reported by group leader on 26 Dec 2026 as lecturer-approved direction; no lecturer identity/written approval record is captured here and no ethics approval/exemption is claimed. Technical details remain unapproved: exact boundary/buffer, 3D asset pipeline, OSM role, Phase 2 evaluation design, and any "Spark" meaning/use. Existing spec/docs previously described static OSM road graph and single dispatch workflow; reconciliation is required. UG AI policy full text not retrieved; ethics pathway not confirmed in writing; Act 843 legal status marked unverified by DPC; UG IP policy operative status/ownership application unconfirmed; Open Cities household-layer licence unconfirmed (excluded); Issue #25 exposure review not completed.
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#2](https://github.com/NANAOBENG1234/FloodRoute/issues/2), [#25](https://github.com/NANAOBENG1234/FloodRoute/issues/25).

### DR-03 — Static OSM Data Sources and Acquisition (R-03 / #29)

- **Decision ID:** DR-03
- **Related research issue:** R-03 — [#29 Research Static OSM Data Sources, Acquisition and Licensing for FloodRoute](https://github.com/NANAOBENG1234/FloodRoute/issues/29)
- **Decision question:** Which credible static OSM extract source, local file format, boundary/buffer application, acquisition/provenance procedure, integrity checks, storage tier, runtime and licensing/attribution approach should FloodRoute adopt for the modeled 3D Alajo environment without runtime network dependence?
- **Scope-direction and group-leader-confirmed decisions recorded 26–27 December 2026 (direction confirmations, NOT approved technical specifications):** Group leader confirmed on 26 Dec 2026 the lecturer-approved scope direction (modeled 3D Alajo environment; Phase 1 simulated emergency dispatch/unit-resource selection/route planning and replanning; Phase 2 simulated evacuation guidance toward safer destinations; developer-operated simulated scenarios; no real public participants). Group leader confirmed on **27 December 2026**: (1) Alajo, Accra locality with a smaller selected experimental area, a core simulation boundary and a larger extraction boundary/buffer (**exact polygon, OSM relation ID, core extent and buffer distance NOT approved**); (2) OSM's three combined roles — geographical reference for the modeled 3D environment, real road geometry, and routing-graph substrate; (3) map-based 3D layers — roads, junctions, selected buildings, landmarks, terrain/elevation, rivers, drains, waterways, incident/hazard areas, emergency facilities and safe destinations; (4) Workflow A "evacuate away from an incident" (person position, incident/affected area, nearby roads/closures/risks, fast safe route away, safe destination outside unsafe area/buffer, alternatives if unsafe/unreachable), Workflow B "travel towards selected destination" under flood/fire/heavy-rain (closed vs passable-hazardous distinguished, exclude impassable, extra risk/travel cost, safest practical route, replan on new events), and the emergency-response workflow (locate/classify/severity → agencies/resources → mapped bases → select units/routes → simulated arrival/response); (5) distinct objectives — shortest distance, fastest estimated travel time, lowest-risk feasible route; not ordinary shortest-path navigation; (6) multi-agency resources — NADMO across all incident types, Fire Service for fire, ambulances/hospitals/medical personnel when medical need exists incl. relevant floods, mixed flood/fire may require all three; distinguish agency, facility, unit/base and mobile response resource (hospital = facility; ambulance = mobile resource); no real integrations/participants; (7) preserve B0 Uniform-Cost Search, B1 A* admissible heuristic, P1 Risk-aware A*, P2 Event-triggered replanning — three workflows are use cases, not replacements; do not claim all four are risk-aware; no invented numerical weights/radii/thresholds/speeds; (8) Python 3.12+; Apache Spark excluded from the initial implementation (small local graph + NetworkX insufficient justification; reconsider only on measured need); (9) hybrid storage — ordinary Git for source/docs/tests/config/small synthetic datasets/manifests/provenance/checksums/reproduction scripts/small SVG figures, Git LFS conditionally for selected large derived geographic datasets/assets only after quota/bandwidth/team access/file-size checks, separate approved storage for very large raw OSM extracts (**provider NOT selected; no paid service/costs assumed**), with GitHub retaining acquisition instructions/source URL/timestamp/size/checksum/licence/reproducible processing instructions. No lecturer identity, written approval, meeting record, ethics approval/exemption or technical-detail approval is recorded.
- **Researcher recommendation (draft, NOT approved):** See `research/submissions/R-03_Static_OSM_Data_Sources_Acquisition_and_Licensing.md` (finalised 2026-12-27, §§1–15, references [1]–[28]) and three editable illustrative SVG diagrams in `research/figures/` (`R03_geographic_data_and_offline_pipeline.svg`, `FloodRoute_three_workflow_wireframe.svg`, `R03_hybrid_data_storage_architecture.svg`). Summary of **pending** recommendations: use **Geofabrik Ghana dated `.osm.pbf` snapshot as the preferred source (NOT approved)**; keep BBBike custom extract as fallback/cross-check; avoid Planet as primary. Preserve raw source unchanged (URL/date/acquisition timestamp/SHA-256/size); extract approved buffered polygon locally with Osmium (`complete_ways`); construct local graph with OSMnx 2.2.0 `graph_from_pbf()` in Python 3.12+; retain disconnected components during initial validation; contextual relief candidate Copernicus DEM GLO-30 30 m DSM (DSM ≠ bare-earth DTM; no hydraulic model); edge attributes as operational hazard contract (closed / passable-hazardous / unaffected; no invented values); apply ODbL attribution and assess derived-database/produced-work obligations including 3D/model-derived outputs; hybrid storage workflow subject to approvals. No runtime downloads, OSMnx online download helpers, Overpass or external APIs.
- **Supporting evidence:** R-03 report §§1–15 and references [1]–[28] (Geofabrik, BBBike, OSMF copyright/attribution and Produced Work guideline, OSM PBF format and `Key:height`, Osmium docs, OSMnx 2.2.0 docs/PyPI, Copernicus DEM COP-DEM, NASA SRTM 1 arc-second Global, Ghana Hydrological Authority, GitHub large-file limits and LFS billing, and repository-internal docs/config inspection). Official pages accessed 27 Dec 2026. Repo-checked against `docs/PROJECT_SPECIFICATION.md`, `docs/DATA_AND_SIMULATION.md`, `docs/ALGORITHMS.md`, `docs/ARCHITECTURE.md`, `docs/TESTING_AND_EVALUATION.md`, `docs/DCIT313_Milestone_2_Proposal.md`, `pyproject.toml`, `uv.lock`, R-01/R-02 reports, Issues #27/#28/#29. DCIT313 Semester Project Handbook 2026/2027 not locally accessible; no handbook claim asserted.
- **Alternatives considered:** Geofabrik Ghana PBF (recommended, not approved), BBBike custom extract (fallback/cross-check), OSM Planet dataset (not justified); Copernicus DEM GLO-30 vs NASA SRTM 1 arc-second (contextual DSM candidates; no DTM/hydraulic model); buffer vs hazard polygon vs edge attributes (edge attributes recommended as operational contract); ordinary Git vs conditional Git LFS vs separate approved raw storage; Python 3.12+ with OSMnx 2.2.0 vs Python 3.11+ fallback; Spark deferred vs included initially (excluded initially per group-leader confirmation).
- **Documented conflicts to resolve before implementation:** `docs/ALGORITHMS.md` §7 and `docs/DATA_AND_SIMULATION.md` §5 specify homogeneous responder units, conflicting with the 27 Dec group-leader-confirmed multi-agency capability distinctions; `pyproject.toml` declares `requires-python = ">=3.11"` and Ruff `target-version = "py311"` (mirrored by `uv.lock` and `docs/ARCHITECTURE.md`), conflicting with the confirmed Python 3.12+ direction. R-03 does **not** edit these files.
- **Group discussion:** 26–27 December 2026 direction confirmations recorded above from the group leader; full group discussion and formal approval of source, boundary, storage and runtime decisions remain _Pending_. Group leader accepted R-03 research completion and authorised closure of Issue #29 only after verification of acceptance criteria; this does not approve technical decisions.
- **Final approved decision:** _Pending — no project-wide technical decision recorded. In particular, the Geofabrik Ghana PBF source recommendation is NOT marked fully approved._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** R-01 exact Alajo boundary, OSM relation ID, core extent and buffer distance not approved; no OSM extract, elevation raster or hydrological dataset acquired/inspected; no road counts/completeness measured; OSM, building height, waterway and drain completeness unverified; DSM vs DTM difference and absence of any hydraulic model must be preserved in downstream work; hazard/risk formula, weights, radii, thresholds, speeds and multi-agency eligibility/ranking unresolved; `docs/ALGORITHMS.md` §7 homogeneous-units conflict and `pyproject.toml`/`uv.lock` Python 3.12+ mismatch unresolved; ODbL share-alike interpretation for derived databases/3D assets pending R-02/owner confirmation; LFS not enabled and separate raw-storage provider not selected; DCIT313 handbook not locally accessible. All 3D map and workflow diagrams are illustrative design concepts, not verified maps or screenshots.
- **Decision owner:** Group leader — _technical decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#1](https://github.com/NANAOBENG1234/FloodRoute/issues/1), [#3](https://github.com/NANAOBENG1234/FloodRoute/issues/3), [#4](https://github.com/NANAOBENG1234/FloodRoute/issues/4), [#24](https://github.com/NANAOBENG1234/FloodRoute/issues/24).

### DR-04 — Road-Network Graph Modelling and Spatial Handling (R-04 / #30)

- **Decision ID:** DR-04
- **Related research issue:** R-04 — [#30 Research Road-Network Graph Modelling, Travel-Time Estimation and Spatial Data Handling](https://github.com/NANAOBENG1234/FloodRoute/issues/30)
- **Decision question:** Which directed graph representation, road-class/access rules, length/travel-time formula and assumptions, missing/invalid-speed policy, CRS, snapping rules and graph-validation checks should FloodRoute implement?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#4](https://github.com/NANAOBENG1234/FloodRoute/issues/4), [#5](https://github.com/NANAOBENG1234/FloodRoute/issues/5), [#6](https://github.com/NANAOBENG1234/FloodRoute/issues/6), [#7](https://github.com/NANAOBENG1234/FloodRoute/issues/7), [#8](https://github.com/NANAOBENG1234/FloodRoute/issues/8).

### DR-05 — Uniform-Cost Search, A* and Heuristics (R-05 / #31)

- **Decision ID:** DR-05
- **Related research issue:** R-05 — [#31 Research Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute](https://github.com/NANAOBENG1234/FloodRoute/issues/31)
- **Decision question:** Which exact B0/B1 definitions, cost objectives and units, admissible/consistent heuristic rules, deterministic tie-breaking, no-path behaviour and correctness tests should FloodRoute adopt, and how will the distance-versus-travel-time objective conflict be resolved?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#6](https://github.com/NANAOBENG1234/FloodRoute/issues/6), [#7](https://github.com/NANAOBENG1234/FloodRoute/issues/7), [#8](https://github.com/NANAOBENG1234/FloodRoute/issues/8), [#9](https://github.com/NANAOBENG1234/FloodRoute/issues/9), [#12](https://github.com/NANAOBENG1234/FloodRoute/issues/12).

### DR-06 — Synthetic Flood, Closure, Incident and Responder Simulation (R-06 / #32)

- **Decision ID:** DR-06
- **Related research issue:** R-06 — [#32 Research Synthetic Flood, Road-Closure, Incident and Responder Simulation](https://github.com/NANAOBENG1234/FloodRoute/issues/32)
- **Decision question:** Which synthetic incident/responder/flood/closure generation rules, event-timing model, difficulty categories, seed/reproducibility strategy, hidden-truth separation, observation schema, validation rules and example scenarios should FloodRoute use?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#8](https://github.com/NANAOBENG1234/FloodRoute/issues/8), [#10](https://github.com/NANAOBENG1234/FloodRoute/issues/10), [#17](https://github.com/NANAOBENG1234/FloodRoute/issues/17), [#18](https://github.com/NANAOBENG1234/FloodRoute/issues/18), [#19](https://github.com/NANAOBENG1234/FloodRoute/issues/19).

### DR-07 — Road-Risk Estimation, Reliability and Conflicts (R-07 / #33)

- **Decision ID:** DR-07
- **Related research issue:** R-07 — [#33 Research Road-Risk Estimation, Report Reliability and Conflicting Information](https://github.com/NANAOBENG1234/FloodRoute/issues/33)
- **Decision question:** Which operational road-risk definition and bounded scale, report reliability/freshness model, conflict-resolution rule and P1 edge-cost integration should FloodRoute adopt, and how will the multiplicative-versus-additive formula conflict be resolved?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#9](https://github.com/NANAOBENG1234/FloodRoute/issues/9), [#12](https://github.com/NANAOBENG1234/FloodRoute/issues/12), [#13](https://github.com/NANAOBENG1234/FloodRoute/issues/13), [#14](https://github.com/NANAOBENG1234/FloodRoute/issues/14), [#15](https://github.com/NANAOBENG1234/FloodRoute/issues/15), [#16](https://github.com/NANAOBENG1234/FloodRoute/issues/16).

### DR-08 — Replanning, Unit Selection, Abstention and Human Confirmation (R-08 / #34)

- **Decision ID:** DR-08
- **Related research issue:** R-08 — [#34 Research FloodRoute Replanning, Responder-Unit Selection, Abstention and Human Confirmation](https://github.com/NANAOBENG1234/FloodRoute/issues/34)
- **Decision question:** Which replanning triggers and report-relevance criteria, current-position representation, unit eligibility/ranking/tie-breaking rules, abstention conditions, human-review information, confirm/reject/override workflow, simulated-alert gating and logging requirements should FloodRoute adopt?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#13](https://github.com/NANAOBENG1234/FloodRoute/issues/13), [#14](https://github.com/NANAOBENG1234/FloodRoute/issues/14), [#15](https://github.com/NANAOBENG1234/FloodRoute/issues/15), [#16](https://github.com/NANAOBENG1234/FloodRoute/issues/16).

### DR-09 — Architecture, Module Interfaces and Offline Testing Strategy (R-09 / #35)

- **Decision ID:** DR-09
- **Related research issue:** R-09 — [#35 Research FloodRoute Software Architecture, Module Interfaces and Offline Testing Strategy](https://github.com/NANAOBENG1234/FloodRoute/issues/35)
- **Decision question:** Which module tree, module responsibilities, shared data models/interfaces, configuration/error/logging approach, offline-enforcement strategy, unit/integration/end-to-end test plan and integration/branch controls should FloodRoute adopt?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#4](https://github.com/NANAOBENG1234/FloodRoute/issues/4), [#11](https://github.com/NANAOBENG1234/FloodRoute/issues/11), [#17](https://github.com/NANAOBENG1234/FloodRoute/issues/17), [#23](https://github.com/NANAOBENG1234/FloodRoute/issues/23), [#24](https://github.com/NANAOBENG1234/FloodRoute/issues/24).

### DR-10 — Evaluation Metrics, Experimental Design and Statistical Analysis (R-10 / #36)

- **Decision ID:** DR-10
- **Related research issue:** R-10 — [#36 Research FloodRoute Evaluation Metrics, Experimental Design and Statistical Analysis](https://github.com/NANAOBENG1234/FloodRoute/issues/36)
- **Decision question:** Which primary/secondary questions and hypotheses, metric definitions/units, B0-versus-P2 and ablation designs, scenario/seed and frozen-test procedures, statistical analysis methods, sensitivity/failure frameworks and reproducibility evidence should FloodRoute adopt?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#18](https://github.com/NANAOBENG1234/FloodRoute/issues/18), [#19](https://github.com/NANAOBENG1234/FloodRoute/issues/19), [#20](https://github.com/NANAOBENG1234/FloodRoute/issues/20), [#21](https://github.com/NANAOBENG1234/FloodRoute/issues/21), [#22](https://github.com/NANAOBENG1234/FloodRoute/issues/22).

### DR-11 — Demonstration, Final Report and Submission Requirements (R-11 / #37)

- **Decision ID:** DR-11
- **Related research issue:** R-11 — [#37 Research FloodRoute Demonstration, Final Report and Academic Submission Requirements](https://github.com/NANAOBENG1234/FloodRoute/issues/37)
- **Decision question:** Which verified course/lecturer requirements, recommended report structure, minimum baseline and full P2 demonstrations, required diagrams/tables/evidence, presentation outline, limitations/ethics documentation and submission/reproducibility checklist should FloodRoute follow?
- **Researcher recommendation:** _Pending research submission._
- **Supporting evidence:** _Pending._
- **Alternatives considered:** _Pending._
- **Group discussion:** _Pending._
- **Final approved decision:** _Pending — no decision recorded._
- **Reason for approval:** _Pending._
- **Outstanding limitations:** _Pending._
- **Decision owner:** Group leader — _decision not yet recorded_.
- **Approval date:** _Pending._
- **Related implementation issues:** [#11](https://github.com/NANAOBENG1234/FloodRoute/issues/11), [#17](https://github.com/NANAOBENG1234/FloodRoute/issues/17), [#18](https://github.com/NANAOBENG1234/FloodRoute/issues/18), [#19](https://github.com/NANAOBENG1234/FloodRoute/issues/19), [#20](https://github.com/NANAOBENG1234/FloodRoute/issues/20), [#21](https://github.com/NANAOBENG1234/FloodRoute/issues/21), [#22](https://github.com/NANAOBENG1234/FloodRoute/issues/22), [#23](https://github.com/NANAOBENG1234/FloodRoute/issues/23).

## D. Approval States

Use these distinct states consistently for research submission/review/approval tracking. A state must never be set to an advanced value without the corresponding evidence and group leader action.

| State | Meaning |
|---|---|
| **NOT STARTED** | Research package has been defined but work has not begun; no submission received. |
| **RESEARCH IN PROGRESS** | Proposed researcher has started the research; no complete submission yet. |
| **SUBMITTED** | Required submission report and submission comment have been provided on the issue. |
| **UNDER REVIEW** | Group leader/reviewers are assessing the submission against the issue's acceptance criteria and review checklist. |
| **REVISION REQUIRED** | Review identified gaps; researcher must revise and resubmit. |
| **RESEARCH ACCEPTED** | Group leader has accepted the research work as complete; this does **not** approve the proposed technical decision. |
| **DECISION PENDING** | Research is accepted/reviewed but the group has not yet recorded an approved or rejected decision. |
| **DECISION APPROVED** | Group has explicitly approved a project decision, with reason, date, decision owner and supporting evidence recorded in this register. |
| **DECISION REJECTED** | Group has explicitly rejected the recommended decision, with reason/date recorded; dependent work must not proceed on the rejected recommendation. |

**Initial states for all R-01 to R-11:** Submission status = `NOT STARTED`; Review status = `NOT STARTED`; Approval status = `NOT STARTED`. No research has been accepted and no decision has been approved.

## E. Implementation Gate

> **An implementation task that depends on a research decision must not treat a recommendation as an approved project specification. The group leader must record the approved decision before the dependent implementation proceeds.**

Before any dependent implementation issue (including issues #1–#25) is treated as specified or complete on the basis of a research package, the group leader must confirm that the corresponding entry in Section C contains a recorded decision (`DECISION APPROVED`) with approval date, reason, evidence and any outstanding limitations. Accepted research alone (`RESEARCH ACCEPTED`) is not approval (`DECISION APPROVED`). Research rejection or pending status leaves the dependent implementation blocked unless the group records a separate approved decision through an authorised process.
