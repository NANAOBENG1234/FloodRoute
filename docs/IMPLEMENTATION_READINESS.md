# Implementation Readiness Matrix

**Date:** 2026-12-30 | **Checkpoint:** `8287bbf65579bc7e29f4076676b4d8649b60e11c` | **Docs commit:** `0179a69f36426b4ba458b650555a0d4fff2d9fcd`

## Decision
**NOT READY for real-area implementation claims. READY for controlled synthetic-prototype implementation continuation** (offline, synthetic fixtures, no live dispatch), with research/governance gates tracked.

## Team decision (recorded)
- Alajo Central is the **team-agreed experimental core** (team agreement confirmed by project owner Agyeman Benedict Nana Obeng, 2026-12-30 session record). No written meeting minutes/attendee list/vote record found in repo (documentary record missing). **Not reopened.**
- Team agreement is distinct from technical acceptance: it does **not** establish route-ready graph, justified extraction extent, or complete four-candidate comparison.

## Gates

| Gate | Type | Status | Blocks | Evidence | Action |
|---|---|---|---|---|---|
| Repo checkpoint integrity | Research/process | PASS | — | EV-009, EV-021 | Preserve commits; no amend. |
| Alajo evidence artifacts present | Research | PASS | — | EV-001..EV-006 | Keep intact. |
| Team agreement on Alajo Central selection | Decision | PASS (team agreement confirmed by project owner; documentary record missing) | Documentary record | EV-007 updated | Add written record if available; do not invent. |
| Technical acceptance of selection | Research | PENDING | Issue #1 closure / real-area claims | EV-012,013,014,015 | Complete comparison/extraction/graph/facility evidence. |
| ODbL decision for 3 OSM DB artifacts | Governance | PASS (scoped) | Unrelated code/doc licence unresolved | EV-008 | Keep scoped. |
| Four-candidate comparable comparison | Research | PENDING | Issue #1 closure | EV-012, EV-017-020 | Obtain defensible boundaries + same-snapshot metrics for all 4. |
| Extraction extent/buffer justification | Research | PENDING | Real graph extraction | EV-013 | Define measurable criteria; no 500m default. |
| Route-ready directed graph | Research/engineering | FAIL (not ready) | Real OSM routing claims | EV-005, EV-011 | Build reproducible OSM->directed graph pipeline + tests. |
| Facility operational verification | Research | PENDING | Responder-base claims | EV-015 | External verification required. |
| Ethics confirmation | Governance | PENDING | Milestone/governance closure | GOV-001, EV-022 | Lecturer/appropriate ethics authority confirmation needed. |
| AI-use policy confirmation | Governance | PENDING | Submission compliance | GOV-002, EV-023, EV-024 | Confirm official policy text/status; update log factually. |
| Team roles confirmation | Governance | PENDING | Issue #2 closure | GOV-003 | Record real confirmation. |
| Code licence | Governance | PENDING | Release/licensing clarity | GOV-005 | Owner decision needed. |
| Repo visibility/identifier decision | Governance | PENDING | Public exposure risk | GOV-006 | Owner decision needed. |

## Can proceed now (safe parallel)
- Synthetic-fixture algorithm/search/replanning/abstention tests and docs.
- Graph-readiness design/specs and test fixtures (no real-data claims).
- Documentation hardening and evidence ledger maintenance.

## Must remain deferred
- Claims of real-world routing/readiness/operational facility status.
- Final Issue #1 technical acceptance without comparison/extraction/graph/facility evidence.
- Live dispatch/production deployment.
- Posting/closing GitHub issues.
