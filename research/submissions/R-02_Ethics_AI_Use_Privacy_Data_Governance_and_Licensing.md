# R-02 — FloodRoute Ethics, AI-Use, Privacy, Data Governance and Licensing Requirements

**Project:** FloodRoute (DCIT 313, University of Ghana)  
**Issue:** GitHub Issue #28  
**Researcher:** Nana Obeng Agyeman (proposed researcher; GitHub assignment not independently verified)  
**Date:** 24 December 2026  
**Status:** Research draft for group-leader and lecturer review. No approval, exemption, licence choice, repository change or legal determination is claimed.  
**Scope:** Requirements research and recommendations only. This report does not implement repository changes, contact the lecturer, change GitHub settings, acquire data, or amend Issues #2 or #25.

---

## Executive finding

FloodRoute's approved design is a bounded academic simulation: a static local OpenStreetMap (OSM) road graph for a small Accra study area; synthetic incidents, responder units, flood/closure states and imperfect reports; an agent that recommends routes and units, replans under specified conditions, records decisions, and abstains or refers when evidence is inadequate; and a human who retains final authority. Alerts are simulated. The project is not a live emergency service, does not contact responders, and must not claim that synthetic evaluation establishes real-world flood or emergency-response performance.

The most defensible governance approach is therefore to **keep the operational experiment synthetic**, use OSM only under its documented ODbL terms, avoid household-level Open Cities flood-history records unless a separate permission and ethics pathway is established, minimise personal information in the repository, and record provenance and generator/evaluation details so results can be reproduced. The DCIT 313 handbook explicitly requires dataset provenance and permissions, safeguards, transparent AI-use disclosure, independent verification, a system/model card, reproducible synthetic data, and a repository free of unapproved personal data and prohibited copies [1].

Five matters remain unresolved and must not be presented as approved:

1. The lecturer's written determination of the ethics pathway for this exact no-participant, synthetic-data project.
2. The authoritative current University of Ghana AI policy text and any DCIT 313-specific disclosure format.
3. Whether the Open Cities household-level flood-history layer has any applicable reuse permission. No suitable licence was identified in the inspected repository metadata; it should be excluded from the current scope.
4. The current operative status and application of the University of Ghana Intellectual Property Policy to this collaborative student project, and who owns the jointly created code.
5. The owner/University's decision on the public repository and previously identified student-identifier exposure, including whether any history remediation is warranted.

**Recommendation:** proceed with OSM plus a fully synthetic scenario generator, retain only non-identifying project metadata, document AI assistance as a research-process disclosure (not as a substitute for human authorship or verification), and obtain written governance determinations before adding human-participant or household-level data, publishing a software licence, or changing repository visibility/history.

## 1. Requirements summary

| Area | Requirement or evidence | FloodRoute application | Status |
|---|---|---|---|
| Course project | The handbook requires a Ghana-relevant problem, visible agent loop, baseline, held-out evaluation, quantitative comparison, failure analysis, data provenance/permissions, safeguards, AI-use disclosure and reproducible project folder [1]. | Document each data source, generator, method, seed, evaluation split, limitation and human-confirmation point. | Mandatory course requirement |
| Intended use | FloodRoute is an academic decision-support simulation; it recommends and drafts, while a human confirms. Alerts are simulated and no real service is contacted [2]. | No live dispatch, real-time emergency integration, public safety claim or operational deployment. | Approved project scope in project materials |
| Data | OSM road network and synthetic incident, unit, flood and closure reports are the intended core [2]. | Use local static OSM extract; synthetic scenario truth must be separated from agent observations. | Project design; implementation evidence still needed |
| Reproducibility | Handbook Template D requires permitted data sources, documented splits or reproducible synthetic generator, saved cases, fixed seeds, regenerated figures/tables and documented choices [1]. | Keep generator version, seed, scenario parameters, dev/test split manifest and run metadata. | Mandatory course requirement |
| Ethics | UG ethics policy and current Research Ethics Unit describe review for research involving human and non-human participants [3][4]. | No interviews, surveys, usability participants or real personal data are planned. Obtain a written determination; do not self-declare formal exemption. | Lecturer/ethics-unit confirmation pending |
| Privacy | Ghana's Data Protection Act 2012 (Act 843) contains data-protection principles and controller/processor obligations; the DPC's current status page marks the Act's legal status as unverified [5][6]. | Design to avoid personal data; do not assume public availability removes privacy obligations. Confirm current law before legal reliance. | Legal status and controller applicability require confirmation |
| OSM | OSM data is ODbL 1.0; public use requires attribution, and adapted databases may carry share-alike obligations [7][8]. | Attribute OSM on maps and in reports; preserve source, extract date, transformations and licence notices. Assess any derived graph/database before redistribution. | Licence terms documented; exact derivative classification depends on implementation |
| Software | UG IP policy page states student-created IP rules, but the accessible PDF's version-control/effective-date information is incomplete [9]. | Do not apply MIT/Apache/GPL unilaterally. Confirm rights of all contributors and University policy first. | Owner/co-author/ORID decision pending |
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

