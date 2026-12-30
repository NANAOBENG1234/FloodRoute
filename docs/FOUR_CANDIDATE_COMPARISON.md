# Four-Candidate Study-Area Comparison (Issue #1)

**Status:** PARTIAL / PENDING. No fabricated boundaries, metrics, or decisions. No test-set performance used.
**Team decision (recorded):** Alajo Central is the team-agreed experimental core study area (team agreement confirmed by project owner Agyeman Benedict Nana Obeng, 2026-12-30 session record; no written meeting minutes/attendee list/vote record found in repo - documentary record missing). This selection is not reopened. Team agreement does **not** by itself satisfy technical acceptance criteria (extraction extent, route-ready graph, full comparable four-area evidence).

## Candidates (from Issue #1 / project scope)
- Alogboshie
- Nima
- Akweteman / Akweteyman (naming discrepancy — unresolved; preserve source spellings until authoritative source confirms intended feature/name)
- Alajo

## Boundary evidence status

| Candidate | Boundary source | Source type | Geometry validated | CRS/area/perimeter | Status |
|---|---|---|---|---|---|
| Alogboshie | PENDING. OSM place-node/context exists in Open Cities references (EV-017/EV-020 context) but no defensible polygon boundary extracted/validated in this session. | PENDING | No | PENDING | PENDING |
| Nima | PENDING. Open Cities/HOT context references Nima mapping (EV-017/EV-018/EV-020) but no defensible polygon boundary extracted/validated in this session. | PENDING | No | PENDING | PENDING |
| Akweteman/Akweteyman | PENDING (name resolution required). Open Cities materials reference "Akweteyman" (EV-017/EV-018/EV-020) while project issue text uses "Akweteman"; no OSM geometry comparison completed in this session. | PENDING | No | PENDING | PENDING |
| Alajo (parent) | OSM relation 20423074 (Geofabrik Ghana extract `ghana-261229.osm.pbf`, EV-001/EV-002) | OSM-derived proxy/administrative relation (not official surveyed/electoral boundary) | Yes (valid, 1 polygon, no holes, closed ring) | EPSG:32630 measurement; 108.70078350913083 ha; 5138.522340424784 m | EVIDENCED (proxy) |
| Alajo Central core (team-agreed experimental core) | Clipped nearest-node/Voronoi partition using Alajo Central and Quaye Mensah OSM neighbourhood nodes, clipped to Alajo parent (EV-003/EV-004) | OSM-derived derived geometry | Yes (geometric containment validation passed) | 79.65043081533229 ha; 3944.2329066695415 m | EVIDENCED (derived) |

## Comparable metrics (same-snapshot/same-rules required)

| Metric | Definition / method | Alogboshie | Nima | Akweteman/Akweteyman | Alajo (evidenced) | Notes |
|---|---|---|---|---|---|---|
| Flood relevance / Odaw basin relation | PENDING: define using authoritative hydrology/basin source; HOT/GARID/Open Cities describe Odaw-related flood risk context (EV-017/EV-018/EV-020) but not a comparable boundary-level metric here | PENDING | PENDING | PENDING | PENDING (no hydrology inference from roads) | No flood depth/velocity/susceptibility inferred. |
| Driveable road completeness | OSM driveable-highway screen; same tag filter/snapshot | PENDING | PENDING | PENDING | Screened (EV-005): 172 ways / 22.04 km (parent) | Comparable only if same method reused for all candidates. |
| Largest-component share | largest component edges / total clipped edges | PENDING | PENDING | PENDING | 99.29% parent; 98.34% Alajo Central core (EV-005) | Undirected topological screening only. |
| Components / dead ends | graph components; dead-end count method PENDING | PENDING | PENDING | PENDING | 3 components parent; 4 core (EV-005) | Dead-end metric not computed. |
| Responder access / facilities | mapped facilities + nearest road node distance; independent verification separate | PENDING | PENDING | PENDING | Citadel Hospital inside core (mapped, 26.18 m to graph node); Abelemkpe Fire Station outside parent (EV-006) | OSM tags not operational verification. |
| Size/contiguity | area/perimeter/contiguity from validated polygon | PENDING | PENDING | PENDING | Core contiguous, valid, 79.65 ha (EV-004) | — |
| Context/data completeness | 3D/context requirement meaning PENDING (no source located in repo; EV-025) | PENDING | PENDING | PENDING | PENDING | Must locate project meaning of "3D-context requirement". |

## Akweteman/Akweteyman (unresolved)
- Issue #1 text uses "Akweteman"; Open Cities/HOT sources use "Akweteyman" (EV-017/EV-018/EV-020). Same intended community is plausible but **not confirmed** by geometry comparison in this session. Do not merge names as identical polygons without evidence.

## External source investigation status
- HOT Open Cities Accra project page (EV-017): access attempted 2026-12-30; direct fetch transport failed; search snippet observed. Not used for detailed claims.
- HOT/GARID news page (EV-018): access attempted 2026-12-30; direct fetch transport failed; search snippets observed. Not used for boundary/metric claims.
- Open Cities Africa Final Report (EV-020): opendri URL returned HTTP 526 during attempt (2026-12-30); gfdrr URL identified but not downloaded. Not used as measurement evidence.
- Ghana Urban Roads shapefile (EV-019): metadata page accessed 2026-12-30 (release 2019-04-04, modified 2019-05-10, licence notspecified, author Ghana Urban Roads Department 2010, download link present). Dataset not downloaded/validated for candidate coverage/CRS/licence fitness; not merged with OSM measurements.

## Extraction extent (not selected)
- **Status:** PENDING (EV-013). No 500 m default. Criteria must be pre-registered: road continuity at boundary, connectivity to plausible responder access points, context needed to avoid artificial cut-offs, and defined 3D-context requirement (source not located; EV-025).

## Decision
- **Team decision (recorded):** Alajo Central selected as experimental core; Alajo parent is containment mask; Quaye Mensah is alternative partition within Alajo parent. Team agreement confirmed by project owner (Agyeman Benedict Nana Obeng, 2026-12-30 session record). No written meeting minutes/attendee list/vote record found in repo; documentary record missing.
- **Not reopened:** selection not reopened because technical comparison is incomplete.
- **Technical acceptance (separate):** PENDING. Missing comparable four-area boundary/metric evidence, extraction-extent justification, route-ready directed graph, and independent facility verification. These affect implementation readiness/acceptance, not the recorded team selection.
- **Test-performance use:** none.
