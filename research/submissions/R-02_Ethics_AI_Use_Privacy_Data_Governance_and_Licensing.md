# R-02 — FloodRoute Ethics, AI-Use, Privacy, Data Governance and Licensing Requirements

**Project:** FloodRoute (DCIT 313, University of Ghana)  
**Issue:** GitHub Issue #28  
**Researcher:** Nana Obeng Agyeman (proposed researcher; GitHub assignment not independently verified)  
**Date:** 24 December 2026  
**Research status:** ACCEPTED FOR RESEARCH COMPLETION by the group leader on 30 December 2026; Issue #28 closed as completed. Acceptance covers the research deliverable only; no ethics approval, exemption, legal opinion, AI-policy clause confirmation, licence choice, ownership determination or repository-visibility decision is claimed. The report retains unresolved institutional and owner confirmations.  
**Scope:** Requirements research and recommendations only. This report does not implement repository changes, contact the lecturer, change GitHub settings, acquire data, amend Issues #2 or #25, or implement the 3D environment/algorithms.

---


> **Scope-direction evidence note (2026-12-26):** The group leader confirmed on 26 December 2026 that the lecturer approved the FloodRoute scope direction: modeled 3D Alajo environment; Phase 1 simulated emergency dispatch/unit-resource selection/route planning and replanning; Phase 2 simulated evacuation guidance toward safer destinations; developer-operated simulated scenarios; no real public participants. This report records that confirmation as reported evidence only. It does **not** record lecturer identity, written approval text, meeting minutes, ethics approval/exemption, or approval of technical details (boundary, buffer, OSM role, 3D pipeline, metrics, or "Spark").
## Executive finding

FloodRoute's clarified concept is a bounded academic simulation for the **Alajo, Accra** study area. The intended environment is a **modeled 3D representation** of relevant roads, locations, terrain, incident locations, safe destinations and simulated emergency-response units. It is a controlled simulation environment, not a live emergency map or operational emergency-response service. The 3D environment has **not** been implemented; this report records governance requirements for the intended design.

The clarified workflow has two operational phases, both evaluated through developer-operated simulated scenarios:
- **Phase 1 — Emergency response and dispatch:** a simulated incident occurs in the modeled environment; the system processes incident information; the AI evaluates available simulated dispatch units; it recommends an appropriate unit/resource and a suitable route to the incident; changing incidents, closures or road conditions may require reassessment and replanning; the system presents its recommendation and reasoning for evaluation.
- **Phase 2 — Public evacuation guidance:** the system evaluates routes from affected locations towards safer destinations and recommends suitable evacuation routes for people represented in the simulation. This phase is evaluated through developer-operated scenarios only; it must not claim that real residents are using the application or receiving live evacuation instructions.

OSM may inform geographical reference or model construction if the team adopts it, subject to ODbL attribution/licensing requirements. A static OSM road graph is not described here as necessarily the final user-facing environment. Synthetic incidents, responder units, flood/closure states and imperfect reports remain the intended operational data. The agent recommends and drafts/reasons; a human retains final authority. Alerts and guidance are simulated. The project must not claim that synthetic evaluation establishes real-world flood or emergency-response performance.

The most defensible governance approach is therefore to **keep the operational experiment synthetic and developer-operated**, use OSM (if adopted) only under documented ODbL terms, avoid household-level Open Cities flood-history records unless a separate permission and ethics pathway is established, minimise personal information in the repository, and record provenance and generator/evaluation details so results can be reproduced. The DCIT 313 handbook explicitly requires dataset provenance and permissions, safeguards, transparent AI-use disclosure, independent verification, a system/model card, reproducible synthetic data, and a repository free of unapproved personal data and prohibited copies [1]. The University publicly announced in June 2026 that its Council-approved AI Policy had been approved earlier that year; the Academic Affairs Director's accompanying guidance supports transparent identification of tools and uses, independent verification, critical use, protection of sensitive information, and student accountability [19][20]. The full operative policy text was not located for clause-by-clause analysis, so this report distinguishes the public institutional guidance from the policy's unverified detailed provisions.

Seven matters remain unresolved and must not be presented as approved:

1. The lecturer's written determination of the ethics pathway for this developer-operated, no-external-participant, synthetic-data simulation project.
2. The authoritative current University of Ghana AI policy text and any DCIT 313-specific disclosure format.
3. Whether the Open Cities household-level flood-history layer has any applicable reuse permission. No suitable licence was identified in the inspected repository metadata; it should be excluded from the current scope.
4. The current operative status and application of the University of Ghana Intellectual Property Policy to this collaborative student project, and who owns the jointly created code.
5. The owner/University's decision on the public repository and previously identified student-identifier exposure, including whether any history remediation is warranted.
6. The lecturer-approved scope direction is recorded on the basis of the group leader's 26 December 2026 confirmation. The precise technical meaning and intended role of "Spark" remain undocumented; do not assume it means Apache Spark or select it without clarification.
7. The team's stated intention to retain ownership of FloodRoute original code/materials is not a legally confirmed ownership determination.

**Recommendation:** proceed with a developer-operated, synthetic simulation of the modeled Alajo environment (using OSM only as a licensed geographical reference if adopted), retain only non-identifying project metadata, document AI assistance as a collaborative human-reviewed process (not as a substitute for authorship or verification), and obtain written governance determinations before adding external participants/household-level data, publishing a software licence, claiming ownership, or changing repository visibility/history.

## 1. Requirements summary