**FloodRoute recommendation:** maintain a concise AI-assistance log identifying the tool, model/version where available, date, task (for example, search-term development, source discovery, summarisation, draft editing or code debugging), and the human verification performed. The log should not imply that an AI tool conducted fieldwork, collected data, ran experiments or independently validated results when it did not. The researcher and team remain responsible for checking primary sources, citations, code, calculations and final claims.

This is a project-research transparency requirement. It does not mean that using AI to conduct literature research is prohibited. It also does not make AI-generated text or unverified references acceptable.

### 2.3 Plagiarism, citation and assessment integrity

The University of Ghana Plagiarism Policy treats unattributed use of another person's words, ideas, methods or results as plagiarism and also addresses unacknowledged reuse of one's own earlier work [11]. The University Turnitin Guidelines caution that a similarity score is an aid rather than an automatic finding of plagiarism; human examination and correct referencing remain necessary [12].

**FloodRoute application:** cite the original paper, dataset, licence or official policy actually consulted. Do not cite a paper merely because another source cited it. Mark whether a source was read in full, in part, or only through an abstract/search result. Quote sparingly and paraphrase accurately. Disclose AI assistance separately from scholarly citations; an AI disclosure does not replace attribution to the original source.

## 3. AI-use disclosure recommendation

### 3.1 Recommended practice

Use a short disclosure in the final report and maintain a more detailed internal AI-use log. The disclosure should describe actual use, not a blanket statement that AI wrote or verified the work.

**Suggested wording (edit to match actual tools and tasks before submission):**

> **AI assistance disclosure:** Generative AI tools were used to support parts of the research and development process, including literature-search planning, discovery and summarisation of potentially relevant sources, brainstorming, and/or drafting or editing where applicable. The project team reviewed the cited sources, checked factual claims and calculations against source material, tested code and results independently, and remains responsible for the final analysis, implementation and conclusions. No AI-generated output was treated as experimental evidence or as a substitute for source verification.

Delete any activity that did not occur. Add the actual tool names and model/version where known, dates or project phase, and the specific contribution. The handbook asks teams to disclose external models, tools, versions, licences and costs [1].

### 3.2 What the disclosure must not claim

- Do not say AI independently verified sources unless a human checked the original sources.
- Do not attribute synthetic observations or experimental results to AI; those must come from the recorded generator and actual runs.
- Do not say an AI tool collected field data or interviewed participants.
- Do not paste confidential, identifiable or unpublished sensitive material into public AI services.
- Do not include fabricated prompts, model versions, dates, citations or results.

### 3.3 Outstanding confirmation

The handbook is available and directly addresses course AI-use. The full current University of Ghana AI Policy text and a DCIT 313-specific declaration template were not retrieved in this research. The University's public policy listing and institutional communications are not substitutes for the full policy document. If the lecturer or Sakai provides a more specific rule, that course instruction takes precedence for the assignment. This report therefore recommends compliance with the handbook but does not claim to quote the complete University-wide AI policy.

## 4. Ethics assessment and approval questions

### 4.1 What FloodRoute currently proposes

The project summary describes:

- A static OSM road graph for a small Accra study area.
- Synthetic incident categories, responder units and flood/closure states.
- A generator with fixed seeds and documented rules.
- Noisy, delayed, partial or false reports presented to the agent.
- Hidden generator ground truth kept separate from the agent's observations.
- Simulated outcomes and decision logs.
- A human confirmation step before any simulated alert draft.
- No real caller, resident, responder or emergency-service data; no interviews or human-participant testing [2].

