# FloodRoute — Alajo study-area boundary validation supplement

**Status:** Technical geometry and local OSM road/facility screening completed. Alajo Central is recorded as the team-agreed experimental core (Agyeman Benedict Nana Obeng, GitHub `NANAOBENG1234`, Group Leader and Project Owner; team agreement confirmed by project owner (documentary record missing; not lecturer approval; not technical acceptance) dated 2026-12-30; not a team vote, not unanimous team approval, and not lecturer approval). Team sign-off and repository acceptance evidence remain pending. This supplement does not alter the accepted R-01 report or close Issue #1.

## 1. Source and reproducibility record

- Source file: `ghana-261229.osm.pbf` (Geofabrik Ghana OSM extract).
- Snapshot filename date: **2026-12-29**.
- PBF replication timestamp: **2026-12-29T21:22:51Z**.
- Replication sequence: **3742**.
- PBF writer: `osmium/1.16.0`.
- File size: **118,109,771 bytes (112.64 MiB)**.
- SHA-256: `009479a5145628844e5cc7b9149fe4ce15112b0791261bf4b2f261a6e0ec1244`.
- OSM attribution/licence: **© OpenStreetMap contributors; ODbL 1.0** — <https://www.openstreetmap.org/copyright>.
- The entire file was traversed: **2,758 OSMData blocks** were read and decompressed without a truncation/decompression error during the analysis.

Geofabrik states that its public OSM extracts are normally updated daily and that OSM-derived data on its download server is licensed under ODbL 1.0; its guidance says derived databases retain the same licence. OSMF requires attribution and an indication of the ODbL. The boundary geometry is OSM-derived; the project-wide interpretation of share-alike obligations remains pending governance confirmation under Issue #2, so do not publicly redistribute it until that decision is recorded. See [Geofabrik data/licence information](https://www.geofabrik.de/en/data/download.html) and [OSM copyright and licence](https://www.openstreetmap.org/copyright).

## 2. Parent Alajo relation validation

- OSM relation: **20423074**, `name=Alajo`, `boundary=administrative`, `admin_level=9`, `type=boundary`.
- Relation version in this snapshot: **1**; relation timestamp: **2026-04-08T10:57:17Z**.
- Six outer member ways were all present: `1497643164, 1497643159, 1497643158, 1495874161, 947353314, 1497455546`.
- The six ways merge into one closed ring; polygonization produced exactly one polygon.
- Polygon validity: **Valid Geometry**; holes: **0**.
- Area: **1,087,007.84 m² (108.7008 ha)**.
- Perimeter: **5,138.52 m**.
- Measurement CRS: **EPSG:32630 — WGS 84 / UTM zone 30N**.

This is the geometry of the OSM Alajo relation in this snapshot. It is not asserted to be an official surveyed or electoral boundary. The relation is used as the parent containment mask, not as the experimental core.

## 3. Neighbourhood-node containment

The PBF was scanned for `place=neighbourhood` nodes in a bounding box enclosing the Alajo relation. Exactly three such nodes were found in that box:

| OSM node | Name | Result |
|---|---|---|
| `12806209012` | Alajo Central | Strictly inside Alajo; **369.56 m** from parent boundary |
| `12806209013` | Quaye Mensah | Strictly inside Alajo; **122.38 m** from parent boundary |
| `12806209011` | Aryee Diki | Outside Alajo; **285.52 m** from parent boundary |

Thus, within this dated extract and the `place=neighbourhood` tag scope, Alajo Central and Quaye Mensah are the only named neighbourhood nodes strictly inside relation 20423074. This does not prove official electoral-area geometry, nor rule out untagged or differently tagged localities.

## 4. Experimental-core construction

The two in-Alajo neighbourhood nodes are used as the sites for a two-site nearest-node Voronoi partition. The perpendicular bisector is constructed in EPSG:32630 and the two cells are clipped to the validated Alajo parent polygon. No radius circle or hand-drawn polygon is used.

- Site separation: **425.78 m**; bisector is **212.89 m** from each site.
- Alajo Central cell: **796,504.31 m² (79.6504 ha)**; perimeter **3,944.23 m**; **73.27%** of parent.
- Quaye Mensah alternative cell: **290,503.53 m² (29.0504 ha)**; perimeter **2,594.97 m**; **26.73%** of parent.
- Both cells are valid, single-part polygons with no holes; their areas sum to the parent area within numerical precision (**difference 8.38e-09 m²**).
- Alajo Central core is a non-empty proper subset of Alajo; its geometry lies inside the parent polygon (outside-parent difference area **0.00e+00 m²**).

**Selected technical candidate:** Alajo Central Voronoi cell. Quaye Mensah remains the alternative only; it is not selected.

## 5. Road-network screening

A local undirected topological connectivity diagnostic was built from OSM ways using these `highway` classes: `motorway, motorway_link, trunk, trunk_link, primary, primary_link, secondary, secondary_link, tertiary, tertiary_link, unclassified, residential, living_street, service`. Ways tagged `access=no`, `access=private`, `motor_vehicle=no`, or `motorcar=no` were excluded. The network is an unsimplified clipped segment `MultiGraph`; synthetic boundary-intersection nodes were added when clipping ways to a polygon.

