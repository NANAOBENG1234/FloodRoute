# Four-Candidate Study-Area Comparison (Issue #1)

**Status:** PARTIAL / PENDING. No fabricated boundaries, metrics, or decisions. No test-set performance used.

## Candidates (from Issue #1 / project scope)
- Alogboshie
- Nima
- Akweteman / Akweteyman (naming discrepancy — unresolved; preserve source spellings until authoritative source confirms intended feature/name)
- Alajo

## Boundary evidence status

| Candidate | Boundary source | Source type | Geometry validated | CRS/area/perimeter | Status |
|---|---|---|---|---|---|
| Alogboshie | PENDING (authoritative/project-origin source not located in repo) | PENDING | No | PENDING | PENDING |
| Nima | PENDING | PENDING | No | PENDING | PENDING |
| Akweteman/Akweteyman | PENDING (name resolution required) | PENDING | No | PENDING | PENDING |
| Alajo (parent) | OSM relation 20423074 (Geofabrik Ghana extract `ghana-261229.osm.pbf`, EV-001/EV-002) | OSM-derived proxy/administrative relation (not official surveyed/electoral boundary) | Yes (valid, 1 polygon, no holes, closed ring) | EPSG:32630 measurement; 108.70078350913083 ha; 5138.522340424784 m | EVIDENCED (proxy) |
| Alajo Central core (selected by owner, not team) | Voronoi partition clipped to Alajo parent (EV-004) | OSM-derived derived geometry | Yes | 79.65043081533229 ha; 3944.2329066695415 m | EVIDENCED (derived) |

## Comparable metrics (same-snapshot/same-rules required)

| Metric | Definition / method | Alogboshie | Nima | Akweteman/Akweteyman | Alajo (evidenced) | Notes |
|---|---|---|---|---|---|---|
| Flood relevance / Odaw basin relation | PENDING: define using authoritative hydrology/basin source | PENDING | PENDING | PENDING | PENDING (no hydrology inference from roads) | No flood depth/velocity/susceptibility inferred. |
| Driveable road completeness | OSM driveable-highway screen; same tag filter/snapshot | PENDING | PENDING | PENDING | Screened (EV-005): 172 ways / 22.04 km (parent) | Comparable only if same method reused. |
| Largest-component share | largest component edges / total clipped edges | PENDING | PENDING | PENDING | 99.29% parent; 98.34% Alajo Central core (EV-005) | Undirected topological screening only. |
| Components / dead ends | graph components; dead-end count method PENDING | PENDING | PENDING | PENDING | 3 components parent; 4 core (EV-005) | Dead-end metric not computed. |
| Responder access / facilities | mapped facilities + nearest road node distance; independent verification separate | PENDING | PENDING | PENDING | Citadel Hospital inside core (mapped, 26.18 m to graph node); Abelemkpe Fire Station outside parent (EV-006) | OSM tags not operational verification. |
| Size/contiguity | area/perimeter/contiguity from validated polygon | PENDING | PENDING | PENDING | Core contiguous, valid, 79.65 ha (EV-004) | — |
| Context/data completeness | 3D/context requirement meaning PENDING | PENDING | PENDING | PENDING | PENDING | Must locate project meaning of "3D-context requirement". |

## Extraction extent (not selected)
- **Status:** PENDING (EV-013). No 500 m default. Criteria must be pre-registered: road continuity at boundary, connectivity to plausible responder access points, context needed to avoid artificial cut-offs, and defined 3D-context requirement.

## Decision
- **Technical recommendation:** Alajo Central remains the strongest evidenced candidate in available local artifacts (EV-002..EV-006), but the four-candidate comparison is incomplete.
- **Team decision:** PENDING (GOV-008). Owner decision is not team approval.
- **Test-performance use:** none.