This is a computational simulation using public geospatial road data and generated scenarios. It does not, as currently described, recruit or interact with human participants.

### 4.2 University ethics framework

The University of Ghana's Policy for the Ethical Conduct of Research addresses research involving human and non-human subjects and applies to research conducted by University staff and students [3]. The University's current Human and Animal Research Ethics Unit states that its committees review proposed research involving human and non-human participants by students, faculty and staff. It currently lists five committees/boards, including the Ethics Committee for Basic and Applied Sciences (ECBAS) [4].

The accessible policy explains review and protection requirements for participant research. It does not clearly establish a formal self-service exemption category for every software-only project using public and synthetic data. The fact that FloodRoute has no planned participants is a strong reason to seek a no-participant/no-review determination; it is not evidence that a formal institutional exemption has already been granted.

### 4.3 Recommended ethics position

**Provisional assessment:** based on the currently approved scope, FloodRoute does not appear to involve human-participant research because it uses no interviews, surveys, experiments on people, usability participants or identifiable human-subject records. A formal ethics clearance requirement may therefore not be triggered by the planned simulation alone. However, the team must not claim “ethics exemption approved” or “ethics clearance not required” without written confirmation.

Before treating the ethics pathway as settled, ask the DCIT 313 lecturer (and, if directed, the University Research Ethics Unit/ECBAS) to confirm in writing:

1. Whether a software-only routing simulation using public OSM road geometry and fully synthetic incident/closure data is outside committee review.
2. Whether the course requires a written no-human-participants/no-review determination to be retained.
3. Whether use of any pre-existing household-level flood-history survey layer changes that determination.
4. Whether any planned usability demonstration, interviews, surveys or evaluation with dispatchers, students or members of the public would require prior ethics review.
5. Which committee or office is competent to issue the determination for a Computer Science project in the College of Basic and Applied Sciences.

Do not recruit participants, conduct interviews, record user feedback as research data, or collect new personal data until the required institutional determination and approvals are in place.

### 4.4 Scope-change triggers

Reassess ethics before any of the following:

- Interviews or questionnaires with residents, dispatchers, emergency personnel or students.
- Observation or recording of real dispatch or emergency-response work.
- Usability testing where participants' responses, behaviour or identifiable feedback become research data.
- Importing household survey records, names, addresses, precise household locations or other identifiable data.
- Accessing restricted operational records or non-public emergency-service datasets.
- Any animal or environmental intervention (not currently part of FloodRoute).

## 5. Privacy and data-minimisation policy

### 5.1 Ghana Data Protection Act: relevant principles and legal-status caveat

The official Data Protection Commission (DPC) copy of the Data Protection Act 2012 (Act 843) sets out principles including accountability, lawfulness, purpose specification, compatibility, quality, openness, security safeguards and data-subject participation. It addresses minimality, specified purposes, retention, security safeguards and breach notification [5].

However, the DPC's current Act page labels the Act's legal status as **not yet verified / being confirmed** [6]. The DPC's page for the proposed Data Protection Bill 2025 describes it as a draft whose consultation closed and which remains under review; it must not be treated as enacted law [6]. This report uses Act 843 as the published statutory text for identifying relevant data-protection principles, but does not give a definitive opinion on the current legal status or application of the Act. Confirm the current Gazette position and obtain qualified advice before relying on it for a legal determination.

### 5.2 Does synthetic data remove privacy risk?

Properly generated synthetic data can avoid using real people's records. But the label “synthetic” is not sufficient by itself. A scenario is not safely synthetic if it copies or encodes a real person's identity, exact home address, household history, phone number, or a distinctive real incident record. A generated point placed at a real household coordinate can also create avoidable disclosure or inference risk.

**FloodRoute rule:** generate fictional incidents, responders, unit IDs, timestamps, closure reports and report sources from documented parameters. Use road-network geometry and non-identifying public place/road references only as needed. Do not seed the generator from household records or copy actual household flood histories into test cases.

### 5.3 Open Cities Accra household flood-history layer

The R-01 research inspected a public Open Cities Accra repository and identified an Alogboshie flood-history GeoJSON layer containing 23 household-level point records. Its schema includes precise location/address-related fields and household flood-history or dwelling attributes. The inspected repository metadata did not identify a clear licence for that layer [13].