| Area | Requirement or evidence | FloodRoute application | Status |
|---|---|---|---|
| Course project | The handbook requires a Ghana-relevant problem, visible agent loop, baseline, held-out evaluation, quantitative comparison, failure analysis, data provenance/permissions, safeguards, AI-use disclosure and reproducible project folder [1]. | Document each data source, generator, method, seed, evaluation split, limitation and human-confirmation point. | Mandatory course requirement |
| Intended use | FloodRoute is an academic decision-support simulation for an Alajo modeled 3D environment with two phases: emergency response/dispatch and evacuation guidance. The group leader confirmed on 26 Dec 2026 that the lecturer approved this scope direction [2]. It recommends and reasons; alerts/guidance are simulated and no real service is contacted. | No live dispatch, no live emergency integration, no public safety claim, no operational deployment, and no live evacuation instructions to real residents. | Lecturer-approved scope direction (reported by group leader); technical implementation details pending |
| Data / environment | Geographical reference may use OSM (if adopted) under ODbL; incidents, units, floods/closures, reports and represented people are synthetic/configured for developer-operated testing [2]. | Distinguish geographical reference, 3D modeled environment, simulated hazards/incidents/units, agent-visible reports, and evaluation-only scenario truth. Keep synthetic data separate from any OSM source. | Project design clarified; implementation evidence still needed |
| Reproducibility | Handbook Template D requires permitted data sources, documented splits or reproducible synthetic generator, saved cases, fixed seeds, regenerated figures/tables and documented choices [1]. | Keep environment/model build provenance, generator version, seed, scenario parameters, dev/test split manifest and run metadata. | Mandatory course requirement |
| Ethics / testing | UG ethics policy and current Research Ethics Unit describe review for research involving human and non-human participants [3][4]. | No recruitment of external participants, no interviews/surveys/human-subject experiments. Developers operate and test simulated scenarios using simulated data. Obtain written determination; do not self-declare formal exemption. | Lecturer/ethics-unit confirmation pending |
| Privacy | Ghana's Data Protection Act 2012 (Act 843) contains data-protection principles and controller/processor obligations; the DPC's current status page marks the Act's legal status as unverified [5][6]. | Design to avoid personal data; do not assume public availability removes privacy obligations. Confirm current law before legal reliance. | Legal status and controller applicability require confirmation |
| OSM | OSM data is ODbL 1.0; public use requires attribution, and adapted databases may carry share-alike obligations [7][8]. | Attribute OSM on maps and in reports; preserve source, extract date, transformations and licence notices. Assess any derived graph/database before redistribution. | Licence terms documented; exact derivative classification depends on implementation |
| Software / ownership | UG IP policy page states student-created IP rules, but the accessible PDF's version-control/effective-date information is incomplete [9]. | Team intends to retain ownership of original FloodRoute code/materials, but this is not legally confirmed. Do not apply MIT/Apache/GPL or transfer rights unilaterally. Confirm contributor rights and University/course policy first. | Owner/co-author/ORID/University confirmation pending |
| Repository | GitHub warns that history rewrites do not remove copies from forks, clones, cached commit views or PR references [10]. | Review current files/history, minimise identifiers, and make visibility/history decisions with repository owner and team. | Issue #25 / owner decision pending |

### Classification used in this report

- **Mandatory course requirement:** stated in the DCIT 313 Semester Project Handbook.
- **External legal/licence requirement:** arises from a cited law or licence, subject to the legal-status caveat where stated.
- **Recommendation:** a risk-reduction practice proposed for FloodRoute, not represented as a lecturer instruction or legal obligation.
- **Unconfirmed:** requires a written decision from the lecturer, University, repository owner, rights holders or relevant authority.

## 2. Applicable academic and project rules

### 2.1 Governing project handbook

The DCIT 313 Semester Project Handbook 2026/2027 is the primary course guide for this research. It requires a functioning agent or agent-based decision-support prototype, a documented real-world or realistically simulated case study, and a research-style report supported by reproducible experiments [1].

For R-02, the most relevant requirements are:

- Clear provenance and permissions for every dataset and document.
- Appropriate safeguards and an AI-use disclosure.
- Independent verification of bibliographic items, numerical results and code outputs.
- No fabricated citations, participants, ground truth or numerical experiments.
- No disclosure of private data to public services.
- A system/model card recording intended users, included/excluded uses, inputs/outputs/actions, baseline, datasets and licences, evaluation, limitations, risk mitigations and human oversight.
- A reproducible synthetic-data generator or documented permitted datasets; fixed random seeds and saved test cases.
- No passwords, API keys, unapproved personal data or prohibited copies in the repository.
- All team members must be able to explain their contributions and genuine failures.

These are project-specific requirements, not generic advice. The handbook's Templates B–D provide the expected evaluation record, system/model card and reproducibility checklist [1].

### 2.2 AI assistance in research and project work

The handbook expressly permits GenAI tools for ideation, debugging and drafting, provided use is transparently disclosed and outputs are independently verified. It also says generated output must not be submitted if the student cannot explain it, and external models/tools, versions, licences and costs should be disclosed [1].

**FloodRoute recommendation (clarified collaborative process):** maintain a concise AI-assistance log identifying the tool, model/version where available, date, task, input/context provided at a high level, output used, and the human verification/correction performed. The log should not imply that an AI tool conducted fieldwork, collected data, ran experiments, independently verified results, or made final project decisions. The researcher and team remain responsible for checking primary sources, citations, code, calculations and final claims.

Tools identified for FloodRoute assistance (details to be recorded where known; unknown versions/dates/prompts/costs must be marked "not recorded" rather than invented):
- **ChatGPT** — research assistance, analysis, suggestions and drafting where applicable.
- **Claude** — research assistance, source discovery, analysis and drafting where applicable.
- **OpenCode** — development and repository workflow assistance where applicable.

AI assistance is collaborative support only. Human team members contribute ideas, research, implementation, review and corrections. Suggestions may be accepted, modified, rejected or replaced. The group leader makes final decisions on project direction and approvals within their authority. The team remains responsible for all submitted work.

This is a project-research transparency requirement. It does not mean that using AI to conduct literature research is prohibited. It also does not make AI-generated text or unverified references acceptable.

### 2.3 Plagiarism, citation and assessment integrity

The University of Ghana Plagiarism Policy treats unattributed use of another person's words, ideas, methods or results as plagiarism and also addresses unacknowledged reuse of one's own earlier work [11]. The University Turnitin Guidelines caution that a similarity score is an aid rather than an automatic finding of plagiarism; human examination and correct referencing remain necessary [12].

**FloodRoute application:** cite the original paper, dataset, licence or official policy actually consulted. Do not cite a paper merely because another source cited it. Mark whether a source was read in full, in part, or only through an abstract/search result. Quote sparingly and paraphrase accurately. Disclose AI assistance separately from scholarly citations; an AI disclosure does not replace attribution to the original source.

## 3. AI-use disclosure recommendation

### 3.1 Recommended practice

Use a short disclosure in the final report and maintain a more detailed internal AI-use log. The disclosure should describe actual use, not a blanket statement that AI wrote or verified the work. The record must be factual and must distinguish human contributions from tool assistance.

**Tools identified for FloodRoute assistance (record only what actually occurred; unknown details must be marked "not recorded"):**

| Tool | Intended/possible use in FloodRoute workflow | Required log fields |
|---|---|---|
| ChatGPT | Research assistance, analysis, suggestions and drafting where applicable. | Date/phase, task, model/version if known, human reviewer, verification performed, final decision. |
| Claude | Research assistance, source discovery, analysis and drafting where applicable. | Date/phase, task, model/version if known, human reviewer, verification performed, final decision. |
| OpenCode | Development and repository workflow assistance where applicable. | Date/phase, task, model/version if known, human reviewer, commands/changes reviewed, tests/verification performed. |

No model versions, dates, prompts, costs or contributions are invented in this report. Where not confirmed, the log must state "not recorded" or "to be confirmed".

**Suggested wording (edit to match actual tools/tasks before submission):**

> **AI assistance disclosure:** ChatGPT, Claude and/or OpenCode were used to support parts of the FloodRoute research and development workflow, such as research assistance, source discovery, analysis, suggestions, drafting, development assistance and/or repository workflow assistance where applicable. AI tools did not independently complete the project, collect field data, run experiments, or make final project decisions. Human team members contributed ideas, research, implementation, review and corrections; AI suggestions were accepted, modified, rejected or replaced as appropriate. The group leader made final decisions on project direction and approvals within their authority. The project team reviewed cited sources, checked factual claims and calculations against source material, tested code/results independently where applicable, and remains responsible for all submitted work, analysis, implementation and conclusions.

