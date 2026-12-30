# Research Evidence Ledger

**Repository:** `NANAOBENG1234/FloodRoute`
**Branch/worktree:** `research/alajo-study-area-validation` / `C:\tmp\FloodRoute-Alajo-Research`
**Checkpoint (full SHA):** `8287bbf65579bc7e29f4076676b4d8649b60e11c` (base `29308d56d350fb8a44a079de5ab88cdb0988399a`)
**Ledger date:** 2026-12-30 (UTC, recorded in this session)
**Rule:** Every acceptance claim must map to evidence IDs. Missing evidence is `PENDING` (not fabricated).

## Evidence IDs

| ID | Type | Date (UTC/date) | Source / artifact | What it supports | Limitations |
|---|---|---|---|---|---|
| EV-001 | Source fact | 2026-12-29T21:22:51Z | `data/study_area/alajo_osm_source_and_validation_manifest.json` (source section); source file `ghana-261229.osm.pbf` (not committed) | OSM source provenance: Geofabrik Ghana extract, filename/size/SHA-256/replication seq/base URL/osmium version recorded. | Raw PBF not in repo; independent re-download hash not re-verified in this session. |
| EV-002 | Derived measurement | 2026-12-29 snapshot | `data/study_area/alajo_osm_source_and_validation_manifest.json`, `data/study_area/alajo_study_area_boundaries.geojson`, `data/study_area/alajo_study_area_validation_note.md` | Alajo parent OSM relation 20423074 geometry/metrics (108.70078350913083 ha, 5138.522340424784 m, EPSG:32630 measurement; OGC:CRS84 coords) and validation (6 outer ways, closed ring, valid, no holes). | OSM-derived boundary, not official surveyed/electoral boundary. |
| EV-003 | Derived measurement | 2026-12-29 snapshot | same as EV-002 | Neighbourhood-node containment: Alajo Central 12806209012 inside; Quaye Mensah 12806209013 inside; Aryee Diki 12806209011 outside (285.52 m). | Tagged `place=neighbourhood` scope only; not official locality proof. |
| EV-004 | Derived measurement | 2026-12-29 snapshot | same as EV-002 | Voronoi core construction/metrics: Alajo Central 79.65043081533229 ha (73.2749%), Quaye 29.050352693799365 ha (26.7251%), separation 425.78 m, bisector 212.89 m, area-sum diff 8.38e-09 m², proper subset/outside-parent 0.0 m². | OSM-derived geometry; not official boundary. |
| EV-005 | Derived measurement | 2026-12-29 snapshot | `data/study_area/alajo_road_network_summary.json`, manifest | Undirected topological road screening (not route-ready): parent 172 ways/850 edges/819 nodes/3 components/99.29% largest/22.04 km; Alajo Central 118/662/644/4/98.34%/15.58 km; Quaye 66/200/199/6/70.00%/6.46 km. | No one-way/turn/conditional access/vehicle-dimension/ground-survey; clipped unsimplified segment MultiGraph; bbox capture rule may miss unusual long ways. |
| EV-006 | Source fact (mapped) | 2026-12-29 snapshot | manifest `facilities` | Citadel Hospital node 8070168590 inside core; nearest screened graph node 6061293419 at 26.18 m. Abelemkpe Fire Station 5916096098 outside parent (1186.7 m). | OSM tag only; not operational/staffed/authorised responder-base verification. |
| EV-007 | Project-owner decision | 2026-12-30 | `data/study_area/*` owner_decision fields, `docs/DATA_AND_SIMULATION.md` | Agyeman Benedict Nana Obeng (NANAOBENG1234, Group Leader/Project Owner) selected Alajo Central as experimental core (individual decision; not team/lecturer approval). | Not team sign-off; Issue #1 remains open. |
| EV-008 | Project-owner decision | 2026-12-30 | manifest/licensing_status, note, DATA_AND_SIMULATION.md | ODbL 1.0 applied to the 3 specified OSM-derived DB artifacts only (boundaries, manifest, road-network summary); attribution/provenance retained. Not legal advice; not team/lecturer approval. | Does not cover unrelated docs/source code; Issue #2 remains open. |
| EV-009 | Source fact (repo) | 2026-12-30 | git history/worktree | Checkpoint commit `8287bbf65579bc7e29f4076676b4d8649b60e11c` on `research/alajo-study-area-validation`, 1 ahead of origin, clean status, 6 intended files only. | Local/remote choreography divergence exists elsewhere (chore branch) but not touched. |
| EV-010 | Source fact (GitHub) | 2026-12-30 (rechecked) | `gh issue view 1/2 --repo NANAOBENG1234/FloodRoute` | Issue #1 and #2 OPEN, no comments, unchanged at recheck. | Live state may change before posting; recheck required before any future post. |
| EV-011 | Source fact (code) | 2026-12-30 | `src/floodroute/graph/model.py`, `loader.py` | Current graph loader expects prepared local JSON (`EPSG:4326`), validates coords/length/speed/duplicates/components; uses haversine and speed table; no OSM tag extraction/one-way/turn-restriction/conditional-access parsing pipeline. | Prototype fixture loader, not OSM-to-route-ready graph builder. |
| EV-012 | Pending | — | — | Four-candidate comparable boundary/road/facility metrics for Alogboshie, Nima, Akweteman/Akweteyman (same snapshot/rules) not produced. | Blocks Issue #1 acceptance. |
| EV-013 | Pending | — | — | Extraction boundary/buffer justification (reproducible, non-arbitrary) not selected. | Blocks Issue #1. |
| EV-014 | Pending | — | — | Route-ready directed graph (one-way/turn restrictions/access/conditional rules) not demonstrated. | Blocks implementation safety for real OSM graph. |
| EV-015 | Pending | — | — | Independent facility operational verification not obtained. | Mapped OSM evidence only. |
| EV-016 | Pending | — | — | Team confirmation/lecturer ethics confirmation/AI policy confirmation/code licence/repo-visibility owner confirmation not evidenced. | Blocks Issue #2/governance closure. |
