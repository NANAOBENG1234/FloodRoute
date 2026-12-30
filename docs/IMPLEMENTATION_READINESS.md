# Implementation Readiness Matrix

**Date:** 2026-12-30 | **Checkpoint:** `8287bbf65579bc7e29f4076676b4d8649b60e11c`

## Decision
**NOT READY for real-area implementation claims. READY for controlled synthetic-prototype implementation continuation** (offline, synthetic fixtures, no live dispatch), with research/governance gates tracked.

## Gates

| Gate | Type | Status | Blocks | Evidence | Action |
|---|---|---|---|---|---|
| Repo checkpoint integrity | Research/process | PASS | — | EV-009 | Preserve commit; no amend. |
| Alajo evidence artifacts present | Research | PASS | — | EV-001..EV-006 | Keep intact. |
| Owner study-core decision recorded | Governance/decision | PASS (owner only) | Team sign-off still needed for Issue #1 | EV-007 | Do not present as team approval. |
| ODbL decision for 3 OSM DB artifacts | Governance | PASS (scoped) | Unrelated code/doc licence unresolved | EV-008 | Keep scoped. |
| Four-candidate comparable comparison | Research | PENDING | Issue #1 closure / final area claim | EV-012 | Obtain defensible boundaries + same-snapshot metrics. |
| Extraction extent/buffer justification | Research | PENDING | Real graph extraction | EV-013 | Define measurable criteria; no 500m default. |
| Route-ready directed graph | Research/engineering | FAIL (not ready) | Real OSM routing claims | EV-005, EV-011 | Build reproducible OSM->directed graph pipeline + tests. |
| Facility operational verification | Research | PENDING | Responder-base claims | EV-015 | External verification required. |
| Ethics confirmation | Governance | PENDING | Milestone/governance closure | GOV-001 | Lecturer confirmation needed. |
| AI-use policy confirmation | Governance | PENDING | Submission compliance | GOV-002 | Obtain policy; update log factually. |
| Team roles confirmation | Governance | PENDING | Issue #2 closure | GOV-003 | Record real confirmation. |
| Code licence | Governance | PENDING | Release/licensing clarity | GOV-005 | Owner decision needed. |
| Repo visibility/identifier decision | Governance | PENDING | Public exposure risk | GOV-006 | Owner decision needed. |

## Can proceed now (safe parallel)
- Synthetic-fixture algorithm/search/replanning/abstention tests and docs.
- Graph-readiness design/specs and test fixtures (no real-data claims).
- Documentation hardening and evidence ledger maintenance.

## Must remain deferred
- Claims of real-world routing/readiness/operational facility status.
- Final study-area closure without four-candidate evidence + team sign-off.
- Live dispatch/production deployment.
- Posting/closing GitHub issues.