Delete any activity that did not occur. Add actual model/version, dates/project phases, costs/licences where known, and the specific human verification performed. The handbook asks teams to disclose external models, tools, versions, licences and costs [1].

### 3.2 What the disclosure must not claim

- Do not say AI independently verified sources unless a human checked the original sources.
- Do not attribute synthetic observations, scenario outcomes or experimental results to AI; those must come from recorded developer-operated runs.
- Do not say an AI tool collected field data or interviewed participants.
- Do not present developer-led simulation testing as human-participant research.
- Do not paste confidential, identifiable or unpublished sensitive material into public AI services.
- Do not include fabricated prompts, model versions, dates, citations or results.

### 3.3 Outstanding confirmation

The handbook is available and directly addresses course AI-use. The University publicly reported that the University Council had approved a new AI Policy earlier in 2026 [20], and the Academic Affairs Director publicly described student-facing expectations in June 2026: use AI critically as a learning aid, independently verify outputs, identify the specific tools and explain how they were used, protect sensitive information, and remain accountable for submitted work [19]. The complete policy text and any DCIT 313-specific declaration template were not located in this research. The public announcement and interview are useful institutional evidence but do not establish every clause, scope, sanction or required form in the full policy. Obtain the operative policy and lecturer/course-specific instructions before asserting detailed compliance.

## 4. Ethics assessment and approval questions

### 4.1 What FloodRoute currently proposes (clarified concept)

The clarified project concept describes:

- A modeled 3D representation of the Alajo study area (roads, locations, terrain, incident locations, safe destinations and simulated emergency-response units). This is a controlled simulation environment, not a live emergency map/service. It has not been implemented.
- Two operational phases evaluated through developer-operated scenarios:
  - **Phase 1 (Emergency response and dispatch):** simulated incident occurs; system processes incident information; AI evaluates available simulated dispatch units; it recommends an appropriate unit/resource and suitable route; changing incidents/closures/road conditions may require reassessment and replanning; system presents recommendation and reasoning for evaluation.
  - **Phase 2 (Public evacuation guidance):** system evaluates routes from affected locations towards safer destinations and recommends suitable evacuation routes for people represented in the simulation. This is evaluated through developer-operated scenarios only; no real residents use the application or receive live evacuation instructions.
- Scenario information is generated or configured for testing the modeled environment (simulated incidents, units, flood/closure states, road-condition reports and represented people).
- OSM may inform geographical reference or model construction if adopted, subject to ODbL attribution/licensing requirements.
- No recruitment of external participants. No interviews, surveys or human-subject experiments.
- Developers operate and test the simulated scenarios. Developer-led functional testing of simulated scenarios is **not** described as human-participant research.
- No real emergency callers, responders or residents are included in test data; no real emergency service is contacted; alerts/guidance are simulated [2].

This is a computational simulation using synthetic/configured scenario data and, if adopted, public geospatial reference data. It does not, as currently described, recruit or interact with human participants.

### 4.2 University ethics framework

The University of Ghana's Policy for the Ethical Conduct of Research addresses research involving human and non-human subjects and applies to research conducted by University staff and students [3]. The University's current Human and Animal Research Ethics Unit states that its committees review proposed research involving human and non-human participants by students, faculty and staff. It currently lists five committees/boards, including the Ethics Committee for Basic and Applied Sciences (ECBAS) [4].

The accessible policy explains review and protection requirements for participant research. It does not clearly establish a formal self-service exemption category for every software-only project using public and synthetic data. The fact that FloodRoute has no planned external participants is a strong reason to seek a no-participant/no-review determination; it is not evidence that a formal institutional exemption has already been granted.

### 4.3 Recommended ethics position

**Provisional assessment:** based on the clarified concept, FloodRoute does not appear to involve human-participant research because it uses no recruitment of external participants, no interviews, no surveys, no experiments on people, no usability participants, and no identifiable real-world personal records. Developers operating and testing their own simulated scenarios is project development/testing activity, not human-subject research. A formal ethics clearance requirement may therefore not be triggered by the planned simulation alone. However, the team must not claim “ethics exemption approved” or “ethics clearance not required” without written confirmation.

Before treating the ethics pathway as settled, ask the DCIT 313 lecturer (and, if directed, the University Research Ethics Unit/ECBAS) to confirm in writing:

1. Whether a developer-operated, no-external-participant routing/evacuation simulation using a modeled 3D Alajo environment, synthetic scenario data, and (if used) public OSM geographical reference data is outside committee review.
2. Whether the course requires a written no-human-participants/no-review determination to be retained.
3. Whether use of any pre-existing household-level flood-history survey layer changes that determination.
4. Whether any planned usability demonstration, interviews, surveys or evaluation with dispatchers, students, residents or members of the public would require prior ethics review.
5. Which committee or office is competent to issue the determination for a Computer Science project in the College of Basic and Applied Sciences.

Do not recruit participants, conduct interviews, record user feedback as research data, or collect new personal data until the required institutional determination and approvals are in place.

### 4.4 Scope-change triggers

Reassess ethics before any of the following:

- Interviews or questionnaires with residents, dispatchers, emergency personnel or students.
- Observation or recording of real dispatch or emergency-response work.
- Usability testing where participants' responses, behaviour or identifiable feedback become research data.
- Any deployment that sends evacuation instructions or alerts to real residents or emergency services.
- Importing household survey records, names, addresses, precise household locations or other identifiable data.
- Accessing restricted operational records or non-public emergency-service datasets.
- Any animal or environmental intervention (not currently part of FloodRoute).

## 5. Privacy and data-minimisation policy

### 5.1 Ghana Data Protection Act: relevant principles and legal-status caveat

The official Data Protection Commission (DPC) copy of the Data Protection Act 2012 (Act 843) sets out principles including accountability, lawfulness, purpose specification, compatibility, quality, openness, security safeguards and data-subject participation. It addresses minimality, specified purposes, retention, security safeguards and breach notification [5].

However, the DPC's current Act page labels the Act's legal status as **not yet verified / being confirmed** [6]. The DPC's page for the proposed Data Protection Bill 2025 describes it as a draft whose consultation closed and which remains under review; it must not be treated as enacted law [6]. This report uses Act 843 as the published statutory text for identifying relevant data-protection principles, but does not give a definitive opinion on the current legal status or application of the Act. Confirm the current Gazette position and obtain qualified advice before relying on it for a legal determination.

### 5.2 Does synthetic/configured scenario data remove privacy risk?

Properly generated or configured synthetic scenario data can avoid using real people's records. But the label “synthetic” is not sufficient by itself. A scenario is not safely synthetic if it copies or encodes a real person's identity, exact home address, household history, phone number, or a distinctive real incident record. A generated point placed at a real household coordinate can also create avoidable disclosure or inference risk.

