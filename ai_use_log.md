# AI-Use Log — FloodRoute

**Course:** DCIT 313 — Artificial Intelligence  
**Milestone:** 2 — Project Proposal and Design; implementation pass toward Milestones 3–4  
**Team ID:** G## (insert team number)  
**Date:** Thursday, 26 November 2026 (documentation pass); 23 December 2026 (implementation pass); 29 December 2026 (web app pass)

This log records how AI assistance was used in the preparation of the FloodRoute documentation and, separately, in the implementation pass. It is intended to support transparency and to help the team verify every claim and code change before submission.

## 1. Team declaration

The team brief records:

> Brainstorming, structuring and drafting of this proposal were assisted by Claude (Anthropic). The team is responsible for checking every citation against its original source and for the final content.

## 2. Assistance recorded in this documentation pass

| Date | Tool / model | Purpose | Output | Human review |
|---|---|---|---|---|
| 26 November 2026 | Claude (Anthropic), as recorded in the team brief | Brainstorming, structuring, and drafting of the original proposal content | The project brief supplied to this documentation pass | Team to verify |
| 26 November 2026 | OpenCode with DeepSeek V4.1 Flash Free | Restructuring the brief into the 27-section Milestone 2 report; drafting the README, pitch, checklist, and this log; consistency and link checking; placeholder audit | The documentation set in this repository | Team to review and approve |
| 23 December 2026 | OpenCode with DeepSeek V4.1 Flash Free | Implementation assistance under the user's direction: Python package, configs, synthetic fixture script/data, automated tests, demo/CLI, smoke artifacts, draft architecture/datasheet/testing/status documentation, README status update, local git branch/commit preparation | Uncommitted/local implementation work on branch `feat/agent-core` (synthetic fixtures only) | Team to review, understand, test, own and approve before submission |
| 29 December 2026 | OpenCode with DeepSeek V4.1 Flash Free | Web app assistance under the user's direction: offline loopback request portal and human-in-the-loop dispatch console, route-guidance UI, request queue/tracker, `serve` subcommand, `referral_override` engine hook, 50 web app tests, README/status/AI-use log updates and PR preparation | Local web app on branch `feat/dispatch-console` (synthetic fixtures only; simulation only; no real emergency channel) | Team to review, understand, test, own and approve before submission |

## 3. Scope of AI assistance

Documentation pass (26 November 2026):

- Organising the supplied brief into the required report structure.
- Expanding the brief into formal academic prose while preserving its facts, research question, and hypotheses.
- Drafting the README, the three pitch versions, the submission checklist, and this log.
- Checking consistency of names, student IDs, dates, metrics, and scope across documents.
- Checking internal Markdown links and reviewing Mermaid diagram syntax.
- Identifying placeholders and outstanding evidence.
- Suggesting defence questions and claim-discipline wording for the pitch.

Implementation pass (23 December 2026), requested by the user ("start building this"):

- Writing the offline Python package under `src/floodroute/`: graph model/loader/validation, report parsing, risk estimator, B0/B1/P1/P2 search, unit selection, synthetic flood generator, outcome simulator, human gate, trip engine/agent, decision log, statistics, evaluation harness, demos and CLI.
- Creating the versioned configuration files and the clearly labelled synthetic fixture graph/units/susceptibility/manifest scripts and data.
- Writing the pytest suite on synthetic/hand-built graphs and fixing test failures found during the pass.
- Generating labelled synthetic fixture smoke/demo artifacts under `results/`.
- Drafting implementation status, architecture, datasheet-draft and testing/evaluation notes; updating the README status and this AI-use log.
- Preparing local git branch/commit changes on `feat/agent-core` at the user's direction (no push, no PR, no real-data claims).

Web app pass (29 December 2026), requested by the user after clarifying the app scope (locality emergency request → incoming queue → dispatch guidance):

- Building the offline, loopback-only local web app (`src/floodroute/webapp.py`, `src/floodroute/web/`): request portal, request queue and requester tracker, dispatch console, map, locally computed turn-by-turn guidance, decision gate, simulated alert drafts and evaluator-only outcome display.
- Adding the `serve` CLI subcommand and the `referral_override` hook to the trip engine so an explicit dispatcher override after pre-dispatch abstention is re-validated by the agent.
- Writing 50 web app tests (`tests/test_webapp.py`) and fixing defects found during browser smoke checks and test runs.
- Updating README, `docs/IMPLEMENTATION_STATUS.md` and this log; the feasibility of opening an issue/PR on `feat/dispatch-console` for team review.
- No real geocoding, real alerts, emergency-service integration, external network calls, new data or final results were added.