This is a material data-governance risk. Publicly accessible files are not automatically licensed for unrestricted reuse, and the presence of household-level location/history fields makes the layer inconsistent with FloodRoute's stated no-personal-data/synthetic-data design.

**Recommendation: exclude this household flood-history layer from the current FloodRoute dataset and generator.** Do not copy it into the FloodRoute repository, use it to tune scenario probabilities, derive identifiable examples, or publish its records. If the team later wishes to use it, first establish the data controller/source, exact licence and reuse permissions, permitted purposes, any consent/ethics conditions, privacy safeguards and lecturer approval. Aggregation alone does not prove that the source's reuse terms have been satisfied.

This exclusion does not prevent use of OSM road geometry under ODbL. It keeps the project aligned with its approved synthetic-data approach.

### 5.4 Minimum data policy for the project

| Data class | Examples | Policy |
|---|---|---|
| Public geospatial base data | OSM roads, junctions, waterways and mapped POIs | Use only with recorded source, extraction date, licence, attribution and transformations. Validate coverage; do not claim that mapped roads/facilities are complete or safe. |
| Synthetic scenario truth | Fictional flood extent/severity, closure and reopen times, true road status | Store separately from agent-visible reports; version generator and seeds; restrict truth to evaluator/outcome simulator where needed. |
| Agent-visible synthetic reports | Noisy, delayed, partial or false reports | Use fictional report IDs and sources; document noise model; never include actual reporter identity or contact details. |
| Synthetic responders/units | Fictional unit ID, class, starting node, speed assumptions | Do not use actual staff names, phone numbers, shift rosters or live unit locations. |
| Project/team administration | Contributor names, role records, commit history | Include only what is required for course collaboration; avoid student ID numbers, private contact details and other unnecessary identifiers in public files. |
| Restricted/household records | Household survey, precise home locations, identifiable incident records | Exclude from current scope. Require explicit permission and separate ethics/privacy review before reconsideration. |
| Credentials/secrets | API keys, passwords, tokens, private keys | Never commit. Use local environment variables or approved secret storage; revoke/rotate immediately if exposed. |

### 5.5 Data handling controls

1. **Collect less:** no real incident narratives, caller details, phone numbers, names, home addresses, health details or responder identities.
2. **Purpose limitation:** use data only for the stated academic simulation and reproducible evaluation.
3. **Separate truth from observation:** the agent must not access hidden ground truth; keep evaluator-only data separate and document the boundary.
4. **Synthetic IDs:** use non-semantic IDs such as `INC-0001` and `UNIT-0001`; do not encode personal information.
5. **Location minimisation:** use road graph nodes/edges and fictional incident points snapped to roads; avoid household coordinates.
6. **Access control:** keep any genuinely restricted material outside the public repository and share only with authorised people.
7. **Retention:** retain source snapshots, generator versions, seeds and test manifests needed for reproducibility; delete accidental personal data from working copies and follow the owner's approved remediation plan.
8. **Incident response:** if a real personal record or credential is accidentally committed, stop further publication, notify the repository owner, and follow an approved response. Rotate credentials first; do not independently rewrite shared history.

A Data Protection Impact Assessment (DPIA) is not recommended as an automatic legal requirement for the current no-personal-data simulation. The DPC publishes DPIA guidance for higher-risk or changed processing, including some new-technology/AI uses [14]. Given the current scope, first confirm whether any personal-data processing actually occurs and whether the DPC guidance applies. If the project later adds real personal data, profiling or decisions affecting individuals, reassess before processing.

## 6. OpenStreetMap attribution and licensing requirements

### 6.1 OSM data licence

OpenStreetMap data is made available under the Open Database License 1.0 (ODbL). OSM permits copying, distribution and adaptation subject to attribution and applicable share-alike requirements. OSM's documentation is separately licensed under CC BY-SA 2.0; do not confuse the documentation licence with the map-data licence [7].

The OpenStreetMap Foundation's attribution guidance explains that public use of a Produced Work requires a notice that makes users aware that the content came from OpenStreetMap. It gives guidance for maps, databases, static outputs and routing products [8]. The ODbL legal text takes precedence over guidance if there is any inconsistency.

### 6.2 FloodRoute implications