**FloodRoute rule:** generate or configure fictional incidents, responders/units, hazard states, closure reports, timestamps, report sources and represented people from documented parameters for the modeled Alajo environment. Use road-network geography and non-identifying public place/road references only as needed. Do not seed scenarios from household records or copy actual household flood histories into test cases.

**Distinguish these data layers (do not conflate):**
- **Geographical reference data** used to construct the modeled environment (e.g., OSM extract/derived reference, if adopted) — has source/licence/provenance obligations.
- **3D environment and map/terrain representation** — modeled assets built for simulation; provenance and licensing of source inputs must be recorded.
- **Simulated incident and hazard conditions** — fictional/configured scenario truth (flood/closure states, severity, timing).
- **Simulated dispatch units and represented people** — fictional entities with non-identifying IDs.
- **Incident and road-condition information presented to the AI** — agent-visible observations/reports, possibly noisy/delayed/partial/false.
- **Evaluation-only scenario information** — hidden ground truth/outcomes used for assessment, not exposed to the agent during decision-making.

### 5.3 Open Cities Accra household flood-history layer

The R-01 research inspected a public Open Cities Accra repository and identified an Alogboshie flood-history GeoJSON layer containing 23 household-level point records. Its schema includes precise location/address-related fields and household flood-history or dwelling attributes. The inspected repository metadata did not identify a clear licence for that layer [13].

This is a material data-governance risk. Publicly accessible files are not automatically licensed for unrestricted reuse, and the presence of household-level location/history fields makes the layer inconsistent with FloodRoute's no-real-personal-data / synthetic-scenario design.

**Recommendation: exclude this household flood-history layer from the current FloodRoute dataset, model construction inputs and scenario generator.** Do not copy it into the FloodRoute repository, use it to tune scenario probabilities, derive identifiable examples, or publish its records. If the team later wishes to use it, first establish the data controller/source, exact licence and reuse permissions, permitted purposes, any consent/ethics conditions, privacy safeguards and lecturer approval. Aggregation alone does not prove that the source's reuse terms have been satisfied.

This exclusion does not prevent use of OSM road geography under ODbL where properly attributed. It keeps the project aligned with its synthetic, developer-operated simulation approach.

### 5.4 Minimum data policy for the project

| Data class | Examples | Policy |
|---|---|---|
| Public geospatial reference data (if used) | OSM roads, junctions, waterways, mapped POIs, or other licensed reference layers | Use only with recorded source, extraction date, licence, attribution and transformations. Validate coverage; do not claim mapped roads/facilities are complete or safe. |
| 3D modeled environment / assets | Modeled Alajo roads, terrain, locations, safe destinations, visual/map assets | Record provenance of inputs and tools used to build assets; keep derived outputs consistent with source licences; do not claim real-world completeness. |
| Synthetic/configured scenario truth | Fictional flood extent/severity, closure/reopen times, true road status, incident outcomes | Store separately from agent-visible reports; version generator/config and seeds; restrict truth to evaluator/outcome simulator where needed. |
| Agent-visible synthetic reports | Noisy, delayed, partial or false incident/road-condition reports | Use fictional report IDs and sources; document noise model; never include actual reporter identity or contact details. |
| Simulated responders/units and represented people | Fictional unit ID, class, start position, speed assumptions; fictional affected-population representations | Do not use actual staff names, phone numbers, shift rosters, live unit locations, or real resident identities/locations. |
| Project/team administration | Contributor names, role records, commit history | Include only what is required for course collaboration; avoid student ID numbers, private contact details and other unnecessary identifiers in public files. |
| Restricted/household records | Household survey, precise home locations, identifiable incident records | Exclude from current scope. Require explicit permission and separate ethics/privacy review before reconsideration. |
| Credentials/secrets | API keys, passwords, tokens, private keys | Never commit. Use local environment variables or approved secret storage; revoke/rotate immediately if exposed. |

### 5.5 Data handling controls

1. **Collect less:** no real incident narratives, caller details, phone numbers, names, home addresses, health details or responder identities.
2. **Purpose limitation:** use data only for the stated academic simulation and reproducible evaluation.
3. **Separate truth from observation:** the agent must not access hidden ground truth; keep evaluator-only data separate and document the boundary.
4. **Synthetic IDs:** use non-semantic IDs such as `INC-0001` and `UNIT-0001`; do not encode personal information.
5. **Location minimisation:** use modeled-environment locations, road-graph nodes/edges or fictional incident points; avoid household coordinates and real personal addresses.
6. **Access control:** keep any genuinely restricted material outside the public repository and share only with authorised people.
7. **Retention:** retain source snapshots, generator versions, seeds and test manifests needed for reproducibility; delete accidental personal data from working copies and follow the owner's approved remediation plan.
8. **Incident response:** if a real personal record or credential is accidentally committed, stop further publication, notify the repository owner, and follow an approved response. Rotate credentials first; do not independently rewrite shared history.

A Data Protection Impact Assessment (DPIA) is not recommended as an automatic legal requirement for the current no-personal-data simulation. The DPC publishes DPIA guidance for higher-risk or changed processing, including some new-technology/AI uses [14]. Given the current scope, first confirm whether any personal-data processing actually occurs and whether the DPC guidance applies. If the project later adds real personal data, profiling or decisions affecting individuals, reassess before processing.

## 6. OpenStreetMap attribution and licensing requirements

> **Applicability note (clarified concept):** FloodRoute's intended user-facing environment is a modeled 3D Alajo simulation, not necessarily a static OSM road graph. If OSM data is used as geographical reference or to construct/validate the model or graph, the ODbL attribution/share-alike analysis below applies to that OSM-derived use.

### 6.1 OSM data licence

OpenStreetMap data is made available under the Open Database License 1.0 (ODbL). OSM permits copying, distribution and adaptation subject to attribution and applicable share-alike requirements. OSM's documentation is separately licensed under CC BY-SA 2.0; do not confuse the documentation licence with the map-data licence [7].

The OpenStreetMap Foundation's attribution guidance explains that public use of a Produced Work requires a notice that makes users aware that the content came from OpenStreetMap. It gives guidance for maps, databases, static outputs and routing products [8]. The ODbL legal text takes precedence over guidance if there is any inconsistency.

### 6.2 FloodRoute implications

- If OSM is used, record the exact extract source, date/time of acquisition, geographic bounding box, network type/filter, processing steps, manual edits and software used.
- Preserve OSM copyright and ODbL notices with any source extract and derived-data documentation.
- Put attribution visibly on any public map, screenshot, 3D view or visualisation that uses OSM data or OSM-derived geometry.
- Include attribution in the README, report and data provenance/licensing document.
- If distributing an adapted/derived database or OSM-derived dataset, assess ODbL share-alike obligations before release. Do not assume that a graph export, filtered road network, transformed database, or model built from OSM-derived geometry is automatically outside ODbL.
- Keep the software licence separate from the OSM data licence. A code licence for original FloodRoute code does not relicense OSM data or override ODbL.
- OSM road/facility completeness is not guaranteed by licensing; data quality and suitability for simulated routing/evacuation must be tested and described separately.