## 4. What AI assistance was not used for

Throughout:

- Obtaining or inventing real OpenStreetMap data, data-access evidence, download dates, real graph counts, ethics approval, lecturer confirmation, team ID or citations.
- Generating final experimental results, statistically valid Accra findings, or claiming support for H1.
- Contacting any emergency service, sending any real alert, or processing personal data.
- Making ethical, academic, or operational decisions on behalf of the team.

Documentation pass specifically: AI did not implement code during the 26 November pass.

Implementation pass specifically: AI did **not** tune parameters on real data, create or access real incident/unit/hospital locations, run the final frozen 200-case experiment, claim fixture smoke numbers as experimental results, or make real-dispatch approvals. Every parameter and fixture seed is an explicit initial assumption or synthetic fixture choice, documented as such.

Web app pass specifically: AI did **not** add real address lookup/geocoding, connect to emergency services, send real alerts or messages, add external network resources, present synthetic fixture routes as real Accra navigation, or produce final experimental results. Locality requests are placed on synthetic fixture junctions only.

## 5. Verification responsibilities

Before submission, the team must verify:

| Item | Owner | Status |
|---|---|---|
| Every citation against its original source | Research and Reporting Lead | Outstanding |
| Team ID, repository URL, and team roles | All | Outstanding |
| OSM download date, node/edge counts, and data-access screenshot/output | Data and Evaluation Lead | Outstanding |
| Ethics confirmation date and lecturer reply | Problem and Ethics Lead | Outstanding |
| AI-use declaration against the course policy | Problem and Ethics Lead | Outstanding |
| All placeholders in the report, README, pitch, and checklist | Research and Reporting Lead | Outstanding |
| Technical claims about A*, admissibility, and replanning | Agent and System Lead | Team review required |
| Code review and independent verification of the implementation, tests, configs and fixture/smoke artifacts | Software and Testing Lead + all members | Outstanding |
| Confirm all smoke/demo outputs remain labelled synthetic/non-final and are never presented as final results | Agent and System Lead | Required before submission |
| Confirm no real OSM data or data-access claims were invented; real OSM extraction still required | Data and Evaluation Lead | Outstanding |

## 6. Course policy

The course policy on AI assistance is not reproduced here. The team must confirm the policy and adjust this log and the declarations in the report and README if required.

- Policy reference: [Insert course policy reference]
- Confirmation date: [Insert]
- Confirmed by: [Insert]

## 7. Change log

| Date | Change | Author |
|---|---|---|
| 26 November 2026 | Initial Milestone 2 documentation set created from the team brief | OpenCode / DeepSeek, for team review |
| 26 November 2026 | Placeholder audit and internal link check completed | OpenCode / DeepSeek, for team review |
| 23 December 2026 | Synthetic-fixture core implementation, tests, configs, fixture/smoke scripts, docs drafts, README update and AI-use log update | OpenCode / DeepSeek, for team review |
| 23 December 2026 | Local implementation committed on branch `feat/agent-core`; no push to GitHub | OpenCode / DeepSeek, for team review |
| 29 December 2026 | Offline request portal + dispatch console, 50 web app tests, engine `referral_override` hook, README/status updates; branch `feat/dispatch-console` for issue #39 | OpenCode / DeepSeek, for team review |

## 8. Team sign-off

| Member | Student ID | Signature / confirmation | Date |
|---|---|---|---|
| Akuffo Samuel | 22324067 | [Insert] | [Insert] |
| Eugene Eduful | 22383968 | [Insert] | [Insert] |
| Henry Jagoi | 22394283 | [Insert] | [Insert] |
| Francis Akuamoah | 22301634 | [Insert] | [Insert] |
| Agyeman Benedict Nana Obeng | 22395054 | [Insert] | [Insert] |

By signing off, each member confirms that they have reviewed the documentation, checked the claims in their area of responsibility, and accept the final content.
