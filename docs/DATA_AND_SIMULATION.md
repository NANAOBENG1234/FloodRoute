# Data and Simulation — FloodRoute

**Status:** Working evidence record (Milestone 2 / research branch). This document records verified OSM-derived study-area evidence and recorded project-owner decisions. It is not a claim of final study-area acceptance, route-ready graph completion, hydrological validation, or operational facility verification.

## 1. Scope and evidence boundary

- **Project scope:** FloodRoute is an offline, simulated, human-in-the-loop routing/replanning decision-support prototype for flood-disrupted road conditions in Accra (DCIT 313). No real-time dispatch, live sensor ingestion, field deployment, or human-subject data collection is claimed.
- **What this document records:** OSM-derived Alajo boundary/core validation evidence, a recorded project-owner study-area decision, OSM provenance/licensing metadata, and outstanding limitations.
- **What this document does not claim:** official electoral/administrative boundary authority, operational facility status, route-ready directed graph readiness, flood depths/velocities/susceptibility measurements, or team/lecturer approval.

## 2. Study-area evidence (OSM-derived)

### 2.1 Parent study-area boundary (verified OSM evidence)

- **OSM relation:** `20423074` (`name=Alajo`, `boundary=administrative`, `admin_level=9`, `type=boundary`, version 1, timestamp `2026-04-08T10:57:17Z` in source snapshot).
- **Geometry validation:** 6 outer member ways present (`1497643164, 1497643159, 1497643158, 1495874161, 947353314, 1497455546`), merged outer ring closed, one polygon, validity `Valid Geometry`, holes `0`.
- **Metrics (EPSG:32630, WGS 84 / UTM zone 30N):** area `1,087,007.84 m²` (`108.70078350913083 ha`), perimeter `5,138.52 m`.
- **Interpretation limit:** this is the OSM relation geometry in the cited snapshot; not asserted as an official surveyed/electoral boundary. Used as parent containment mask/context.

### 2.2 Neighbourhood-node containment (verified OSM evidence)

`place=neighbourhood` nodes found in parent bbox scan (same snapshot):

| OSM node | Name | Inside Alajo parent | Evidence |
|---|---|---:|---|
| `12806209012` | Alajo Central | Yes | strictly inside parent; 369.56 m from parent boundary; inside selected core |
| `12806209013` | Quaye Mensah | Yes | strictly inside parent; 122.38 m from parent boundary; outside selected core |
| `12806209011` | Aryee Diki | No | outside parent; 285.52 m from parent boundary |

Limitation: confirms tagged neighbourhood nodes in this extract/scope only; does not prove official electoral-area geometry or rule out untagged/differently tagged localities.

### 2.3 Alajo Central experimental core (team-agreed selection + OSM-derived geometry)

**Team decision (recorded):** The team agreed on Alajo Central as the experimental core study area. Recorded as team agreement confirmed by project owner Agyeman Benedict Nana Obeng (GitHub: `NANAOBENG1234`, Group Leader/Project Owner), 2026-12-30 session record. **No written meeting minutes/attendee list/vote record found in repository; documentary record missing (PENDING).** Not lecturer approval. No test-set performance used to choose/tune boundary.
**Construction/validation:** clipped nearest-node/Voronoi partition using Alajo Central and Quaye Mensah OSM neighbourhood nodes, clipped to Alajo parent boundary. Geometric containment validation passed (inside parent, contiguous, valid, no holes, proper subset; EV-002/EV-004). Full Alajo parent polygon is containment mask, not experimental core. Quaye Mensah remains alternative partition within Alajo parent (not selected).
**Technical acceptance caveat:** team agreement on selection does not by itself establish route-readiness, extraction-extent justification, or complete four-candidate comparison.

- **Recorded project-owner decision (individual):** Agyeman Benedict Nana Obeng (GitHub `NANAOBENG1234`, Group Leader and Project Owner) selected **Alajo Central** as the FloodRoute experimental core on **2026-12-30**. This is an individual project-owner decision, **not** a team vote, **not** unanimous team approval, and **not** lecturer approval.
- **Construction (verified method):** two-site nearest-node Voronoi partition using Alajo Central node `12806209012` and Quaye Mensah node `12806209013`, perpendicular bisector constructed in EPSG:32630, cells clipped to the validated Alajo parent polygon. No radius circle or hand-drawn polygon. No test-set performance or algorithm results used to choose/tune the boundary.
- **Alajo Central core metrics:** `796,504.31 m²` (`79.65043081533229 ha`), perimeter `3,944.23 m`, `73.2749%` of parent, valid single-part polygon, no holes, proper subset of parent, outside-parent area `0.0 m²`.
- **Quaye Mensah alternative cell (not selected):** `290,503.53 m²` (`29.050352693799365 ha`), perimeter `2,594.97 m`, `26.7251%` of parent, valid single-part polygon.
- **Partition check:** site separation `425.78 m`; bisector `212.89 m` from each site; cell-area sum minus parent `8.38e-09 m²` (numerical precision).

### 2.4 Road-network screening (verified OSM-derived diagnostic; not route-ready)