**Suggested attribution for public-facing maps/reports:**

> © OpenStreetMap contributors. OpenStreetMap data is available under the Open Database License (ODbL) 1.0. https://www.openstreetmap.org/copyright

Where a map is shown, place the credit on or immediately adjacent to the map so it is legible. Include the ODbL link in the README/data documentation.

### 6.3 OSM versus Open Cities data

Do not assume that all files associated with an Open Cities project inherit OSM's ODbL. Each source dataset has its own provider, rights holder and licence. The Open Cities household flood-history file discussed in Section 5 has no clear reuse licence in the inspected repository metadata. OSM permission does not grant permission to reuse that separate household dataset.

## 7. Recommended software licence

### 7.1 Options

| Licence | General effect | Fit for FloodRoute |
|---|---|---|
| MIT | Permissive; allows reuse, modification and redistribution subject to retaining copyright and licence notice; includes warranty/liability disclaimer [15]. | Simple option for original student-authored code if all rights holders agree. |
| Apache-2.0 | Permissive; includes an express patent grant and additional notice/change requirements [16]. | Alternative if the team values explicit patent terms and can maintain the required notices. |
| GPL-3.0 | Copyleft; distribution of covered derivative works generally requires source and same-licence terms [17]. | Choose only if the team deliberately wants reciprocal sharing obligations. |

### 7.2 Recommendation and ownership position

**Group leader's stated intention (recorded, not legally confirmed):** the team intends to retain ownership of FloodRoute, including its original code and project materials, rather than voluntarily transfer ownership to the University.

**Provisional licensing recommendation (conditional):** if the team later decides to publish a software licence and all required confirmations are obtained, MIT is a simple candidate for original FloodRoute source code. This is **not** an approval to add a `LICENSE` file, not a transfer/retention determination, and not a claim that the team has legally established exclusive ownership.

Before adding any licence or making any ownership claim, confirm:

1. Who authored each material code/document contribution and whether authorship is joint.
2. Whether the project used substantial University resources, grant funding, commissioned work, sponsor terms or other agreements that affect ownership.
3. Whether the current University IP Policy applies and whether ORID must be consulted.
4. Whether all relevant rights holders (contributors/team members and any applicable University/third-party rights holders) agree to the selected licence or ownership position.
5. Whether any third-party code, templates, datasets, 3D assets or generated assets impose separate terms.

The University of Ghana Intellectual Property Policy available through the University's research office says that it applies to students and employees and addresses student-created IP and University academic-use rights. However, the accessible PDF has incomplete version-control/effective-date information, so its current operative status and application to this team project must be confirmed with ORID [9].

A group leader should not unilaterally license code authored by other members, claim exclusive ownership on behalf of the team, or transfer rights. Do not put OSM extracts, OSM-derived databases, or third-party assets under MIT merely because original project code may use MIT. Maintain a contributor-rights note, dependency inventory and third-party asset licence inventory.

## 8. Repository exposure and governance risks

### 8.1 Known project context

The previous FloodRoute repository audit reported that the repository was public and that student identifiers/personal metadata appeared in tracked documentation and/or history. It also identified Issue #25 as the dedicated repository exposure review. This R-02 report does not reproduce any identifier values and does not claim to have performed a fresh file-by-file or history scan during this research pass.

A public repository can be viewed, cloned, indexed and forked. Student identifiers are not necessarily passwords or authentication secrets, but where they identify or can be linked to a person they may be personal data. Their publication should be justified by course need and owner approval, not treated as harmless by default.

### 8.2 Risk register

| Risk | Why it matters | Recommended control |
|---|---|---|
| Student identifiers in public files/history | Linkable personal information may be exposed beyond the course team. | Remove unnecessary identifiers from current documents; use role names or minimum required attribution. Owner approval required. |
| Credentials in code/history | Credentials can enable unauthorised access. | Revoke/rotate immediately; inspect current files and history; enable secret scanning/push protection where available. |
| Household flood-history data copied into repo | Potential personal/household information and unclear reuse permission. | Exclude the layer; verify no copies exist in tracked files, branches, releases or artefacts. |
| Unlicensed third-party datasets/assets | Public availability does not prove permission to redistribute or adapt. | Maintain a source/licence register and keep restricted assets out of public repo. |
| Unclear source/data provenance | Results cannot be reproduced or legally assessed. | Record provider, URL, access date, version/commit, licence, extract date, transformation and responsible team member. |
| Overclaiming real-world safety | Simulation performance could be mistaken for operational validation. | Label all results as simulated; include limitations and human oversight in the system card and demo. |
| Unreviewed AI-generated text/code | Could introduce false citations, errors or unexplainable code. | Human verification, source checking, tests, AI-use log and contributor review. |

### 8.3 Visibility and history remediation

Do not assume that making a repository private removes material already copied. GitHub documents that public forks are not made private when the upstream repository is made private, and that changing visibility has repository-network consequences [18]. GitHub also warns that rewriting history requires coordination and may leave material accessible through forks, clones, cached commit hashes and pull requests [10].

Recommended sequence, subject to repository-owner approval:

1. Complete Issue #25's exposure inventory without reproducing sensitive values in the report.
2. Classify findings: (a) active credentials, (b) personal identifiers/metadata, (c) restricted datasets, (d) ordinary project content.
3. If a credential is exposed, revoke/rotate it first. History rewriting is not a substitute for revocation.
4. Decide whether current files can be corrected in a normal commit.
5. If personal data or restricted material remains in history and requires removal, obtain explicit owner/team approval and coordinate a history rewrite, collaborator cleanup and GitHub support process as appropriate.
6. Decide repository visibility with the owner and course/team constraints. A private setting does not clean forks, clones or prior copies.
7. Add prevention: targeted staging, secret scanning/push protection, pre-commit checks, and review of diffs before push.

No such changes were made as part of R-02.

## 9. Required owner, group and lecturer decisions

| Decision | Proposed decision | Who must confirm | Evidence to retain |
|---|---|---|---|
| Ethics pathway | Treat current work as developer-operated, no-external-participant computational simulation (including 3D modeled Alajo environment and two phases); request written no-review/ethics-pathway determination. | DCIT 313 lecturer; University ethics office/ECBAS if referred. | Written response, date, office/committee and scope described. |
| AI-use disclosure | Follow handbook: disclose actual tool/model use, tasks and verification; retain a shared log. Tools identified: ChatGPT, Claude, OpenCode (details to be confirmed/recorded). | Group leader/team; lecturer if format differs. | AI-use log and final disclosure. |
| Data/environment scope | Use modeled 3D Alajo environment + synthetic/configured scenarios; OSM only as licensed geographical reference if adopted; exclude household-level Open Cities flood-history layer. | Group leader/team; lecturer if a proposed change is considered. | Source register, environment/model provenance and written scope decision. |
| OSM terms | If OSM is used, attribute OSM and assess ODbL before distributing any adapted database/model-derived dataset. | Data lead and group leader. | Extract metadata, licence notice and distribution assessment. |
| Software licence / ownership | Team intends to retain ownership of original FloodRoute code/materials; MIT is only a conditional licence candidate after confirmations. | All relevant contributors/rights holders; ORID/University as applicable. | Contributor/ownership confirmation and approved licence/ownership decision. |
| Personal data in repository | Minimise/remove unnecessary student identifiers and never publish credentials. | Repository owner and team. | Issue #25 audit and approved remediation record. |
| Repository visibility/history | Do not change visibility or rewrite history until exposure and owner review are complete. | Repository owner/org authority and team. | Explicit decision and cleanup plan. |
| Data controller/registration | Do not assume registration is or is not required; identify who determines purposes/means for any personal-data processing. | University/repository owner and DPC/legal adviser if necessary. | Written determination if personal data processing occurs. |
| Publication beyond coursework | No independent journal/conference submission or release of restricted data without supervisor/co-author review. | Lecturer/supervisor and co-authors. | Written approval, authorship and data-sharing decision. |