| Area | Driveable ways | Clipped edges | Graph nodes | Components | Largest component edge share | Clipped road length |
|---|---:|---:|---:|---:|---:|---:|
| Full Alajo parent | 172 | 850 | 819 | 3 | 99.29% (844/850) | 22.04 km |
| Alajo Central core | 118 | 662 | 644 | 4 | 98.34% (651/662) | 15.58 km |
| Quaye Mensah alternative | 66 | 200 | 199 | 6 | 70.00% (140/200) | 6.46 km |

Full Alajo road-class way counts: residential 90; service 34; trunk 20; tertiary 19; trunk_link 6; unclassified 2; tertiary_link 1. The two small disconnected components in the parent graph are service-road fragments (one 5-node/4-edge component and one 3-node/2-edge component). The Alajo Central cell has three small components in addition to its largest component.

This screening favours the Alajo Central cell over the Quaye Mensah alternative on mapped road coverage and graph connectivity. It is **not** a route-ready directed graph and does not yet apply one-way restrictions, turn restrictions, conditional access, vehicle dimensions, or ground-survey completeness checks. Candidate road ways were selected using nodes in the parent bounding box expanded by 0.001 degrees; unusually long ways crossing the polygon without a vertex in that search box could be missed. Therefore these are local OSM coverage diagnostics, not proof that every real road is mapped.

## 6. Facility/access evidence

- **Citadel Hospital** is mapped as `amenity=hospital` and `healthcare=hospital` at node `8070168590`, inside the Alajo Central core.
- Its nearest node in the screened driveable road graph is node `6061293419`, approximately **26.18 m** away.
- **Abelemkpe Fire Station** is mapped as `amenity=fire_station` at node `5916096098`, approximately **1,186.7 m** from the Alajo parent boundary (outside the parent).

These are OSM mapping records, not an authoritative facility register and not proof that a facility is operational, staffed, or an approved responder base. The core has a mapped hospital; no fire station was found inside the core in this extract.

## 7. Decision rationale and alternatives

1. Alajo is the study-locality direction already recorded in project scope records as the group-leader-reported scope direction. This supplement does not claim lecturer approval or team-wide approval of that selection. The earlier brief-listed areas (Alogboshie, Nima and Akweteman) are not re-ranked here because the current project scope record says they are no longer the undecided selection set. No claim is made that Alajo is objectively superior to those areas on a new comparative study.
2. Within Alajo, the dated extract verifies exactly two `place=neighbourhood` nodes inside the parent relation. The team-agreed experimental core is Alajo Central (team agreement confirmed by project owner Agyeman Benedict Nana Obeng, 2026-12-30 session record; documentary record missing; not lecturer approval; not technical acceptance); Quaye Mensah is the alternative.
3. The Alajo Central cell is valid, contiguous and a proper subset. Its mapped road graph has a 98.34% largest-component edge share, versus 70.00% for the Quaye Mensah alternative. The Alajo Central cell also contains the OSM-tagged Citadel Hospital; the alternative cell does not contain that hospital.
4. The selection uses geography, OSM road coverage/connectivity and mapped facility context only. **No test-set performance or algorithm results were used to choose or tune the boundary.** The recorded owner approval is an team agreement confirmed by project owner (documentary record missing; not lecturer approval; not technical acceptance) (2026-12-30), not team or lecturer approval.

The technical evidence supports retaining Alajo Central as the selected candidate core. It does not establish a team vote or sign-off. Record the team decision explicitly before closing Issue #1.

## 8. Outstanding items — not silently resolved

- **Team sign-off:** not evidenced in the current Issue #1 thread (the issue was open with no comments when checked). Do not claim team consensus without a recorded decision.
- **Extraction boundary/buffer:** not selected. It must be derived separately from pre-registered road-continuity, responder-access and 3D-context criteria; no default 500 m buffer is used.
- **Hazard area:** separate synthetic layer; not defined by this boundary.
- **Road graph:** this is a connectivity screening only. A route-ready directed graph still needs one-way/access/turn restriction handling and a reproducible loader.
- **Facility inventory:** OSM is incomplete and not authoritative; verify any facilities before modelling them as operational resources. Synthetic unit locations remain a separate design decision.
- **Derived-data licence interpretation:** source data is ODbL 1.0. The project owner (Agyeman Benedict Nana Obeng, individual decision, 2026-12-30) approved applying ODbL 1.0 to the three specified OSM-derived database artifacts (boundaries, manifest, road-network summary) with attribution/provenance retained. This is a project-owner decision, not legal advice, and not team/lecturer approval. Issue #2 remains open for unrelated governance items.
- **Flood/hydrology/terrain:** no hydrological data, elevation raster, flood depth, flow velocity or flood susceptibility model was acquired or inferred here.
- **Repository acceptance:** GeoJSON and this note are generated locally only. No repository file, issue, branch, commit, or pull request was changed. Issue #1 remains open until team sign-off and repository acceptance criteria are met.

## 9. Files in this package

- `alajo_study_area_boundaries.geojson` — parent Alajo mask, Alajo Central core and Quaye Mensah alternative cell.
- `alajo_osm_source_and_validation_manifest.json` — source hash, PBF metadata, relation metadata, geometry metrics, road diagnostics and facility evidence.

**Attribution:** © OpenStreetMap contributors. Data available under ODbL 1.0: <https://www.openstreetmap.org/copyright>.
