# Draft GitHub Issue Updates (DO NOT POST)

Prepared 2026-12-30. Recheck live issue state before any posting. Do not post/close/edit issues.

## Issue #1 draft comment (evidence summary)

**Proposed decision:** KEEP OPEN (PARTIAL).

### Evidence summary (local, not yet pushed as PR/issue update)
- Alajo parent boundary + Alajo Central core + Quaye Mensah alternative artifacts prepared/reviewed in `data/study_area/` (EV-001..EV-006). Source: Geofabrik Ghana `ghana-261229.osm.pbf` SHA-256 `009479a5145628844e5cc7b9149fe4ce15112b0791261bf4b2f261a6e0ec1244`, snapshot 2026-12-29 / 2026-12-29T21:22:51Z UTC. © OpenStreetMap contributors, ODbL 1.0.
- Project-owner decision recorded (individual, 2026-12-30, Agyeman Benedict Nana Obeng, NANAOBENG1234): Alajo Central selected as experimental core. **Not team/lecturer approval. No test-result-based boundary tuning.**

### Criteria status
| Criterion | Status | Evidence |
|---|---|---|
| Boundary file / exact coordinates committed | PARTIAL (local commit on research branch) | `data/study_area/alajo_study_area_boundaries.geojson` (commit `8287bbf65579bc7e29f4076676b4d8649b60e11c`) |
| Selection note with criteria/comparison/decision/rejected candidates | PARTIAL | `alajo_study_area_validation_note.md`, `docs/DATA_AND_SIMULATION.md`; full 4-area comparison still incomplete |
| Decision made by team, not inferred from test performance | PENDING | Owner decision recorded; team sign-off missing |
| DATA_AND_SIMULATION.md §2 and checklist updated | PARTIAL | updated locally; needs review/merge as applicable |

### Remaining blockers
- Fresh comparative evaluation of Alajo vs Alogboshie, Nima, Akweteman/Akweteyman with same snapshot/rules.
- Justified extraction boundary/buffer (no 500 m default).
- Route-ready directed road graph (one-way/turn restrictions/access).
- Independent facility verification.
- Team sign-off / acceptance.

## Issue #2 draft comment (governance summary)

**Proposed decision:** KEEP OPEN (PARTIAL).

### Confirmed / recorded
| Item | Status | Evidence |
|---|---|---|
| ODbL 1.0 for 3 specified OSM-derived DB artifacts only | OWNER DECISION (recorded) | EV-008; 2026-12-30; individual owner decision; attribution/provenance retained |
| Public OSM + synthetic/offline scope (no human-subject data at this stage) | PROPOSED SCOPE | docs/proposal/checklist; lecturer confirmation still required |

### Pending
| Item | Status | Next action |
|---|---|---|
| Ethics/lecturer confirmation | PENDING | Obtain explicit lecturer/course confirmation; record date/reply |
| AI-use policy confirmation/format | PENDING | Obtain official course policy; update ai_use_log factually |
| Team roles confirmation | PENDING | Record actual team confirmation |
| Code licence | PENDING | Owner selects after dependency/course review |
| Repo visibility/identifier redaction decision | PENDING | Owner explicit decision; risk report needed |

No unrelated governance item claimed resolved. No team/lecturer approval claimed.