## 10. Compliance checklist by project stage

### A. Study-area and source research
- [ ] Use only sources whose provenance and permitted reuse can be established.
- [ ] Distinguish OSM/reference geospatial data from other Open Cities/community survey datasets and from the modeled 3D environment.
- [ ] Record citation, source owner, URL, access date, licence and extent actually reviewed.
- [ ] Do not copy household-level flood-history records into the project.
- [ ] Do not publish personal data or unsupported claims about actual road safety.

### B. OSM/reference data and 3D environment preparation (if OSM is used)
- [ ] Acquire any OSM extract as a static local input through an approved workflow; no runtime API/download helper.
- [ ] Record extract date, bounding box, source URL/provider, network/filter, OSM attribution and ODbL.
- [ ] Preserve licence/provenance metadata with the extract, any transformed graph, and any OSM-derived model inputs.
- [ ] Document manual edits/assumptions and validation; do not imply OSM or the modeled 3D environment is complete or operationally verified.
- [ ] Assess ODbL obligations before redistributing an adapted database or OSM-derived dataset.

### C. Synthetic scenario generation and simulation testing
- [ ] Generate/configure fictional incidents, units, hazards, closures, reports and represented people for the modeled environment.
- [ ] Record generator/config version, parameter definitions, random seeds and output schema.
- [ ] Keep hidden scenario truth separate from agent-visible noisy/delayed/partial reports.
- [ ] Ensure the agent cannot access hidden truth through its inputs.
- [ ] Avoid copying real incident narratives, household records or real person/location identifiers.
- [ ] Label scenarios and outcomes as simulated, not historical observations.
- [ ] Developer-led testing only: no external participants, no real residents, no live alerts/evacuation instructions.

### D. Evaluation and experiment records
- [ ] Keep development and held-out test sets separate and freeze test cases before final comparison.
- [ ] Record seeds, thresholds, model/algorithm versions, configurations and run metadata.
- [ ] Reproduce figures/tables from saved cases and source code.
- [ ] Report safe-arrival rate under synthetic conditions, not real emergency-response improvement.
- [ ] Include failure cases, uncertainty, abstentions and limitations.
- [ ] Do not fabricate runs, ground truth, sample sizes, citations or confidence intervals.

### E. Demonstration and system/model card
- [ ] State intended user and included/excluded uses.
- [ ] State that the prototype is academic and simulated, not connected to NADMO, 112, fire service, live traffic, or real residents.
- [ ] Show Phase 1 dispatch recommendation/replanning and Phase 2 evacuation-guidance recommendation as developer-operated simulations (only if implemented/scoped).
- [ ] Show recommendation, explanation, abstention/referral and human confirmation where applicable.
- [ ] State data sources/licences, synthetic generator/config, evaluation design and limitations.
- [ ] Show no real alert is sent and no real emergency/evacuation instruction is issued.
- [ ] Include visible OSM attribution on maps/screenshots/3D views where OSM-derived data is shown.

### F. Report and AI-assisted research
- [ ] Cite sources actually consulted and distinguish full-text review from abstract/snippet review.
- [ ] Verify references, numerical claims, legal status and licence terms.
- [ ] Include a truthful AI-assistance disclosure (ChatGPT/Claude/OpenCode as applicable) and maintain the team AI-use log.
- [ ] Ensure every team member can explain submitted text, code and results.
- [ ] Do not treat an AI-generated answer as primary evidence.

### G. Repository and team maintenance
- [ ] No passwords, tokens, API keys, private keys or secrets in files or history.
- [ ] No unapproved personal/household records or prohibited dataset copies.
- [ ] Remove unnecessary student identifiers from public-facing artefacts after owner approval.
- [ ] Keep a source/licence register and third-party dependency inventory.
- [ ] Review staged diffs before committing; avoid indiscriminate staging.
- [ ] Record owner decisions on visibility, history remediation, software licensing and any ownership/rights determination.
- [ ] Keep research decisions in the decision register; do not mark unresolved items approved.


## Appendix A — Supplied project scope and research clarification (integrated)

> **Provenance:** The following clarification was supplied by the group leader (2026-12-24) and integrated into this R-02 report for traceability. It is a **proposed project clarification**, not an approved change to the original DCIT 313 requirements or the approved FloodRoute specification. Where it conflicts with the approved specification/handbook, the approved specification/handbook prevails until the group and lecturer confirm changes. No item below should be read as implemented or formally approved.

### FloodRoute: Updated Project Scope and Research Clarification

#### 1. Project Overview

FloodRoute is an AI-assisted flood emergency decision-support and evacuation-guidance project. It is intended to demonstrate how artificial intelligence can support emergency response decisions and evacuation planning in a simulated flood environment.

The project will use a modeled three-dimensional representation of Alajo, Accra, as its visual and simulation environment. This environment is intended to represent relevant geographical features, roads, locations, incident points, hazards and simulated response units.

The proposed environment is a project simulation, not a live operational map or a real-time emergency management platform.

#### 2. Proposed Operational Phases

##### Phase 1: Emergency Response and Dispatch

This phase focuses on supporting emergency dispatch decisions.

The proposed workflow is:

1. A simulated emergency incident appears at a location in the environment.
2. The system processes the incident information.
3. The AI evaluates the available simulated response units.
4. The system recommends a suitable unit for the incident.
5. The system determines an appropriate route for the selected unit.
6. When relevant conditions change, the system may recalculate the route.
7. The resulting recommendation is presented for human review and confirmation.

The purpose is to demonstrate how intelligent decision-making can support unit selection, route planning and replanning during simulated flood emergencies.

##### Phase 2: Public Evacuation Guidance

This phase focuses on evacuation guidance for people in affected locations.

The system will simulate people or groups of people located in areas affected by flooding. It will determine suitable routes from affected locations towards designated safer destinations.

The simulation will represent evacuation guidance even though the project is not being deployed to real residents or used to issue real evacuation instructions.

The developers will create, operate and evaluate the scenarios themselves.