- Record the exact OSM extract source, date/time of acquisition, geographic bounding box, network type/filter, processing steps, manual edits and software used.
- Preserve the OSM copyright and ODbL notices with the source extract and derived-data documentation.
- Put attribution visibly on any public map, screenshot or visualisation that uses OSM data.
- Include attribution in the README, report and data provenance/licensing document.
- If distributing an adapted/derived database, assess ODbL share-alike obligations before release. Do not assume that a graph export, filtered road network or transformed database is automatically outside ODbL.
- Keep the software licence separate from the OSM data licence. MIT for original code does not relicense OSM data or override ODbL.
- OSM road/facility completeness is not guaranteed by licensing; data quality and suitability for emergency routing must be tested and described separately.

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

### 7.2 Recommendation

**Provisional recommendation: MIT for original FloodRoute source code**, because it is straightforward for a small academic prototype and supports reuse by future students. This is not an approval to add a `LICENSE` file yet.

Before adding any licence, confirm:

1. Who authored each material code/document contribution and whether authorship is joint.
2. Whether the project used substantial University resources, grant funding, commissioned work, sponsor terms or other agreements that affect ownership.
3. Whether the current University IP Policy applies and whether ORID must be consulted.
4. Whether all relevant rights holders agree to the selected licence.
5. Whether any third-party code, templates, datasets or generated assets impose separate terms.

The University of Ghana Intellectual Property Policy available through the University's research office says that it applies to students and employees and addresses student-created IP and University academic-use rights. However, the accessible PDF has incomplete version-control/effective-date information, so its current operative status and application to this team project must be confirmed with ORID [9].

A group leader should not unilaterally license code authored by other members. Do not put OSM extracts or OSM-derived databases under MIT merely because the project code uses MIT. Maintain a dependency and third-party asset licence inventory.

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
| Ethics pathway | Treat current work as no-participant computational simulation; request written no-review/ethics-pathway determination. | DCIT 313 lecturer; University ethics office/ECBAS if referred. | Written response, date, office/committee and scope described. |
| AI-use disclosure | Follow handbook: disclose actual tool/model use, tasks and verification; retain a shared log. | Group leader/team; lecturer if format differs. | AI-use log and final disclosure. |
| Data-source scope | Use static OSM and synthetic scenarios; exclude household-level Open Cities flood-history layer from current scope. | Group leader/team; lecturer if a proposed change is considered. | Source register and written scope decision. |
| OSM terms | Attribute OSM and assess ODbL before distributing any adapted database. | Data lead and group leader. | Extract metadata, licence notice and distribution assessment. |
| Software licence | MIT is a provisional preference for original code only. | All relevant contributors/rights holders; ORID/University as applicable. | Contributor/ownership confirmation and approved licence decision. |
| Personal data in repository | Minimise/remove unnecessary student identifiers and never publish credentials. | Repository owner and team. | Issue #25 audit and approved remediation record. |
| Repository visibility/history | Do not change visibility or rewrite history until exposure and owner review are complete. | Repository owner/org authority and team. | Explicit decision and cleanup plan. |
| Data controller/registration | Do not assume registration is or is not required; identify who determines purposes/means for any personal-data processing. | University/repository owner and DPC/legal adviser if necessary. | Written determination if personal data processing occurs. |
| Publication beyond coursework | No independent journal/conference submission or release of restricted data without supervisor/co-author review. | Lecturer/supervisor and co-authors. | Written approval, authorship and data-sharing decision. |

## 10. Compliance checklist by project stage

### A. Study-area and source research
- [ ] Use only sources whose provenance and permitted reuse can be established.
- [ ] Distinguish OSM data from other Open Cities/community survey datasets.
- [ ] Record citation, source owner, URL, access date, licence and extent actually reviewed.
- [ ] Do not copy household-level flood-history records into the project.
- [ ] Do not publish personal data or unsupported claims about actual road safety.

### B. OSM acquisition and graph preparation
- [ ] Acquire a static local extract through the approved data-acquisition workflow; no runtime API/download helper.
- [ ] Record extract date, bounding box, source URL/provider, network filter, OSM attribution and ODbL.
- [ ] Preserve licence/provenance metadata with the extract and transformed graph.
- [ ] Document manual edits and validation; do not imply OSM is complete or operationally verified.
- [ ] Assess ODbL obligations before redistributing an adapted database.

