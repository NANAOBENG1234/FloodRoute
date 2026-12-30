# Draft GitHub Issue Updates (DO NOT POST)

Prepared 2026-12-30. Recheck live issue state before any posting. Do not post/close/edit issues.

## Issue #1 draft comment (evidence summary)

**Proposed decision:** KEEP OPEN (PARTIAL).

### Team decision (recorded)
- Team agreed on **Alajo Central** as the experimental core study area (EV-007).
- Recorded as team agreement confirmed by project owner Agyeman Benedict Nana Obeng (NANAOBENG1234, Group Leader/Project Owner), 2026-12-30 session record.
- No written meeting minutes/attendee list/vote record found in repository; documentary record missing (must be added if available). Do not invent meeting records.
- **Construction method:** clipped nearest-node/Voronoi partition using Alajo Central and Quaye Mensah OSM neighbourhood nodes, clipped to Alajo parent boundary.
- **Geometric containment validation:** passed for Alajo Central (EV-004).
- **Quaye Mensah** remains alternative partition within Alajo parent (not selected). **Alajo parent polygon** is containment mask, not experimental core.
- **No test-set performance** used to choose or tune boundary.

### Technical acceptance caveat (separate from team agreement)
Team agreement does **not** by itself establish route-ready graph, justified extraction extent, or complete four-candidate comparison.

### Evidence summary (local, not pushed as issue update)
- Alajo parent/core/Quaye artifacts: `data/study_area/` (EV-001..EV-006). Source: Geofabrik Ghana `ghana-261229.osm.pbf` SHA-256 `009479a5145628844e5cc7b9149fe4ce15112b0791261bf4b2f261a6e0ec1244`, snapshot 2026-12-29 / 2026-12-29T21:22:51Z UTC. © OpenStreetMap contributors, ODbL 1.0.

### Criteria status
| Criterion | Status | Evidence |
|---|---|---|
| Boundary file / exact coordinates committed | PARTIAL (local commits on research branch, not pushed) | `data/study_area/alajo_study_area_boundaries.geojson` (8287bbf/0179a69+) |
| Selection note with criteria/comparison/decision/rejected candidates | PARTIAL | `alajo_study_area_validation_note.md`, `docs/DATA_AND_SIMULATION.md`, `docs/FOUR_CANDIDATE_COMPARISON.md`; full 4-area comparable metrics incomplete (EV-012) |
| Decision made by team, not inferred from test performance | PASS (team agreement recorded; documentary record missing) / PARTIAL (doc record missing) | EV-007, EV-025 |
| DATA_AND_SIMULATION.md §2 and checklist updated to reference selected boundary artifact | PARTIAL | updated locally; needs review/merge as applicable |

### Remaining blockers (technical acceptance)
- Fresh comparable evaluation for Alogboshie, Nima, Akweteman/Akweteyman using same snapshot/rules (EV-012).
- Resolve Akweteman/Akweteyman naming with geometry/source evidence.
- Justified extraction boundary/buffer (no 500 m default) (EV-013).
- Route-ready directed road graph (one-way/turn restrictions/access/conditional) (EV-014).
- Independent facility verification (EV-015).
- Documentary team record for Alajo Central decision (minutes/attendance/vote) if available.

## Issue #2 draft comment (governance summary)

**Proposed decision:** KEEP OPEN (PARTIAL).

### Confirmed / recorded
| Item | Status | Evidence |
|---|---|---|
| ODbL 1.0 for 3 specified OSM-derived DB artifacts only | OWNER DECISION (recorded) | EV-008; 2026-12-30; individual owner decision; not legal advice |
| Team agreement on Alajo Central selection | TEAM AGREEMENT CONFIRMED BY PROJECT OWNER (doc record missing) | EV-007, EV-025 |
| Public OSM + synthetic/offline scope (no human-subject data at this stage) | PROPOSED SCOPE | docs/proposal/checklist; authority confirmation still required |

### Pending
| Item | Status | Next action |
|---|---|---|
| Ethics/lecturer/authority confirmation | PENDING | Review UG Research Ethics Policy (EV-022); obtain written confirmation/exemption determination |
| AI-use policy confirmation/format | PENDING | Review UG AI policy PDF (EV-023) and course-specific instructions; news article is lead only (EV-024) |
| Team roles confirmation | PENDING | Record actual team confirmation |
| Code licence | PENDING | Owner selects after dependency/course review |
| Repo visibility/identifier redaction decision | PENDING | Owner explicit decision; risk report needed |

No unrelated governance item claimed resolved. No lecturer/ethics-approval claimed.