#### 3. Three-Dimensional Simulation Environment

The proposed environment is a modeled 3D representation of Alajo.

It may include:

- Roads and connected pathways.
- Terrain and relevant geographical features.
- Simulated flood-affected areas.
- Incident locations.
- Emergency response units.
- Evacuation starting points.
- Designated safer destinations.
- Changes in simulated environmental conditions.

The 3D environment should help demonstrate the system's decisions and make its routing behaviour understandable.

The 3D representation should not be described as a completed implementation until it has actually been developed and tested.

The geographical reference data, if any, used to inform the modeled environment must be distinguished from the 3D model itself. Any external geographical dataset must be assessed for its licensing, attribution and permitted use.

#### 4. Simulation Data and Testing

The project will use configured or generated scenario information to represent incidents, hazards, response units and evacuation situations.

These scenario inputs are distinct from the geographical model. Using simulated incident information does not mean that the 3D environment itself is a synthetic map.

The project should distinguish:

- Geographical reference information used to inform the environment.
- Simulated incident and hazard information.
- Simulated response-unit information.
- Information made available to the decision-making system.
- Evaluation-only information used to assess the system's performance.

The developers will operate and test the scenarios. The current testing plan does not involve recruiting members of the public or collecting data from real emergency victims, residents or responders.

The project must not present simulated results as evidence of actual emergency-response performance.

#### 5. Ethics and Human Participation

The current project plan does not involve external human participants, interviews, surveys or experiments involving members of the public.

Testing will be conducted by the project developers through simulated scenarios.

This does not constitute a formal ethics exemption or approval. The appropriate lecturer or University authority should confirm whether any formal ethics determination is required for the proposed software and simulation work.

If the project later introduces interviews, surveys, usability studies involving external participants, identifiable personal information or real incident records, its ethics and privacy requirements must be reassessed before that activity begins.

#### 6. Privacy and Data Protection

The simulation should avoid real personal information.

The project should use fictional identifiers and simulated records rather than actual residents' identities, household details, telephone numbers, health information or responder records.

Real household-level flood-history information should not be incorporated without an established lawful basis, appropriate permissions and a documented assessment of privacy risks.

The Open Cities Accra household-level flood-history dataset previously identified during research remains excluded from the current project scope because its licensing and privacy conditions have not been sufficiently established.

#### 7. AI-Assisted Development and Disclosure

The development process has involved collaborative assistance from AI tools, including:

- ChatGPT
- Claude
- OpenCode

These tools have been used to support research, brainstorming, planning, technical discussions, drafting, debugging and development assistance.

Their contributions have been collaborative rather than a replacement for the team's work. Suggestions have been reviewed, modified, rejected or replaced where necessary. Human decisions remain responsible for the final project direction and accepted work.

The final academic disclosure should accurately identify the tools and their actual contributions. Specific model versions, dates, generated content and other details must be verified rather than invented.

The team remains responsible for checking technical claims, citations, generated material, code and project decisions.

#### 8. Project Materials and Intellectual Property

The team's stated intention is to retain ownership of its original project code and materials.

This intention should not be presented as a confirmed legal determination. The applicable University intellectual-property policy, course requirements, funding conditions, use of University resources and individual contributor rights must be checked before selecting or applying a software licence.

External datasets, geographical information, libraries and third-party assets remain subject to their own licensing conditions.

#### 9. Technology and Implementation Clarifications

The project has discussed 3D modelling and the possible use of a technology referred to as "Spark".

The exact meaning and intended role of Spark have not yet been confirmed. It should not automatically be interpreted as Apache Spark or treated as an approved implementation dependency.

The final technology stack should be documented only after the team has agreed on the tools and their actual responsibilities.

#### 10. Scope Alignment and Outstanding Decisions

The updated project direction must be reconciled with the DCIT 313 Semester Project Handbook 2026/2027 and the project's approved specification.

The following matters require confirmation:

1. Whether the 3D Alajo environment and two-phase operational design are consistent with the approved project scope.
2. Whether the emergency-response and evacuation phases are both required deliverables or whether one should be treated as an extension.
3. How the proposed 3D environment will be developed and what geographical reference information may be used.
4. What "Spark" refers to and whether it is necessary.
5. Which routing and decision-making algorithms remain required under the approved specification.
6. Whether the proposed developer-led simulation testing requires any formal ethics determination.
7. What University and contributor intellectual-property conditions apply.

Until these matters are confirmed, the updated direction should be treated as the team's proposed project clarification rather than an approved change to the original requirements.

#### 11. Conclusion

FloodRoute is intended to demonstrate AI-assisted emergency response and evacuation decision-making through a simulated 3D representation of Alajo.

Its proposed two-phase design covers emergency dispatch support and evacuation route guidance. The project will be developed and evaluated using controlled scenarios operated by the team, without involving real emergency victims or members of the public in the current testing plan.

The project must maintain clear boundaries between simulation and real-world emergency operations, distinguish external geographical information from modeled environment assets, document AI assistance accurately and comply with the applicable academic, ethical, privacy and licensing requirements.

## 11. References and evidence register

**Access date for online sources:** 24 December 2026, unless otherwise stated. URLs are provided so the team can reopen and independently verify the source. “Primary” indicates an official policy, legal text, licence or platform documentation; it does not imply that every clause was independently interpreted by legal counsel.

