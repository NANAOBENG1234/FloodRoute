# Graph Readiness Assessment (Route-ready gate)

**Date:** 2026-12-30 | **Evidence:** EV-005, EV-011, code inspection

## Current state
- Existing Alajo artifact is an **undirected topological connectivity screening** (MultiGraph, clipped segments) — NOT route-ready (EV-005).
- Prototype loader (`src/floodroute/graph/loader.py`) validates local prepared JSON graph (`EPSG:4326`, finite coords, positive length/travel time, duplicate IDs, node refs, segment IDs, optional disconnected-component pruning). It does not extract OSM tags or build graphs from OSM.

## Readiness matrix

| Check | Status | Evidence / note |
|---|---|---|
| Directed edge model | PARTIAL | `model.py` has directed `Edge(u,v,segment_id)`; loader accepts directed edges. |
| One-way directionality | FAIL / NOT IMPLEMENTED | No OSM oneway parsing/import pipeline; prepared graph must encode directionality explicitly. |
| Access restrictions (`access`, `motor_vehicle`, `motorcar`) | PARTIAL (screening only) | Screening excluded some access tags (EV-005) but not route-ready/conditional/vehicle-class-complete. |
| Turn restrictions | FAIL / NOT TESTED | No representation or import. |
| Conditional restrictions | FAIL / NOT TESTED | No representation. |
| Duplicate/intersecting geometries | PARTIAL | Loader rejects duplicate edge IDs/pairs; geometry intersection not audited. |
| Endpoint snapping/topology | PARTIAL | Loader requires node refs; no OSM-node snapping QA report. |
| Disconnected components | PARTIAL | Loader can prune to largest weak component; reports counts. Real Alajo graph impact PENDING. |
| Edge weights/units | PARTIAL | `length_m` + `travel_time_s` required; haversine/CRS assumptions documented in code but not validated against OSM route-ready extract. |
| Missing/invalid attributes | PASS (for loader validation scope) | Loader rejects invalid/missing required fields. |
| Reproducible graph serialization/loading | PARTIAL | JSON load/dump path exists for prepared graph; no OSM->graph reproducible extraction script committed for Alajo. |

## Required for route-ready claim
1. Reproducible OSM extract->directed graph script with source hash/date.
2. One-way handling from OSM tags.
3. Turn restriction handling (or explicit unsupported-policy with tests).
4. Access/conditional restriction policy.
5. CRS/length computation validation (projected metres).
6. Disconnected component report and policy.
7. Golden tests on hand-built fixtures and real-extract sample.
8. Serialized graph artifact with checksum.

**Gate result:** NOT ROUTE-READY. Safe to continue: prototype algorithm work on synthetic fixtures. Unsafe to claim real-Accra route readiness.