### C. Synthetic scenario generation
- [ ] Generate fictional incidents, units, closures and reports.
- [ ] Record generator version, parameter definitions, random seeds and output schema.
- [ ] Keep hidden ground truth separate from agent-visible noisy/delayed/partial reports.
- [ ] Ensure the agent cannot access generator rules or hidden truth through its inputs.
- [ ] Avoid copying real incident narratives, household records or real person/location identifiers.
- [ ] Label synthetic scenarios and outcomes as simulated, not historical observations.

### D. Evaluation and experiment records
- [ ] Keep development and held-out test sets separate and freeze test cases before final comparison.
- [ ] Record seeds, thresholds, model/algorithm versions, configurations and run metadata.
- [ ] Reproduce figures/tables from saved cases and source code.
- [ ] Report safe-arrival rate under synthetic conditions, not real emergency-response improvement.
- [ ] Include failure cases, uncertainty, abstentions and limitations.
- [ ] Do not fabricate runs, ground truth, sample sizes, citations or confidence intervals.

### E. Demonstration and system/model card
- [ ] State intended user and included/excluded uses.
- [ ] State that the prototype is academic and simulated, not connected to NADMO, 112, fire service or live traffic.
- [ ] Show recommendation, explanation, abstention/referral and human confirmation.
- [ ] State data sources/licences, synthetic generator, evaluation design and limitations.
- [ ] Show no real alert is sent and no real emergency decision is made.
- [ ] Include visible OSM attribution on maps and screenshots.

### F. Report and AI-assisted research
- [ ] Cite sources actually consulted and distinguish full-text review from abstract/snippet review.
- [ ] Verify references, numerical claims, legal status and licence terms.
- [ ] Include a truthful AI-assistance disclosure and maintain the team AI-use log.
- [ ] Ensure every team member can explain submitted text, code and results.
- [ ] Do not treat an AI-generated answer as primary evidence.

### G. Repository and team maintenance
- [ ] No passwords, tokens, API keys, private keys or secrets in files or history.
- [ ] No unapproved personal/household records or prohibited dataset copies.
- [ ] Remove unnecessary student identifiers from public-facing artefacts after owner approval.
- [ ] Keep a source/licence register and third-party dependency inventory.
- [ ] Review staged diffs before committing; avoid indiscriminate staging.
- [ ] Record owner decisions on visibility, history remediation and software licensing.
- [ ] Keep research decisions in the decision register; do not mark unresolved items approved.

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

### Evidence limitations

- The full current University of Ghana AI Policy was not retrieved. The handbook's AI-use section is available and is the directly applicable course source.
- No written lecturer/ethics-unit determination for FloodRoute's exact project scope was available.
- The DPC itself marks the current legal status of Act 843 as unverified; this report is not a legal opinion.
- The accessible UG IP Policy copy does not clearly establish its current effective version. ORID confirmation is needed before licensing code.
- The Open Cities household dataset's reuse licence was not established from the inspected repository metadata. It is therefore excluded rather than presumed open.
- This report does not constitute the fresh file-by-file and Git-history audit assigned to Issue #25. It uses the previously reported repository exposure context and recommends that #25 complete the detailed audit.
- No new data was acquired, no participant was contacted, no experiment was run, no repository setting was changed, and no GitHub issue was edited.

---

## Final recommendation for the R-02 decision register

Record the following as **proposed, pending approval**:

1. FloodRoute remains a no-participant, human-in-the-loop academic simulation using static OSM and fully synthetic incidents, units, floods and reports.
2. Exclude the Open Cities household flood-history GeoJSON layer unless separate licence, permission, privacy and ethics review establishes a lawful and approved use.
3. Follow the DCIT 313 handbook's AI-use disclosure and independent-verification requirements; maintain an accurate shared AI-use log.
4. Attribute OSM and preserve ODbL provenance; separately assess any derived database before distribution.
5. Prefer MIT for original code only after contributor ownership and University IP requirements are confirmed.
6. Minimise student identifiers in public artefacts; complete Issue #25 before any visibility or history-remediation decision.
7. Obtain written lecturer/University determinations for ethics pathway, AI policy details, IP/licensing authority and any future use of human or household data.

**R-02 completion status:** research draft prepared; group-leader review and the decisions above remain pending. This report does not close Issue #28 by itself.