1. **University of Ghana, Department of Computer Science.** (2026/2027). *DCIT 313 – Introduction to Artificial Intelligence: Semester Project Handbook*. Project file supplied in the FloodRoute project Library. Governing source for project scope, AI-use disclosure, data provenance, ethics pathway, model card and reproducibility checklist.
2. **FloodRoute project team.** (2026). *FloodRoute_Project_Summary.md* and *DCIT313_FloodRoute_Accra_Project_Roadmap.pptx*. Project files supplied in the FloodRoute project Library. Internal project-scope sources; these are design records, not external empirical validation.
3. **University of Ghana.** (2013; policy PDF hosted by Research and Innovation Directorate). *Policy for the Ethical Conduct of Research at the University of Ghana*. https://rid.ug.edu.gh/sites/default/files/2024-07/UG%20Research%20Ethics%20Policy.pdf
4. **University of Ghana, Research and Innovation Directorate.** *Human and Animal Research Ethics Unit*. https://rid.ug.edu.gh/services/human-and-animal-research-ethics-unit
5. **Ghana Data Protection Commission.** *Data Protection Act, 2012 (Act 843)*. Official DPC-hosted text. https://dataprotection.org.gh/
6. **Ghana Data Protection Commission.** *Data Protection Act 2012 (Act 843) — status information* and *Draft Data Protection Bill 2025*. https://dataprotection.org.gh/ . The DPC page currently marks the Act's legal status as unverified/being confirmed and describes the 2025 Bill as a draft under review; check the live page before relying on legal status.
7. **OpenStreetMap Foundation.** *Copyright and License*. https://www.openstreetmap.org/copyright
8. **OpenStreetMap Foundation.** (2021). *Licence/Attribution Guidelines*. https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
9. **University of Ghana, Office of Research, Innovation and Development.** *Intellectual Property Policy*. Official ORID-hosted PDF/page. https://orid.ug.edu.gh/ . The accessible copy's version-control/effective-date fields are incomplete; obtain current confirmation from ORID.
10. **GitHub Docs.** *Removing sensitive data from a repository*. https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
11. **University of Ghana.** (2016). *Plagiarism Policy*, University of Ghana Special Reporter No. 857, 23 September 2016.
12. **University of Ghana.** (2016). *Turnitin Guidelines*, University of Ghana Special Reporter No. 855, 23 September 2016.
13. **derrickkorku.** *Open-Cities-Accra* public repository, inspected at commit `de13d2b`. https://github.com/derrickkorku/Open-Cities-Accra . The R-01 research inspected the Alogboshie household flood-history GeoJSON schema and repository licence metadata. The household-level file is excluded from the proposed FloodRoute scope; this report does not redistribute its records.
14. **Ghana Data Protection Commission.** *Data Protection Impact Assessment (DPIA)* guidance. https://dataprotection.org.gh/ . Treat as guidance and confirm the current legal basis and applicability; do not infer a mandatory DPIA for the present no-personal-data simulation.
15. **Choose a License.** *MIT License*. https://choosealicense.com/licenses/mit/
16. **Apache Software Foundation.** *Apache License, Version 2.0*. https://www.apache.org/licenses/LICENSE-2.0
17. **Free Software Foundation.** *GNU General Public License, version 3*. https://www.gnu.org/licenses/gpl-3.0.en.html
18. **GitHub Docs.** *Setting repository visibility*. https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
19. **Radio Univers, University of Ghana.** (10 June 2026). *UG Academic Affairs Director warns against overreliance on AI*. Reports student-facing guidance from the Director of Academic Affairs on critical use, independent verification, tool identification/use disclosure, privacy and student accountability. https://univers.ug.edu.gh/ug-academic-affairs-director-warns-against-overreliance-on-ai/
20. **University of Ghana.** (2026). *UG Reviews 2026 Progress, Strengthens Strategic Actions at Second Mid-Year Management Retreat*. Institutional report noting that the University Council approved the University's Artificial Intelligence Policy earlier in 2026. https://ug.edu.gh/news/ug-reviews-2026-progress-strengthens-strategic-actions-second-mid-year-management-retreat

### Evidence limitations

- The full operative University of Ghana AI Policy text was not retrieved. The University's 2026 public announcement confirms Council approval, and the Academic Affairs Director's June 2026 guidance provides student-facing expectations [19][20]; obtain the complete policy for clause-level compliance.
- No written lecturer/ethics-unit determination for FloodRoute's exact project scope was available.
- The DPC itself marks the current legal status of Act 843 as unverified; this report is not a legal opinion.
- The accessible UG IP Policy copy does not clearly establish its current effective version. ORID confirmation is needed before licensing code or making ownership claims.
- The Open Cities household dataset's reuse licence was not established from the inspected repository metadata. It is therefore excluded rather than presumed open.
- This report does not constitute the fresh file-by-file and Git-history audit assigned to Issue #25. It uses the previously reported repository exposure context and recommends that #25 complete the detailed audit.
- The modeled 3D Alajo environment and two-phase dispatch/evacuation direction is recorded as lecturer-approved on the basis of the group leader's confirmation dated 26 December 2026. No written approval artifact or lecturer identity was supplied. This scope-direction confirmation does not approve the exact boundary, buffer, OSM processing role, 3D pipeline, algorithms, metrics, technology choices, or implementation. The environment has not been implemented or user-tested.
- "Spark" was mentioned by the group leader as a possible technical direction, but its exact role is not documented. This report does not assume Spark means Apache Spark and does not select a technology.
- No new data was acquired, no participant was contacted, no experiment was run, no repository setting was changed, and no GitHub issue was edited.

### Conflict with existing project specification / handbook baseline (must be reviewed)

The existing FloodRoute specification/architecture/data docs describe a static local OpenStreetMap road graph and a single dispatch workflow. The lecturer-approved direction confirmed by the group leader on 26 December 2026 adds a modeled 3D Alajo environment and a second simulated evacuation-guidance phase. This approval establishes the overall project direction, but not the technical specification. Before implementation, the team must reconcile: (a) whether the 3D environment is a presentation layer over an OSM-derived graph or a different data/model pipeline; (b) how OSM provenance/licensing applies to any derived 3D/model assets; (c) how Phase 2 fits the course deliverables and receives distinct evaluation metrics; (d) what "Spark" means and whether it is needed; and (e) the impact on the research question and B0/B1/P1/P2 evaluation design. No existing algorithm requirement is silently replaced by this report.

---

## Final recommendation for the R-02 decision register

Record the following as **proposed, pending approval** (not approved decisions):

1. FloodRoute remains a developer-operated, human-in-the-loop academic simulation for Alajo using a modeled 3D environment concept (not implemented) and synthetic/configured scenarios. OSM may be used only as licensed geographical reference if adopted.
2. Two operational phases are proposed: Phase 1 emergency response/dispatch and Phase 2 public evacuation guidance (both simulated, developer-operated; no real residents/alerts/live instructions).
3. No external participant recruitment, interviews, surveys, or human-subject experiments; developer-led functional testing of simulated scenarios is not human-participant research. Any future external participation or real personal data triggers ethics/privacy reassessment.
4. Exclude the Open Cities household flood-history GeoJSON layer unless separate licence, permission, privacy and ethics review establishes a lawful and approved use.
5. Follow the DCIT 313 handbook's AI-use disclosure and independent-verification requirements; maintain an accurate shared AI-use log (ChatGPT/Claude/OpenCode as applicable; no invented details). Human team members remain responsible; group leader makes final direction/approval decisions within authority.
6. Attribute OSM and preserve ODbL provenance where OSM-derived data is used; separately assess any derived database/model-derived dataset before distribution.
7. Team intends to retain ownership of original FloodRoute code/materials, but ownership/licensing is not legally confirmed. MIT is only a conditional licence candidate after contributor rights and University/course policy confirmation. Do not add a licence or transfer rights.
8. Minimise student identifiers in public artefacts; complete Issue #25 before any visibility or history-remediation decision.
9. Obtain written lecturer/University determinations for ethics pathway, AI policy details, IP/licensing/ownership authority, and any future use of human or household data.

**R-02 completion status (27 December 2026):** The research report has been updated to incorporate the lecturer-approved scope-direction evidence and the University's 2026 AI-policy announcement/student guidance; all required report sections, source limitations, recommendations and outstanding institutional/owner decisions are recorded. The group leader accepted this package for research completion on 30 December 2026; Issue #28 is closed. Acceptance and issue closure do not constitute ethics approval, legal advice, ownership determination, licence selection, or approval of technical decisions. Follow-on confirmations and implementation controls remain tracked in Issues #2 and #25 and the project decision register.