Screening method: undirected topological connectivity diagnostic from OSM driveable-highway ways (`motorway/motorway_link/trunk/trunk_link/primary/primary_link/secondary/secondary_link/tertiary/tertiary_link/unclassified/residential/living_street/service`), excluding `access=no/private`, `motor_vehicle=no`, `motorcar=no`. Unsimplified clipped segment MultiGraph with virtual boundary nodes at clip intersections. Candidate ways selected by nodes in parent bbox expanded by 0.001 degrees; all referenced nodes resolved from same PBF. **Not route-ready:** one-way, turn restrictions, conditional access, vehicle dimensions, and ground-survey completeness not applied.

| Area | Driveable ways | Clipped edges | Graph nodes | Components | Largest component edge share | Clipped road length |
|---|---:|---:|---:|---:|---:|---:|
| Full Alajo parent | 172 | 850 | 819 | 3 | 99.29% (844/850) | 22.04 km |
| Alajo Central core | 118 | 662 | 644 | 4 | 98.34% (651/662) | 15.58 km |
| Quaye Mensah alternative | 66 | 200 | 199 | 6 | 70.00% (140/200) | 6.46 km |

Parent road-class way counts: residential 90; service 34; trunk 20; tertiary 19; trunk_link 6; unclassified 2; tertiary_link 1. Small disconnected parent components are service-road fragments (`1224661202`, `1301409515`).

### 2.5 Facility mapping evidence (OSM tags only; not operational verification)

- **Citadel Hospital** (`amenity=hospital`, `healthcare=hospital`, OSM node `8070168590`, lat/lon `5.5964844,-0.2168298`) is inside the Alajo Central core; nearest screened driveable graph node `6061293419`, ~`26.18 m` away.
- **Abelemkpe Fire Station** (`amenity=fire_station`, OSM node `5916096098`) is outside the Alajo parent boundary (~`1186.7 m` from parent boundary).
- **Limitation:** OSM tags are mapping evidence only, not confirmation of current operation, staffing, or authorised responder base. No independent facility verification completed.

## 3. OSM source provenance and licensing

- **Source file:** `ghana-261229.osm.pbf` (Geofabrik Ghana OpenStreetMap extract).
- **File size:** 118,109,771 bytes (112.64 MiB).
- **SHA-256:** `009479a5145628844e5cc7b9149fe4ce15112b0791261bf4b2f261a6e0ec1244`.
- **Snapshot/provenance:** snapshot date `2026-12-29`; PBF replication timestamp `2026-12-29T21:22:51Z` UTC; replication sequence `3742`; replication base URL `https://download.geofabrik.de/africa/ghana/updates`; writing program `osmium/1.16.0`.
- **Attribution:** © OpenStreetMap contributors.
- **Source licence:** Open Database License 1.0 (ODbL 1.0), https://www.openstreetmap.org/copyright.
- **Recorded project-owner ODbL decision (2026-12-30, individual decision):** Agyeman Benedict Nana Obeng approved applying ODbL 1.0 to the three specified OSM-derived database artifacts: `data/study_area/alajo_study_area_boundaries.geojson`, `data/study_area/alajo_osm_source_and_validation_manifest.json`, `data/study_area/alajo_road_network_summary.json`. Attribution/provenance retained. This is a project-owner decision, not legal advice, and not team/lecturer approval. No blanket ODbL claim is made for unrelated project documentation or source code. Issue #2 remains open for unrelated governance items.

## 4. Evidence artifacts

- `data/study_area/alajo_study_area_boundaries.geojson` — OSM-derived parent boundary, Alajo Central core, Quaye Mensah alternative (GeoJSON).
- `data/study_area/alajo_study_area_validation_note.md` — validation note, methodology, limitations, and decision record.
- `data/study_area/alajo_osm_source_and_validation_manifest.json` — source/provenance, geometry metrics, road diagnostics, facility evidence, recorded owner/licensing decision.
- `data/study_area/alajo_road_network_summary.json` — road-network screening summary (OSM-derived).

## 5. Outstanding limitations / unresolved criteria (Issue #1 remains open)

- Fresh comparative evaluation of Alajo against Alogboshie, Nima and Akweteman is still outstanding.
- No justified extraction boundary/buffer has been selected (no 500 m default invented).
- No route-ready directed road graph is committed (one-way, turn restrictions, conditional access not fully modelled).
- No independent facility verification (operational/staffed/authorised responder status not confirmed).
- Team sign-off is not recorded; repository acceptance/Issue #1 acceptance criteria remain incomplete.
- No hazard area, flood depth/velocity/susceptibility model, DEM, or hydrological measurement is included.
- No raw OSM PBF is committed to the repository.

## 6. References (source/provenance)

- Geofabrik Ghana extract directory: https://download.geofabrik.de/africa/ghana/
- OpenStreetMap copyright/licence: https://www.openstreetmap.org/copyright
- OSM relation 20423074 (Alajo): https://www.openstreetmap.org/relation/20423074 (reference; verification based on cited local PBF snapshot)
