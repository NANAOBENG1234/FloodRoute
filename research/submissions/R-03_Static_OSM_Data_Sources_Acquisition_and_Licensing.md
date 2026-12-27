# R-03 — Research Static OpenStreetMap Data Sources, Acquisition and Licensing for FloodRoute

**Project:** FloodRoute — DCIT 313, University of Ghana  
**Related issue:** [#29 — R-03 Research Assignment](https://github.com/NANAOBENG1234/FloodRoute/issues/29)  
**Research status:** Finalised research package for group-leader review (27 December 2026)  
**Research date:** 25–27 December 2026  
**Scope:** Research and recommendations only. No OSM extract, elevation raster, hydrological dataset or other geographic data has been downloaded or acquired under this task; no graph loader, 3D environment, routing or dispatch component has been implemented.

> **Consistency note (2026-12-26, reconciled):** This R-03 draft was prepared against the currently documented FloodRoute specification (static local OSM road graph for a small Accra study area). The group leader confirmed on **26 December 2026** that the lecturer approved the FloodRoute scope direction: modeled 3D Alajo environment; Phase 1 simulated emergency dispatch/unit-resource selection/route planning and replanning; Phase 2 simulated evacuation guidance toward safer destinations; developer-operated simulated scenarios; no real public participants. This is recorded as scope-direction evidence only (no lecturer name/written approval/ethics approval/technical-detail approval claimed). The approved direction requires reconciliation with the original static-graph framing. R-03 does not resolve that conflict; boundary/source/OSM-role decisions remain pending group review and explicit approval.

---

## 1. Executive Summary

This research investigates how FloodRoute should obtain and process a reproducible, static OpenStreetMap extract for the lecturer-approved Alajo study-area direction. The exact core study polygon and buffered extraction polygon remain pending R-01 review and group approval.

Three practical approaches were considered:

1. Geofabrik's Ghana regional extract.
2. BBBike's custom-area extract service.
3. A locally prepared extract from the complete OpenStreetMap planet dataset.

The recommended approach is to use **Geofabrik's Ghana `.osm.pbf` extract as the primary source**, preserve an immutable dated snapshot, then create a smaller study-area extract locally using Osmium and the group-approved boundary polygon. Do not treat `ghana-latest.osm.pbf` as an immutable version: the provider updates it, while the dated directory entries provide a retrievable snapshot identifier. Geofabrik's current page provides a mutable `ghana-latest.osm.pbf` plus dated snapshots in its directory index; on the 27 December 2026 review, the index exposed a dated `ghana-261226.osm.pbf` snapshot. This is evidence of snapshot availability, not a claim that this exact file should be acquired later. Record the exact URL and OSM data timestamp at actual acquisition [13].

This approach provides a good balance of source credibility, manageable acquisition size, file-format suitability, reproducibility and compatibility with the existing Python environment.

The recommended processing chain is:

**Geofabrik Ghana PBF → local polygon extraction → local OSMnx graph construction → graph validation → cached local graph.**

The project already uses OSMnx and NetworkX. OSMnx 2.2.0 exposes `osmnx.graph.graph_from_pbf()` as a public API for local PBF loading and requires Python 3.12 or later. The repository's lockfile resolves OSMnx 2.2.0 for Python 3.12+ and 2.1.2 below Python 3.12; therefore the documented Python 3.13 environment supports the proposed path, but the current `requires-python = ">=3.11"` declaration still permits Python 3.11, where this public PBF API is not available. Issue #4 must either constrain the supported runtime to Python 3.12+ or provide and test a deliberate compatible conversion/loader fallback. Do not rely on OSMnx's internal `_graph_from_pbf` function [15][16].

The lecturer-approved study-area direction is Alajo, but the exact Alajo project polygon, core experimental boundary and extraction buffer remain unapproved under R-01/#27. The repository's earlier four-area candidate list is superseded as a study-area direction, not as a boundary definition. No final extraction geometry or acquisition is authorised by this report.

**Recommended decision:** adopt Geofabrik Ghana PBF as the preferred source, Osmium for local boundary extraction, PBF as the retained raw format, and OSMnx for local graph construction, subject to approval of the R-01 boundary and the acquisition procedure. This remains a **researcher recommendation**, not a group-approved acquisition decision.

### Extended 27 December 2026 research scope

Following additional group-leader confirmations on 27 December 2026, this report now integrates the geographic, terrain, hazard, workflow, multi-agency resource, storage and runtime dimensions of the modelled 3D Alajo environment. These additions are in [§12](#12-extended-geographic-hazard-workflow-resource-storage-and-runtime-analysis-27-december-2026) and include three editable design-concept SVG diagrams in `research/figures/`:

- [Geographic data and offline pipeline](../figures/R03_geographic_data_and_offline_pipeline.svg)
- [FloodRoute three-workflow wireframe](../figures/FloodRoute_three_workflow_wireframe.svg)
- [Hybrid data storage architecture](../figures/R03_hybrid_data_storage_architecture.svg)

Every claim in this report is labelled using the evidence legend in [§12.1](#121-evidence-status-legend-and-group-leader-confirmed-decisions): **verified fact** (checked against an official/reachable primary source), **researcher recommendation**, **group-leader-confirmed decision** (reported by the group leader, with no invented lecturer or technical approval), **unverified assumption**, or **unresolved question**. The DCIT313 Semester Project Handbook (2026/2027) could not be accessed locally in this environment; no handbook page, clause or quotation is asserted from it ([§12.9](#129-handbook-accessibility-and-evidence-limits)).

## 2. Candidate Data Sources

### 2.1 Geofabrik

Geofabrik provides regional OpenStreetMap extracts, including a Ghana extract in `.osm.pbf` format.

Its documentation describes regular updates and provides access to regional data files. It also provides older timestamped extracts through its directory structure.

An important privacy characteristic is that its public extracts omit OSM contributor usernames, user IDs and changeset IDs. This makes the public extract more appropriate than its internal metadata-containing alternative for FloodRoute's data-minimisation requirements.

Source: https://download.geofabrik.de/africa/ghana/

### 2.2 BBBike Extract Service

BBBike provides custom geographical extracts from OpenStreetMap.

Users can define an area, choose an output format and request a prepared extract. Supported formats include PBF, OSM XML, GeoPackage, GeoJSON, Shapefile and other formats.

Its documentation states that OSM data is updated daily and that custom extraction normally takes a few minutes.

This is attractive when a project needs a small, predefined geographical extract without first obtaining an entire country dataset. The service supports PBF and several GIS/analysis formats; its instructions require an area definition, format, extract name and email address, and state that OSM data is updated daily [14].

However, the team would need to preserve the exact extract file, exact polygon/area definition, source information, date and checksum. The service's custom extraction process does not, by itself, guarantee that another researcher can reproduce an identical extract at a later date. The required email address is also an avoidable personal-data disclosure compared with downloading a public country snapshot and processing it locally.

Source: https://extract.bbbike.org/

### 2.3 OpenStreetMap Planet Dataset

The OpenStreetMap planet dataset contains global OSM data and is available in PBF format.

It offers broad coverage and the ability to prepare local extracts independently.

However, the complete global dataset is unnecessarily large for a small Accra study area. It introduces additional storage, processing and acquisition demands without a clear benefit for FloodRoute.

It is therefore not recommended as the primary source.

Source: https://planet.openstreetmap.org/

## 3. Source Comparison

| Criterion | Geofabrik Ghana | BBBike custom extract | Planet dataset |
|---|---|---|---|
| Ghana coverage | Yes | Yes | Yes |
| Small-area extraction | Local processing required | Custom extraction provided | Local processing required |
| PBF support | Yes | Yes | Yes |
| Source/update information | Regional page reports source data timestamp and directory provides dated snapshots | Daily updates stated; exact snapshot must be preserved | Global dataset versions |
| Reproducibility | Good with archived source and local procedure | Depends on preserving exact extract and metadata | Good with archived source and local procedure |
| Processing requirements | Moderate | Low initial processing | High |
| Suitability for FloodRoute | High | High as an alternative | Low for this project |

### Comparative assessment

**Geofabrik is preferred** because it provides a country-level source that can be retained and processed consistently. The team controls the boundary extraction rather than relying on a provider's custom-area processing interface. Its public Ghana page exposes the source data timestamp, file modification time and file size, while its directory index exposes dated PBF snapshots and MD5 sidecar files [13]. The public extracts omit contributor usernames, user IDs and changeset IDs; do not use Geofabrik's internal metadata-containing extracts for this project [13][17].

**BBBike is a credible fallback** where obtaining a smaller extract is operationally easier. It is also useful for independent cross-checking of geographical coverage, provided that the two extracts are not assumed to represent identical snapshots.

**Planet is not justified** for this project's small geographical scope.

The comparison does not establish that any provider's extract contains complete or accurate roads in Alajo or another candidate neighbourhood. That must be tested against the actual file after the boundary is approved.

## 4. Recommended Source

The recommended primary source is:

**Geofabrik — Ghana OpenStreetMap `.osm.pbf` extract**

Official source:

https://download.geofabrik.de/africa/ghana/

Reasons:

1. It provides Ghana-wide coverage, including the Accra study-area candidates.
2. PBF is a compact format suitable for retaining a raw OSM source file.
3. Geofabrik provides update information and older timestamped extracts.
4. The public extract excludes contributor usernames, user IDs and changeset IDs.
5. The file can be processed locally using Osmium and OSMnx.
6. A single country-level source allows the team to apply its own approved boundary and buffer.
7. The original source can be retained separately from the study-area extract and derived graph.

This is a source recommendation, not an approval to download the data immediately.

## 5. Recommended File Format and Python Compatibility

### 5.1 Recommended format: `.osm.pbf`

The recommended raw and geographically clipped source format is OpenStreetMap Protocolbuffer Binary Format (`.osm.pbf`).

PBF is designed as a compact alternative to OSM XML and is widely supported by OpenStreetMap processing tools.

Advantages include:

- Smaller files than equivalent uncompressed OSM XML.
- Efficient reading and writing.
- Support from Osmium.
- Local graph construction using compatible OSMnx versions.
- Preservation of OSM nodes, ways and tags needed for road-network construction.

Reference: https://wiki.openstreetmap.org/wiki/PBF_Format

### 5.2 Compatibility with the existing FloodRoute environment

The repository's `pyproject.toml` currently specifies:

- Python 3.11 or later.
- NetworkX 3.4 or later.
- OSMnx 2.0 or later.

The current `uv.lock` resolves:

| Python environment | Locked OSMnx version | Local PBF public API |
|---|---|---|
| Python below 3.12 | 2.1.2 | Not available in the documented public API |
| Python 3.12 and later | 2.2.0 | `osmnx.graph.graph_from_pbf()` |

The OSMnx 2.2.0 user reference documents `graph_from_pbf()` in the public API. The OSMnx 2.2.0 release requires Python 3.12 or later and dropped Python 3.11 support [15][16].

The project architecture identifies Python 3.13 as its local development environment. This makes the current locked OSMnx 2.2.0 version suitable for the proposed PBF workflow.

References:
- https://osmnx.readthedocs.io/en/stable/user-reference.html
- https://osmnx.readthedocs.io/en/stable/internals-reference.html

**Compatibility decision required before implementation:** The project's actual Python 3.13 environment is compatible with OSMnx 2.2.0. However, `pyproject.toml` currently advertises Python 3.11+, and the lockfile resolves OSMnx 2.1.2 on Python 3.11. Issue #4 should either (a) update the supported project runtime to Python 3.12+ and regenerate/validate the lockfile, or (b) preserve Python 3.11 support with a separately tested local conversion/loader path. Do not call the private `osmnx._osm_pbf._graph_from_pbf` internal function as an application API [15][16].

### 5.3 Recommended graph workflow

The proposed local workflow is:

1. Obtain the approved static PBF extract.
2. Apply the approved study-area polygon and buffer using Osmium.
3. Load the resulting PBF using OSMnx's local PBF reader.
4. Construct the directed road graph.
5. Preserve relevant road attributes.
6. Project the graph into an appropriate metric coordinate reference system.
7. Validate connectivity and road attributes.
8. Save a versioned local graph for subsequent experiments.

The exact network filter must be reviewed before implementation. In particular, the team should compare the treatment of ordinary driveable roads and relevant service roads. It should not blindly discard roads simply because they have a less common classification.

The existing `pyproject.toml` does not currently require an additional PBF parsing library for the documented Python 3.13 workflow.


## 5A. OSM Role Options Under the Confirmed Scope Direction (requires technical review)

The lecturer-approved scope direction (reported by group leader, 26 Dec 2026) makes OSM's role a technical decision, not an assumption. Possible roles:

1. **Geographical reference for the 3D model** — OSM features are used as reference for locating roads, junctions, landmarks, and drainage context when building/modeling the 3D environment. OSM-derived geometry may inform but not necessarily become the runtime routing dataset.
2. **Source of road-network geometry** — OSM ways/nodes are extracted/processed into road geometries used by the model or simulation layers (possibly transformed/simplified).
3. **Routing graph substrate** — OSM-derived road network is converted into the traversable graph used by dispatch/evacuation routing algorithms (the original FloodRoute design).
4. **Some combination of the above** — e.g., OSM used both as 3D reference and as routing substrate, if technically justified and provenance/licensing are handled for each derived artifact.

**Different data-processing and licensing implications (must be assessed before implementation):**
- **Reference-only use in visuals/model:** still requires OSM attribution where OSM data/information is used; provenance must record what was referenced/copied/transformed. If substantial OSM-derived geometry is embedded in distributed assets, produced-work/derived-database considerations may arise.
- **Derived road geometry/database/graph:** filtering, clipping, transforming, or building a graph/database from OSM is likely to create a Derived Database under ODbL; distribution triggers attribution, share-alike/offer-of-source obligations as applicable. Keep raw extracts, clipped extracts, graphs, and 3D-derived artifacts separately documented.
- **Produced works (maps/renders/screenshots):** require visible attribution; underlying database obligations remain.
- **Original synthetic scenario data (incidents, units, flood states) and original 3D assets** are not OSM data, but they must be kept separate and must not be used to obscure OSM-derived components.

**Decision pending:** The team must select and document the actual OSM role(s) before Issue #3 acquisition and before any 3D/model pipeline is treated as approved. This R-03 recommendation (Geofabrik PBF + Osmium + local OSMnx graph) remains valid for the routing-graph-substrate case and as a source/provenance workflow for OSM-derived geometry, but it is **not** an approved acquisition decision.

### 5A.1 Group-leader confirmation on 27 December 2026 (recorded, not technically approved)

The group leader confirmed on **27 December 2026** that OSM has **three combined roles** in the modelled environment:

1. **Geographical reference for the modelled 3D Alajo environment** (location context for roads, junctions, landmarks and drainage features);
2. **Source of real road geometry** (road centreline/geometry for the 3D model and simulation layers);
3. **Routing-graph substrate** (traversable graph for dispatch and evacuation routing).

The group leader also confirmed that the intended map-based 3D representation includes **roads, junctions, selected buildings, landmarks, terrain/elevation, rivers, drains, waterways, incident/hazard areas, emergency facilities and safe destinations**, and that the study locality is **Alajo, Accra** with a **smaller selected experimental area nested inside a core simulation boundary and a larger extraction boundary/buffer**. The exact polygon, OSM relation ID, core extent, buffer distance and 3D asset/geometry pipeline remain **unapproved**. These are group-leader-confirmed direction statements, not verified OSM completeness, not lecturer technical approval, and not permission to acquire data. See [§12.1](#121-evidence-status-legend-and-group-leader-confirmed-decisions) and [§12.2](#122-geographic-layer-source-matrix).

## 6. Recommended Acquisition Procedure

This procedure separates one-time data acquisition from offline project operation.

### Stage A — Before acquisition

1. Obtain the reviewed and approved R-01 study-area boundary.
2. Confirm whether the boundary requires a surrounding buffer.
3. Save the approved boundary as a versioned GeoJSON polygon.
4. Record its coordinate reference system and boundary version.
5. Confirm the acquisition procedure with the authorised project decision-maker.

### Stage B — One-time acquisition

1. Open the official Geofabrik Ghana page and its raw directory index.
2. Select a dated Ghana `.osm.pbf` snapshot where available; avoid relying only on the mutable `ghana-latest.osm.pbf` alias.
3. Record the exact dated filename, full source URL, provider-stated OSM data timestamp, file modification time, file size and acquisition timestamp (UTC).
4. Download and preserve the source file unchanged; retain the provider checksum sidecar if supplied.
5. Independently calculate and record SHA-256 for the downloaded file; a provider MD5 sidecar is an additional transfer check, not a replacement for the project's SHA-256 provenance record.
6. Record the tool/version and exact command used. Do not download or acquire under R-03; this procedure is for the separately approved Issue #3.

### Stage C — Local extraction

Use Osmium to extract the approved buffered polygon from the Ghana PBF file. The polygon must be a valid, versioned GeoJSON in WGS84 longitude/latitude coordinate order, with a closed ring and a recorded file hash. Use the `complete_ways` strategy explicitly so that ways selected by the polygon retain their referenced nodes. Osmium does not clip OSM objects and may include nodes outside the polygon; this is expected and must be distinguished from the core experimental boundary [8].

Example command structure:

```bash
osmium extract \
  --polygon approved_boundary_buffer.geojson \
  --strategy=complete_ways \
  ghana-YYYYMMDD.osm.pbf \
  --output floodroute_study_area.osm.pbf
```

Osmium documentation:

https://docs.osmcode.org/osmium/latest/osmium-extract.html

### Stage D — Local graph construction

Use the locally stored PBF file with the OSMnx 2.2.0 public API. This is a local-file reader; it does not download data.

```python
import osmnx as ox

G = ox.graph.graph_from_pbf(
    "floodroute_study_area.osm.pbf",
    network_type="drive",
    simplify=False,
    retain_all=True,
)
```

The `drive` preset applies OSMnx's documented access filtering. The team must review whether `drive_service` or a custom, explicitly documented filter is needed for simulated emergency access. The PBF reader notes that it uses its own preset access filtering and does not evaluate customised Overpass QL access rules. Preserve all components during initial quality assessment (`retain_all=True`); do not silently keep only the largest component [15].

The team should inspect the network filter, retain disconnected components during initial quality assessment and avoid silently removing smaller components before their relevance is understood.

### Stage E — Offline operation

Once the graph has been constructed and validated:

- Store the resulting graph locally.
- Record its source PBF checksum and processing configuration.
- Use the local graph during experiments.
- Do not download updated OSM data during runtime.
- Do not use OSMnx online download helpers.
- Do not call Overpass, geocoding or external routing APIs.

The running prototype must remain independent of internet connectivity.

## 7. Boundary and Buffer Requirements

The final extraction polygon must come from the reviewed and approved R-01 study-area decision. As of this research update, Issue #27 remains open and the R-01 report explicitly says that no final boundary polygon or buffer has been approved. Therefore, R-03 can recommend the extraction method but cannot name a polygon, buffer distance or final clipped dataset. Issue #3 must wait for the group to approve and version the core polygon and buffered extraction polygon.

The repository's current data document lists four candidates:

- Alogboshie
- Nima
- Akweteman
- Alajo

It does not identify a final approved area.

The R-01 Issue #27 description also establishes that R-03 depends on the approved study boundary.

### Recommended boundary treatment

Use two separate spatial concepts:

**Core study boundary**

Defines where the experiment's incident locations and evaluation cases are permitted.

**Buffered extraction boundary**

Includes additional surrounding roads needed to preserve network continuity and allow routes to enter or leave the core study area.

This distinction prevents the project from accidentally treating the extraction boundary as the experimental boundary.

### Buffer selection

No specific buffer distance is approved by the current documents.

The team should compare:

- No buffer.
- A modest buffer.
- A larger buffer where justified by road continuity and plausible unit access.

The final distance should be selected using connectivity and route-access evidence, not convenience.

The extraction polygon should be generated in a suitable projected coordinate system when calculating a metric buffer.

A buffer must not be presented as a real-world flood-risk zone. It is a data-processing margin.

## 8. Provenance Metadata Template

The following metadata should accompany the raw extract and derived study-area file.

```yaml
dataset:
  name: FloodRoute Accra OSM Road Network
  source_provider: Geofabrik
  source_name: Ghana OpenStreetMap Extract
  source_url: "https://download.geofabrik.de/africa/ghana/"
  source_filename: null
  source_data_timestamp: null
  acquisition_timestamp_utc: null

geography:
  study_area_name: null
  boundary_file: null
  boundary_version: null
  boundary_crs: null
  buffer_distance_metres: null
  buffered_boundary_file: null

processing:
  raw_format: osm.pbf
  output_format: osm.pbf
  extraction_tool: Osmium
  extraction_tool_version: null
  extraction_command: null
  graph_loader: OSMnx
  graph_loader_version: null
  network_type: null
  python_version: null
  uv_lock_version: null

integrity:
  raw_file_size_bytes: null
  raw_sha256: null
  extracted_file_size_bytes: null
  extracted_sha256: null
  validation_timestamp_utc: null

licensing:
  data_license: ODbL-1.0
  attribution: "© OpenStreetMap contributors"
  attribution_url: "https://www.openstreetmap.org/copyright"
  derived_database_notes: null

storage:
  raw_extract_location: null
  derived_graph_location: null
  repository_commit_reference: null
```

Fields should be completed using actual acquisition and processing evidence. No date, count, checksum or boundary should be invented.

## 9. Integrity and Completeness Verification

The extract should undergo two levels of verification.

### 9.1 File-level verification

| Check | Purpose |
|---|---|
| SHA-256 checksum | Detect accidental changes or file corruption |
| File size | Identify incomplete or unexpected files |
| Osmium file information | Check that the file is readable and recognised |
| Format validation | Confirm that the file is a valid PBF |
| Coordinate bounds | Confirm that extracted features are geographically plausible |
| Source metadata | Confirm that the correct source and date were recorded |

### 9.2 Road-network verification

After local graph construction, record:

- Total graph nodes.
- Total directed edges.
- Unique physical road segments where identifiable.
- Road-class distribution.
- Number of weakly connected components.
- Number of strongly connected components.
- Isolated nodes and small components.
- Missing or invalid coordinates.
- Missing road classifications.
- Duplicate or invalid edge records.
- One-way and access restrictions.
- Road segments crossing the extraction boundary.
- Network coverage inside the core study boundary.

The graph should also be checked for:

1. Positive, finite road lengths.
2. Valid edge geometry.
3. Consistent coordinate reference systems.
4. Correct directed-edge behaviour.
5. Missing referenced nodes.
6. Unexpected disconnected areas.
7. Whether plausible routes exist between candidate unit locations and incident locations.

### Important limitation

These checks can identify many technical defects, but they cannot prove that every road in Alajo or another neighbourhood is mapped correctly.

A connected OSM graph is not automatically a complete or accurate real-world road network.

Full graph-loader acceptance and implementation testing remain the responsibility of R-04 / Issue #4.

## 10. Licensing, Attribution and Storage

### 10.1 OpenStreetMap licence

OpenStreetMap data is distributed under the Open Database License 1.0 (ODbL).

The licence permits copying, distribution and adaptation subject to its conditions, including attribution and applicable share-alike obligations.

Official references:

- https://www.openstreetmap.org/copyright
- https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
- OSMF's endorsed guidance for produced works and the explicit computer games/simulations section [18].

### 10.2 Attribution

The project should use the OSMF-recommended attribution wording **“OpenStreetMap”** and make the ODbL/licence page accessible. The familiar **“© OpenStreetMap contributors”** wording may also be used where suitable, but the OSMF guideline specifies attribution to “OpenStreetMap” and a clear indication/link to the Open Database License [18].

It should also make the ODbL licence accessible:

https://www.openstreetmap.org/copyright

Attribution should be visible where the OSM-derived map or other relevant produced work is presented. A data directory or metadata record should also identify the source and licence when distributing the data.

### 10.3 Derived databases, produced works and the 3D simulation

The team must distinguish between:

- The original OSM extract.
- A filtered or adapted OSM road database.
- A graph derived from OSM.
- A visualisation or rendered map using OSM information.
- Original simulated incidents, flood scenarios and response-unit information.

The licensing treatment of a produced visual work is not automatically identical to the treatment of a derived database.

If a derived database is publicly distributed, the ODbL share-alike requirements must be considered. A produced work may have different licensing treatment, but the underlying database obligations must not be ignored.

The 3D simulation makes the OSMF's computer-game/simulation guidance directly relevant: OSM attribution may be placed on an application-startup splash screen, in the simulation view/gameplay, on a credits page, in a menu or another suitable location; detailed licence information must be easy to find [18]. If the simulation includes a substantial extractable OSM-derived database (for example, embedded road geometry intended to be queried or reconstructed), assess it as a database/derivative database rather than assuming it is merely a rendered produced work. For an interactive map, attribution should be legible and visible in the map vicinity or another OSMF-recognised location, with access to licence details [18].

The team should not assume that applying a separate software licence to FloodRoute automatically licences the OSM data.

### 10.4 Storage recommendation

Recommended arrangement:

- Keep the original Ghana PBF file outside the tracked source-code files.
- Keep the study-area PBF extract in controlled local data storage.
- Avoid committing large raw data files without explicit approval.
- Commit the provenance metadata, boundary definition and processing instructions where permitted.
- Store a derived graph separately and assess its size and licensing before deciding whether to distribute it.
- Include the required OSM attribution and licence information.

This is consistent with R-02's data-governance recommendations. The detailed hybrid storage matrix, GitHub file/LFS limits, practical offline-to-archive workflow and attribution placement for the 3D simulation are in [§12.6](#126-practical-hybrid-storage-github-limits-and-offline-workflow) and [§12.8](#128-enhanced-osm-licensing-and-attribution).

## 11. Limitations, Unresolved Questions and Recommended Decision

### 11.1 Limitations

1. No approved study-area boundary has been retrieved.
2. No final OSM extract has been downloaded or inspected.
3. Road counts and network completeness cannot yet be measured.
4. Provider update timestamps can change, so the exact source version must be archived or identified at acquisition.
5. OSM coverage does not guarantee that every road is mapped or correctly classified.
6. The suitability of a particular network filter must be checked against the project's emergency-vehicle assumptions.
7. ODbL obligations for the final 3D environment and derived graph may require additional interpretation.
8. The final buffer distance cannot be determined before the boundary and road-network evidence are available.

### 11.2 Outstanding decisions

| Decision | Current position |
|---|---|
| Final study area | Pending R-01 approval |
| Exact boundary polygon | Pending |
| Buffer distance | Pending |
| Primary OSM source | Geofabrik Ghana recommended; use a preserved dated PBF snapshot, not an unrecorded mutable `latest` alias |
| Alternative source | BBBike custom extract |
| Raw file format | `.osm.pbf` recommended |
| Local extraction tool | Osmium recommended |
| Local graph loader | OSMnx 2.2.0 recommended for the current Python 3.13 environment |
| Raw extract storage | Keep outside tracked source files unless approved |
| Final attribution and distribution approach | Apply ODbL and obtain any needed clarification |

### 11.3 Recommended decision

I recommend that FloodRoute adopt the following approach:

1. Use Geofabrik's Ghana `.osm.pbf` extract as the primary upstream data source.
2. Preserve the exact source file and record its date and SHA-256 checksum.
3. Use the R-01-approved boundary and buffer to generate a smaller local PBF extract with Osmium.
4. Use the project's locked OSMnx 2.2.0 environment to construct the local road graph.
5. Retain all relevant connected components during initial validation.
6. Record graph statistics and data-quality findings before finalising the graph.
7. Keep the raw extract outside the repository unless a separate storage decision permits otherwise.
8. Apply ODbL attribution and document derived-database obligations.
9. Keep all data access outside the running prototype; no online downloads or API calls at runtime.

**Decision status:** Research recommendation only. It is not yet an approved project-wide decision. The lecturer-approved Alajo direction is recorded, but the exact boundary and buffer remain pending R-01/#27. R-02 has been submitted and Issue #28 closed; its governance recommendations inform this package but do not themselves approve the acquisition.

The recommendation should be reviewed alongside R-01 and R-02 before Issue #3 performs the actual acquisition.

---

## 12. Extended Geographic, Hazard, Workflow, Resource, Storage and Runtime Analysis (27 December 2026)

> **Scope boundary:** This section integrates the additional 27 December 2026 scope direction confirmed by the group leader with verified provider/documentation evidence. It is research analysis only: **no geographic data has been acquired, no boundary or numeric parameter has been invented, no code or documentation outside this report has been changed, and no project-wide technical decision is marked approved.** Illustrative design concepts are provided as editable SVGs in `research/figures/`; they are **not** screenshots, verified maps, real boundaries, real coordinates or simulation results.

### 12.1 Evidence status legend and group-leader-confirmed decisions

Every substantive statement in this extended analysis carries one of the following labels so that evidence, direction and assumption are never conflated:

| Label | Meaning |
|---|---|
| **Verified fact** | Checked against a reachable official/primary source or the repository file as of 27 December 2026; citation placed beside the claim. |
| **Group-leader-confirmed decision** | Reported as confirmed by the group leader (including the lecturer-approved scope direction reported on 26 December 2026). No lecturer identity, written approval, ethics approval/exemption or technical-detail approval is claimed. |
| **Researcher recommendation** | Proposed by this R-03 research package; requires explicit group approval before downstream implementation. |
| **Unverified assumption** | Plausible design input that cannot be confirmed until data acquisition, technical review or owner confirmation. |
| **Unresolved question** | Requires an explicit group/lecturer/owner decision; must not be filled with an invented value. |

**Group-leader-confirmed decisions recorded on 27 December 2026** (all labelled *group-leader-confirmed decision*, not approved technical specifications):

1. **Study locality and extent:** Alajo, Accra, with a smaller selected experimental area; a **core simulation boundary** plus a **larger extraction boundary/buffer**. Exact polygon, OSM relation ID, core extent and buffer distance are **unresolved** ([§7](#7-boundary-and-buffer-requirements), [§11.2](#112-outstanding-decisions)).
2. **OSM roles:** three combined roles — geographical reference for the modelled 3D environment, real road geometry, and routing-graph substrate ([§5A.1](#5a1-group-leader-confirmation-on-27-december-2026-recorded-not-technically-approved)).
3. **Map-based 3D representation:** roads, junctions, selected buildings, landmarks, terrain/elevation, rivers, drains, waterways, incident/hazard areas, emergency facilities and safe destinations.
4. **Three workflows:** Workflow A ("evacuate away from an incident"), Workflow B ("travel towards a selected destination" under flood/fire/heavy rain), and the emergency-response/dispatch workflow ([§12.4](#124-three-workflows-versus-b0b1p1p2)).
5. **Route objectives:** distinguish shortest distance, fastest estimated travel time and lowest-risk feasible route; explicitly not ordinary shortest-path navigation.
6. **Multi-agency resources:** NADMO across all incident types; Fire Service for fire; ambulances/hospitals/medical personnel where medical need exists (including relevant floods); mixed flood/fire may require all three; distinguish agency, facility, unit/base and mobile response resource ([§12.5](#125-multi-agency-resource-matrix-and-homogeneous-units-conflict)).
7. **Algorithmic baseline:** preserve B0 Uniform-Cost Search, B1 A* with admissible heuristic, P1 Risk-aware A*, P2 Event-triggered replanning; the three workflows are **use cases**, not replacements; do not claim all four methods are risk-aware; no invented numerical weights, radii, thresholds, speeds or margins ([§12.4](#124-three-workflows-versus-b0b1p1p2)).
8. **Runtime and storage:** Python 3.12+; Apache Spark excluded from the initial implementation (small local graph + NetworkX insufficient justification; reconsider only on measured need); hybrid storage combining ordinary Git, conditional Git LFS and a separate approved store for very large raw extracts, with provider not selected ([§12.6](#126-practical-hybrid-storage-github-limits-and-offline-workflow), [§12.7](#127-python-312-and-no-apache-spark-rationale)).

The group leader explicitly authorised recording these direction decisions; **authorisation to record is not approval of the Geofabrik recommendation, any polygon, any storage provider, or any implementation change.**

### 12.2 Geographic-layer source matrix

The table maps the confirmed 3D map layers to candidate sources. **Verified fact** entries describe what the official documentation states; they do **not** confirm that any feature exists in Alajo or that any file has been acquired. All row statuses are *not acquired* under R-03.

| Layer | Candidate source and verified facts | Intended role in modeled 3D Alajo environment | Status, qualification and evidence label |
|---|---|---|---|
| **Roads** | OpenStreetMap via Geofabrik Ghana dated `.osm.pbf` snapshot (`ghana-latest.osm.pbf` 113 MB reported on 27 Dec 2026; dated snapshots and MD5 sidecars; contributor usernames/user IDs/changeset IDs omitted) [13][17]. OSM PBF format is compact and tool-supported [6]. | Real road geometry for 3D model; routing-graph substrate for B0/B1/P1/P2; geographical reference for junctions. | **Researcher recommendation** (Geofabrik as source) + **group-leader-confirmed decision** (three OSM roles). Coverage, completeness, access tags and connectivity are **unverified** until the approved boundary and actual extract exist; no counts asserted. |
| **Buildings** | OpenStreetMap building polygons and optional height/level tags: `height=*` in metres by default, `building:levels=*`, `est_height=*`, `source:height=*` [26]. | Selected buildings as 3D visual context/landmarks; not a complete building inventory. | **Unverified assumption** that selected buildings can be represented from OSM. Height coverage varies and may be absent or approximate; no building count or height values asserted. |
| **Waterways / rivers** | OpenStreetMap linear waterway features (tags to be verified against the actual extract); institutional hydrological context from Ghana Hydrological Authority [23]. | Visual hydrological context in 3D view; candidate input to a **synthetic** susceptibility proxy (not observed flood extent). | **Unverified assumption** of local feature completeness; no authoritative Alajo hydrography verified; no river widths, depths or flow values. |
| **Drains and culverts** | OpenStreetMap drainage features where mapped; Ghana Hydrological Authority **Drainage Unit** listed among HYDRO services [23]. | 3D drainage context; candidate synthetic proximity proxy for scenario generation. | **Unverified assumption**; OSM drain/culvert mapping is likely incomplete and no Alajo drain inventory has been obtained. HYDRO does not present a downloadable Alajo drain dataset on the inspected page [23]. |
| **Terrain / elevation — Copernicus DEM GLO-30** | Copernicus Digital Elevation Model, GLO-30 global 30 m product derived from TanDEM-X (2011–2015), free; DOI `10.5270/ESA-c5d3d65`; notice `© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved`; documented <4 m absolute vertical and <6 m horizontal error at 90% confidence [21]. | Contextual 3D terrain relief / ground-surface base layer. | **Verified fact** (product documentation) + **researcher recommendation** (candidate terrain source). **DSM, not bare-earth DTM**: includes buildings, infrastructure and vegetation; 30 m grid cannot resolve street-scale flooding or kerb/drain micro-topography. Not acquired; licence/attribution and exact tile coverage to be re-verified at any future acquisition. |
| **Terrain / elevation — NASA SRTM 1 arc-second Global** | ~30 m global 1 arc-second product from the 11–22 February 2000 shuttle mission, covering ~80% of land between 60°N and 56°S; void-filled; distributed openly via USGS EarthExplorer; NASA Open Data Portal lists "License not specified" [22]. | Alternative/comparison terrain layer for contextual relief. | **Verified fact** (product/portal metadata) + **researcher recommendation** (comparison candidate only). Also a **DSM-like surface**, not a hydrologically conditioned DTM; older 2000 vintage; portal licence wording is ambiguous, so re-check distribution terms before any use. Not acquired. |
| **Ghana Hydrological Authority (HYDRO)** | HYDRO **Hydrology Unit** collects, analyses and manages hydrological data via a nationwide observation network (water levels/streamflow, FEWS); **Drainage Unit** is a separate listed service [23]. | Institutional contextual reference for flood/drainage terminology and future validation questions. | **Verified fact** (institutional role). **No Alajo gauge record, downloadable dataset or live feed is identified** on the inspected page; no live API integration is permitted under R-03/R-02, and no real hydrological claim is made. |
| **Synthetic rainfall / scenario forcing** | Developer-operated synthetic generator; `docs/DATA_AND_SIMULATION.md` §6.1 proposes low/medium/high rainfall intensity levels but explicitly marks probabilities, timings, report noise and parameters as not fixed. | Drives synthetic closure/hazard states in developer-operated scenarios; separates hidden truth from agent-visible reports. | **Group-leader-confirmed decision** (developer-operated simulated scenarios, no real public participants) + **unresolved question** (exact intensities, distributions and seeds). Not real gauge or forecast data; no numeric rainfall thresholds asserted. |

**DSM-vs-DTM and no-hydraulic-model qualification (verified fact / researcher recommendation):** Copernicus DEM GLO-30 and NASA SRTM 1 arc-second are *digital surface models* (or surface-derived elevation products) representing the top of buildings, vegetation and infrastructure, whereas a *digital terrain model* (DTM) represents bare-earth ground; the Copernicus DEM documentation explicitly contrasts DSM and DTM products [21]. For FloodRoute, elevation is **contextual 3D relief only**, not a flood-depth or flow-velocity predictor. `docs/DATA_AND_SIMULATION.md` §6 and §11 explicitly state that the synthetic generator is a **stress-testing tool, not a hydrological model**, does not model water depth, flow velocity or drainage capacity, and that daily rainfall totals cannot drive minute-level closures; the proposal likewise treats synthetic closures as non-real flood events [27]. Consequently, **terrain rasters, proximity buffers and synthetic rainfall are not combined into any calibrated inundation or hydraulic model in this research**, and no stage/depth/radius/weight values are proposed.

**Illustrative design concept:** [Geographic data and offline pipeline](../figures/R03_geographic_data_and_offline_pipeline.svg) — editable SVG showing candidate geographic layers, one-time acquisition/extraction and offline runtime separation; no real boundaries, coordinates or feature counts.

### 12.3 Hazard representation: buffers, polygons and edge attributes

**Group-leader-confirmed decision:** incident/hazard areas, roads, junctions and safe destinations appear in the modeled 3D representation; three workflows must distinguish closed roads from passable-hazardous roads ([§12.1](#121-evidence-status-legend-and-group-leader-confirmed-decisions)). **Unresolved question:** which representation(s) carry operational meaning in the simulation.

| Representation | What it is | Strengths | Limitations and R-03 position |
|---|---|---|---|
| **Buffer / proximity zone** | Distance margin around a waterway, drain, incident or unsafe area (e.g., synthetic exposure proxy). | Simple to compute from OSM geometry; visually clear as a planning margin. | A buffer is **not** a flood inundation polygon or a real risk zone. Existing R-03 [§7](#7-boundary-and-buffer-requirements) explicitly forbids presenting an extraction buffer as a flood-risk zone. No radii are approved or invented. **Researcher recommendation:** at most a labelled synthetic proximity proxy; never a claimed real hazard boundary. |
| **Hazard polygon** | Area footprint representing an affected/unsafe zone (real or synthetically generated). | Intuitive in a 3D map for showing incident extent and safe-destination exclusion. | Requires an authoritative inundation source or an explicit hydraulic model; **none has been acquired or approved**. Any scenario-generated polygon must be labelled synthetic with provenance and seed. **Unresolved question:** whether modelled hazard polygons are needed for Workflow A/B and who approves their generation rules. |
| **Edge attributes** | Time-varying status, severity/risk, confidence and report metadata attached to road edges. | Directly consumable by B0/B1/P1/P2 cost/replanning logic; supports hidden-truth vs agent-visible-report separation in `docs/DATA_AND_SIMULATION.md` §7–§8 [27]. | Requires a frozen schema; severity in `docs/ALGORITHMS.md` §2 is a **bounded cost penalty in [0, 1], not a calibrated flood probability** [27]. **Researcher recommendation:** make edge attributes the operational routing contract, with buffers/polygons as visual/proxy context only. |

**Proposed qualitative road-state taxonomy (researcher recommendation / design concept, not implemented; no numeric values):**

| State | Operational meaning | Routing treatment (design intent) |
|---|---|---|
| **Closed / impassable** | Road cannot be traversed under the scenario (true closure in hidden truth, or reported closed to the agent). | Exclude from feasible routes; reported-closed edges receive infinite cost under `docs/ALGORITHMS.md` §2 conservative rule [27]. No finite-cost route → abstain/refer. |
| **Passable-hazardous** | Road is traversable but carries elevated, time-dependent risk (e.g., flood/fire/heavy-rain exposure). | Not excluded; apply a risk-aware cost penalty and extra travel cost where P1/P2 or lowest-risk objective applies. Exact penalty formula, severity scale and weights are **unresolved** and must not be invented here. |
| **Unaffected** | No hazard or closure signal for the edge at decision time. | Normal travel-cost calculation; still subject to report noise and later events. |

**Time dependence and report uncertainty (verified fact from repo design [27]):** hazard state is time-varying — closures have start and reopening times, and agent-visible reports can be missed, delayed, false, conflicting or stale (`docs/DATA_AND_SIMULATION.md` §7–§8). Hidden ground truth is isolated from the agent and consumed only by the outcome simulator. **Unresolved questions:** severity scale, risk formula (`λ`), reopening/conflict rules and hazard time granularity; all explicitly deferred to R-06/R-07/R-08 and group approval.

### 12.4 Three workflows versus B0/B1/P1/P2

**Group-leader-confirmed decision:** the three workflows are operational use cases; B0/B1/P1/P2 remain the four algorithmic methods and are **not** replaced by the workflows; **not all four methods are risk-aware**. No numeric weights, radii, thresholds, speeds or safety margins are approved.

| Workflow (group-leader-confirmed direction) | Inputs and decisions | Objective and fallback behaviour | Simulated-only boundary |
|---|---|---|---|
| **A — Evacuate away from an incident** | Person position, incident/affected area, nearby roads, closures and risks, candidate safe destinations **outside** the unsafe area/buffer. | Fast safe route away from the incident toward a safe destination; consider alternative destinations when the first candidate is unsafe or unreachable; abstain/refer with reason if no safe destination is reachable. | Developer-operated simulated scenarios; no real evacuation instructions to residents. |
| **B — Travel towards a selected destination** under flood, fire or heavy rain | Selected origin and destination, current road/hazard state; **closed** vs **passable-hazardous** distinguished. | Exclude impassable roads; add extra risk/travel cost for passable-hazardous roads; choose the safest practical route; replan when new events appear. If the destination itself is unsafe or unreachable, report that explicitly and offer safe alternatives or referral rather than forcing traversal. | Simulated travel guidance; not live navigation or real-time traffic/weather. |
| **C — Emergency-response dispatch** (Phase 1 baseline) | Locate/classify incident and severity → identify relevant agencies/resources → mapped bases → select units and routes → simulated arrival/response → replan/abstain as events change. | Select eligible simulated units and feasible routes under the confirmed multi-agency constraints ([§12.5](#125-multi-agency-resource-matrix-and-homogeneous-units-conflict)); human confirmation before any simulated alert. | No real 112/NADMO/Fire/ambulance integration; no real alerts. |

**Route objectives to keep distinct (group-leader-confirmed decision):** *shortest distance*, *fastest estimated travel time* and *lowest-risk feasible route* are different objectives and must not be silently treated as the same cost. FloodRoute is therefore **not ordinary shortest-path navigation**. `docs/ALGORITHMS.md` §2–§4 defines `t(e) = length / assumed speed` and `h(n) = haversine(n, goal) / v_max`, with `docs/ALGORITHMS.md` §12 noting the unresolved choice between distance and travel time for B0/B1 and travel time preferred for comparability [27]. Any extension to Phase 2 objectives or multi-objective reporting requires group/lecturer confirmation.

| Method (preserved baseline, verified from `docs/ALGORITHMS.md` §1 [27]) | Risk-aware cost | Heuristic | Replanning | Relationship to three workflows |
|---|---|---|---|---|
| **B0** — Uniform-Cost Search | No | None | No | Conventional non-risk-aware baseline for dispatch; may be used as a non-risk-aware comparator on a single objective, but does **not** implement hazard-aware evacuation or safest-practical-route selection. |
| **B1** — A* with admissible heuristic | No | Straight-line distance / `v_max` | No | Isolates heuristic effect on the same non-risk-aware cost model; **not** risk-aware. |
| **P1** — Risk-aware A* | Yes | Same admissible heuristic | No | Risk-aware cost on reports available at decision time; applicable to risk-aware variants of A/B/C without replanning. |
| **P2** — Risk-aware A* with replanning | Yes | Same admissible heuristic | Yes, on a relevant new report | Risk-aware + event-triggered replanning from current position; applicable to evolving A/B/C scenarios. |

**Fallback rule for unsafe or unreachable destinations (researcher recommendation, pending approval):** no route should be forced through a closed or unsafe area; where a destination is unsafe or unreachable, the simulated output must state the condition, present verified safe alternatives if any exist, and otherwise abstain/refer with evidence — consistent with `docs/ALGORITHMS.md` §8 abstention/referral design [27]. **Illustrative design concept:** [FloodRoute three-workflow wireframe](../figures/FloodRoute_three_workflow_wireframe.svg).

### 12.5 Multi-agency resource matrix and homogeneous-units conflict

**Group-leader-confirmed decision:** emergency response spans NADMO (all incident types), Fire Service (fire), and ambulances/hospitals/medical personnel when medical need exists, including relevant floods; mixed flood/fire may require all three. The four concepts below must be kept distinct:

- **Agency** — the organisation (e.g., NADMO, Fire Service, medical/ambulance service).
- **Facility** — a fixed place (e.g., hospital, fire station, base); **a hospital is a facility, not a mobile response resource**.
- **Unit / base** — the assigned simulated unit and its origin/staging location.
- **Mobile response resource** — the personnel/vehicle that travels (e.g., an ambulance, fire appliance, medical team or NADMO response team).

| Agency / simulated resource class | Incident relevance (confirmed) | Fixed facility / base (conceptual) | Mobile response resource (conceptual) | Simulated representation and caveat |
|---|---|---|---|---|
| **NADMO** | Across all incident types (flood, fire, heavy rain; mixed events). | Simulated coordination/response base location, if approved. | Simulated disaster-response team/unit. | **Group-leader-confirmed decision** on relevance; **no real inventory, station list, roster, eligibility weights or counts asserted**. |
| **Fire Service** | Fire; mixed flood/fire incidents. | Simulated fire station (facility). | Simulated fire appliance / firefighting team. | **Group-leader-confirmed decision**; no real station coverage or response-time data. |
| **Ambulance / medical personnel** | Where medical need exists, including relevant floods; mixed incidents. | **Hospital / health facility** (fixed facility). | **Ambulance and medical personnel** (mobile response resource). | **Group-leader-confirmed decision**; a hospital is not itself a travelling unit. No real hospital capacity or ambulance inventory asserted. |

**Mixed flood/fire events (group-leader-confirmed decision):** may require NADMO, Fire Service and medical/ambulance resources simultaneously; any simulated multi-agency selection must be explicitly rule-based and logged. **Unresolved questions:** eligibility rules, agency/resource ranking, multi-unit coordination, base/facility locations, travel speeds and arrival/response metrics. No real emergency service is contacted or represented as an authoritative register.

**Documented conflict requiring reconciliation (verified fact, repository-internal [27]):** `docs/ALGORITHMS.md` §7 states *"Units are homogeneous in the core experiment; detailed capability, fuel, crew and equipment modelling is out of scope"*; `docs/DATA_AND_SIMULATION.md` §5 specifies *"Homogeneous responder units"* and excludes capability modelling; `docs/PROJECT_SPECIFICATION.md` records *"Homogeneous units proposed"*. This **conflicts with the 27 December 2026 group-leader-confirmed multi-agency resource distinctions**. R-03 does **not** edit those documents. **Researcher recommendation:** preserve the homogeneous-unit assumption for the original B0/B1/P1/P2 dispatch comparison until the group explicitly approves an extension, and treat multi-agency eligibility/selection as a confirmed workflow requirement whose ranking rules remain pending (DR-01/DR-08 and Issue #5). Until that conflict is resolved, do not claim that unit selection implements multi-agency capability matching.

### 12.6 Practical hybrid storage, GitHub limits and offline workflow

**Group-leader-confirmed decision:** hybrid storage — ordinary Git for lightweight text/small artifacts, Git LFS conditionally for selected large derived geographic datasets/assets after quota/bandwidth/team-access/file-size checks, and a separate approved storage location for very large raw OSM extracts (**provider not selected; no paid service or cost assumed**). GitHub retains acquisition instructions and provenance regardless of where binaries live.

| Tier | Content | Decision status and controls |
|---|---|---|
| **Ordinary Git (tracked)** | Source code, documentation, tests, configuration, small synthetic datasets, case manifests, provenance YAML/JSON, checksums, reproduction scripts, small SVG figures (including the three `research/figures/` design concepts). | **Group-leader-confirmed** for this tier. No secrets, personal data or large binaries; ODbL attribution in docs/figures where OSM information is used. |
| **Git LFS (conditional)** | Selected large **derived** geographic datasets/assets (e.g., clipped study-area PBF, cached road graph, 3D terrain/building meshes) **only if** size, quota, bandwidth, team access and licensing checks pass. | **Confirmed as conditional option, not enabled or approved for specific files.** No LFS tracking configured by R-03; requires explicit approval before use. |
| **Separate approved storage (provider NOT selected)** | Very large **raw** OSM extracts (e.g., country-level PBF) and large raw elevation rasters. | **Group-leader-confirmed** category; exact provider, costs, access controls and retention **unresolved**. Do not assume a paid or free hosted service. |
| **GitHub repository metadata (always tracked)** | Acquisition instructions, exact source URL and snapshot identifier, source data timestamp, acquisition timestamp, file size, SHA-256 checksum, licence/attribution and reproducible processing commands. | **Researcher recommendation** consistent with [§6](#6-recommended-acquisition-procedure), [§8](#8-provenance-metadata-template) and R-02 governance. Ensures reproducibility even when the binary is external. |
| **Local untracked scratch** | Temporary downloads/extraction intermediates during an approved acquisition run. | Operational only; never relied on as the sole reproducibility record. |

**Verified GitHub limits and LFS quotas (accessed 27 December 2026; subject to change — re-check before acquisition):**

- Regular Git files: **>50 MiB** produces a Git warning (push still succeeds); **100 MiB** is a hard push block; **25 MiB** maximum via browser upload; repositories should ideally stay **<1 GB** and are strongly recommended **<5 GB** [24].
- Git LFS billing: Free/Pro/Free Organisation accounts include **10 GiB free storage and 10 GiB free bandwidth per month**; Team/Enterprise Cloud include **250 GiB**; usage above quota is metered — with a **$0 budget** LFS usage is blocked for the rest of the calendar month, whereas a deleted budget allows billed overages. Storage/bandwidth is account-level and charged to the owner [25].
- Consequence (**researcher recommendation**): a country-level Ghana PBF (reported 113 MB on 27 Dec 2026 [13]) exceeds the 100 MiB hard block, so it **must not** be committed to ordinary Git; it belongs in the separate approved storage tier with full provenance recorded in Git. Dated snapshots, LFS eligibility or an alternative smaller permitted source must be checked at actual acquisition time.

**Practical offline-to-archive workflow (researcher recommendation; stages 1–5 belong to Issue #3/#4/#24, not R-03):**

| Stage | Action | Repository artefact | Runtime network use |
|---|---|---|---|
| 0 | Group approves boundary, OSM roles, source and storage tier. | Approved decision in `FLOODROUTE_RESEARCH_DECISION_REGISTER.md`. | None |
| 1 | **One-time acquisition** of a dated upstream extract outside the runtime (Issue #3). | Source URL, timestamp, size, SHA-256, licence record. | One-time, approved only |
| 2 | Local Osmium polygon extraction and OSMnx graph / 3D-derived asset build ([§6](#6-recommended-acquisition-procedure)). | Versioned commands, tool versions, boundary hash, provenance YAML. | None (local files only) |
| 3 | Validation: PBF/format, coordinate bounds, graph checks, attribution audit ([§9](#9-integrity-and-completeness-verification)). | Validation log and statistics (no invented values). | None |
| 4 | Store binaries per approved tier; commit only metadata, scripts, manifests and small figures; conditional LFS only after checks. | Metadata + scripts in Git; binaries in approved store/LFS. | None |
| 5 | **Offline runtime:** frozen local extract/graph/3D assets consumed by B0/B1/P1/P2 and workflows A/B/C; offline enforcement tests (Issue #24). | Test evidence and reproduction instructions. | **Forbidden** (no OSMnx online helpers, Overpass, geocoding, weather or routing APIs) |

**Illustrative design concept:** [Hybrid data storage architecture](../figures/R03_hybrid_data_storage_architecture.svg).

### 12.7 Python 3.12+ and no Apache Spark rationale

**Group-leader-confirmed decision (27 December 2026):** Python 3.12+ is the supported runtime; Apache Spark is **excluded from the initial implementation** because a small local graph plus NetworkX is sufficient justification-wise; revisit Spark only if measured need arises and the group explicitly approves it.

**Python 3.12+ rationale (verified fact + researcher recommendation):** OSMnx 2.2.0 requires Python >=3.12 and exposes `osmnx.graph.graph_from_pbf()` for local PBF loading [15][16]; the repository's `uv.lock` resolves OSMnx 2.2.0 for Python >=3.12 and 2.1.2 below Python 3.12 [27]. Python 3.12+ therefore aligns the declared runtime with the recommended local PBF loading path and the documented Python 3.13 local development environment.

**`pyproject.toml` mismatch to resolve before implementation (verified fact [27]):** `pyproject.toml` declares `requires-python = ">=3.11"` (line 6) and Ruff `target-version = "py311"` (line 31); `docs/ARCHITECTURE.md` line 232 likewise states `Python 3.11+` with local development on Python 3.13; `uv.lock` line 3 mirrors `requires-python = ">=3.11"`. These conflict with the 27 Dec **group-leader-confirmed Python 3.12+** direction. Issue #4 must update the supported runtime metadata and regenerate/validate `uv.lock` before relying on OSMnx 2.2.0's public PBF API. **R-03 does not modify `pyproject.toml`, `uv.lock` or `docs/ARCHITECTURE.md`.**

**No-Spark rationale (researcher recommendation grounded in verified repo facts):** `docs/ALGORITHMS.md` §11 notes that *"The study area is deliberately small, so running a search from each available unit is feasible"* and records nodes expanded/runtime rather than assuming efficiency; `docs/ARCHITECTURE.md` specifies a local Python command-line/notebook prototype using OSMnx and NetworkX with pytest, with no server, database or external API [27]. Under those conditions, a distributed engine adds cluster/JVM deployment, serialisation and determinism/tie-breaking overhead without a demonstrated performance requirement. Excluding Spark keeps the offline prototype reproducible and testable on a single machine. This is **not** a claim that Spark is incapable; it is an evidence-based decision to defer it unless measured graph size or runtime justifies reconsideration and explicit approval. No benchmark numbers are asserted here.

### 12.8 Enhanced OSM licensing and attribution

**Verified fact — core obligations [4][18][19]:** OSM data is distributed under the Open Database License 1.0 (ODbL); attribution and applicable share-alike/derived-database obligations apply. OSMF's *Licence/Attribution Guidelines* (adopted 25 June 2021, page updated 10 September 2026) specify attribution to **"OpenStreetMap"** with a clear, accessible indication/link to the ODbL (`https://www.openstreetmap.org/copyright`); **"© OpenStreetMap contributors"** may also be used where suitable [18]. The guidelines cover databases, interactive maps, static images, routing engines and **computer games/simulations**, with acceptable placement including a startup splash screen, credits page, menu or within the simulation view, with detailed licence information easy to find [18]. The **<100 features / <10,000 m² static-image attribution exemption** exists in the guidelines but **FloodRoute does not rely on it**, because the 3D environment and derived road network exceed a trivial feature reference and interactive/simulation use is explicitly covered [18].

**Verified fact — Produced Work vs Derived Database [19]:** OSMF's *Produced Work* guideline (endorsed 6 June 2014) notes that PNG/JPG/PDF/SVG outputs are usually Produced Works whereas database dumps usually are not, and that ODbL §4.6 underlying database obligations remain relevant. Applying a separate software licence to FloodRoute does **not** relicense OSM data.

**Implications of the three confirmed OSM roles (group-leader-confirmed roles + researcher recommendation on compliance):**

| OSM role | Licensing treatment to document | Practical control |
|---|---|---|
| Geographical reference for 3D environment | Attribution still required where OSM-derived information is used; provenance records what was referenced or transformed. | Visible attribution in simulation credits/splash and figure captions; source/provenance entry. |
| Real road geometry in 3D model / visual layers | If substantial extractable OSM geometry is embedded in 3D assets, assess as **Derived Database**, not merely a rendered Produced Work. | Keep 3D-derived geometry separately documented from original synthetic assets; record ODbL/share-alike analysis. |
| Routing-graph substrate | A filtered/clipped/transformed OSM road graph is likely a **Derived Database** under ODbL [19]. | Label raw PBF, clipped PBF and cached graph separately; record checksums, source date, licence and attribution; review public distribution before publishing any derived database. |

**Proposed attribution placement (researcher recommendation):** visible in-application credits/startup splash and map vicinity for interactive views; caption/attribution text in every OSM-derived SVG/map figure (the three `research/figures/` concepts include `"© OpenStreetMap contributors — ODbL"` as design-concept attribution); provenance/licence entry in dataset metadata and documentation; accessible link to `https://www.openstreetmap.org/copyright`. Original synthetic incidents, hazards, units and 3D assets must be kept clearly distinguishable so they do not obscure OSM-derived components. Share-alike interpretation for publicly distributed derived databases remains an **unresolved question** for R-02/owner confirmation; this report does not provide legal advice.

### 12.9 Handbook accessibility and evidence limits

- **Handbook not accessible (unresolved limitation):** `DCIT313_Semester_Project_Handbook_2026_2027.docx` was **not found locally** after a repository glob (`**/*Handbook*`) and a recursive search of the user profile's Documents, Desktop, Downloads and AppData\Local for `*DCIT313*Handbook*` and `.docx` files on 27 December 2026. R-02 cites the handbook as a ChatGPT Library source, but it could not be directly inspected in this research pass. **No handbook page number, clause, quotation, mandatory diagram list or submission rule is asserted here.** Exact course handbook requirements remain to be confirmed from the original document by the group/lecturer.
- Official provider pages were accessed on **27 December 2026** [13][18][19][21][22][23][24][25][26]; file sizes, quotas and licence notices can change and must be re-verified at any future acquisition.
- Copernicus DEM attribution notice and NASA SRTM portal licence wording ("License not specified") are reproduced as metadata only; redistribution terms for any elevation product must be checked before use [21][22].

### 12.10 Consolidated decision and acceptance status

| Category | Items | Status |
|---|---|---|
| **Group-leader-confirmed direction (27 Dec 2026)** | Alajo + smaller experimental area; core vs extraction boundary concept; OSM's three combined roles; 3D map layers; Workflows A/B + emergency dispatch; three distinct route objectives; multi-agency NADMO/Fire/medical resources; B0/B1/P1/P2 preserved; Python 3.12+; no Spark initially; hybrid storage tiers. | Recorded as group-leader confirmation; exact technical parameters and approvals remain pending. |
| **Researcher recommendations (not approved)** | Geofabrik dated Ghana PBF as primary source [13][17]; Osmium `complete_ways` extraction; OSMnx 2.2.0 local `graph_from_pbf()` [15][16]; Copernicus DEM GLO-30 as contextual relief candidate [21]; edge attributes as operational hazard contract; hybrid storage workflow; ODbL attribution/derived-database controls. | **Pending group approval**; Geofabrik recommendation is **not** marked fully approved. |
| **Unresolved / blocked** | Exact Alajo polygon, OSM relation ID, core extent, buffer distance; 3D asset pipeline; hazard/risk formula, weights, radii, thresholds, speeds; multi-agency eligibility/ranking and `docs/ALGORITHMS.md` §7 homogeneous-units conflict; `pyproject.toml`/`uv.lock` Python 3.12+ update; LFS enablement and external storage provider; share-alike interpretation; handbook requirements. | Must be decided by authorised owners before dependent implementation issues proceed. |
| **Explicit non-completion statement** | No OSM extract, DEM raster or hydrological dataset acquired; no graph loading, 3D environment, routing, dispatch or offline-guard implementation; no source code, test, `pyproject.toml`, `uv.lock` or unrelated Issue (#3/#4/#24) edited; no runtime network dependence introduced. | **Verified** by inspection of this repository working tree and R-03 task scope. |

## 13. References

1. Geofabrik. *OpenStreetMap Data Download Server — Ghana.* https://download.geofabrik.de/africa/ghana/
2. Geofabrik. *Technical Details of OpenStreetMap Extracts.* https://download.geofabrik.de/technical.html
3. BBBike. *BBBike Extract Service.* https://extract.bbbike.org/
4. OpenStreetMap Foundation. *OpenStreetMap Copyright and Licence.* https://www.openstreetmap.org/copyright
5. OpenStreetMap Foundation. *Licence Attribution Guidelines.* https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
6. OpenStreetMap Wiki. *PBF Format.* https://wiki.openstreetmap.org/wiki/PBF_Format
7. Osmium. *Osmium Tool Manual.* https://osmcode.org/osmium-tool/manual
8. Osmium. *osmium-extract Manual.* https://docs.osmcode.org/osmium/latest/osmium-extract.html
9. Boeing, G. (2025). *Modeling and Analyzing Urban Networks and Amenities with OSMnx.* Geographical Analysis, 57(4), 567–577. https://doi.org/10.1111/gean.70009
10. OSMnx. *Version 2.2.0 User Reference.* https://osmnx.readthedocs.io/en/stable/user-reference.html
11. OSMnx. *Version 2.2.0 Internals Reference.* https://osmnx.readthedocs.io/en/stable/internals-reference.html
12. OpenStreetMap Wiki. *Extracts and Data Downloading.* https://wiki.openstreetmap.org/wiki/Extracts
13. **Geofabrik.** *Download OpenStreetMap data for Ghana* and raw directory index, accessed 27 December 2026. Documents the mutable latest PBF, current source-data timestamp, file metadata, dated PBF snapshots, MD5 sidecars and omission of contributor personal metadata from public extracts. https://download.geofabrik.de/africa/ghana/
14. **BBBike.** *BBBike Extract Service — About and Help*. Documents custom polygon/area selection, PBF and other output formats, daily updates and email-based download notification. https://extract.bbbike.org/extract-dialog/en/about.html ; https://extract.bbbike.org/extract.html
15. **OSMnx.** *Version 2.2.0 User Reference*, `osmnx.graph.graph_from_pbf()` public API. https://osmnx.readthedocs.io/en/stable/user-reference.html
16. **Python Package Index (PyPI).** *OSMnx 2.2.0 release metadata*. Published 18 November 2026; requires Python >=3.12 and lists supported Python versions. https://pypi.org/project/osmnx/2.2.0/
17. **Geofabrik.** *Technical Details of OpenStreetMap Extracts*. Documents PBF format and public-vs-internal metadata treatment and ODbL. https://download.geofabrik.de/technical.html
18. **OpenStreetMap Foundation.** *Licence/Attribution Guidelines*, adopted 25 June 2021, page updated 10 September 2026; includes requirements for databases, interactive maps, static images, routing engines and computer games/simulations. https://osmfoundation.org/wiki/Licence/Attribution_Guidelines
19. **OpenStreetMap Foundation.** *Licence/Community Guidelines/Produced Work*. Explains Produced Work versus Derivative Database distinction. https://osmfoundation.org/wiki/Licence/Community_Guidelines/Produced_Work_-_Guideline
20. **OpenStreetMap Foundation.** *Planet OSM*. Global planet dataset and distribution information. https://planet.openstreetmap.org/
21. **Copernicus Data Space Ecosystem / European Space Agency.** *Copernicus DEM — Global and European Digital Elevation Model (COP-DEM)*, accessed 27 December 2026. Documents GLO-30 global 30 m DSM derived from TanDEM-X (2011–2015), free access, DOI `10.5270/ESA-c5d3d65`, the DLR/Airbus/ESA copyright notice, DSM-vs-DTM contrast and documented absolute vertical/horizontal error bounds at 90% confidence. https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
22. **NASA Open Data Portal.** *Shuttle Radar Topography Mission (SRTM) 1-arc second Global*, accessed 27 December 2026. Documents ~30 m global coverage from the 11–22 February 2000 mission, ~80% land coverage between 60°N and 56°S, void-filling, USGS EarthExplorer distribution and "License not specified" portal status. https://data.nasa.gov/dataset/shuttle-radar-topography-mission-1-arc-second-global
23. **Ghana Hydrological Authority (HYDRO).** *Hydrology Unit* and *Our Services — Drainage Unit*, accessed 27 December 2026. Documents the Hydrology Unit's nationwide hydrological observation/data management role (water levels, streamflow, FEWS) and lists a separate Drainage Unit; no downloadable Alajo dataset is identified. https://hydro.gov.gh/hydrology/
24. **GitHub Docs.** *About large files on GitHub*, accessed 27 December 2026. Documents the 50 MiB warning, 100 MiB hard file limit, 25 MiB browser-upload limit and repository size recommendations. https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
25. **GitHub Docs.** *About billing for Git Large File Storage*, accessed 27 December 2026. Documents free storage/bandwidth quotas (10 GiB Free/Pro/Free organisation; 250 GiB Team/Enterprise Cloud), metered overages and $0-budget blocking behaviour. https://docs.github.com/en/billing/managing-billing-for-git-large-file-storage/about-billing-for-git-large-file-storage
26. **OpenStreetMap Wiki.** *Key:height*, accessed 27 December 2026. Documents `height=*` in metres by default, `building:levels=*`, `est_height=*` and `source:height=*`. https://wiki.openstreetmap.org/wiki/Key:height
27. **FloodRoute repository files**, inspected 27 December 2026: `docs/PROJECT_SPECIFICATION.md`, `docs/DATA_AND_SIMULATION.md`, `docs/ALGORITHMS.md` (§2 cost/heuristic, §7 homogeneous units, §8 abstention, §11 complexity, §12 open questions), `docs/ARCHITECTURE.md` (§10 technology posture, Python 3.11+ line), `docs/TESTING_AND_EVALUATION.md`, `docs/DCIT313_Milestone_2_Proposal.md`, `pyproject.toml` (`requires-python = ">=3.11"`, `target-version = "py311"`), `uv.lock` (dual OSMnx 2.2.0 / 2.1.2 resolution). Internal project design documentation — not external approval evidence.
28. **DCIT313 Semester Project Handbook 2026/2027** — **not accessible locally** in this environment (see [§12.9](#129-handbook-accessibility-and-evidence-limits)); no page or clause content is cited or asserted.

## 14. Repository and Scope Traceability

This research was checked against:

- `docs/PROJECT_SPECIFICATION.md`
- `docs/DATA_AND_SIMULATION.md`
- `docs/ALGORITHMS.md`
- `docs/ARCHITECTURE.md`
- `docs/TESTING_AND_EVALUATION.md`
- `docs/DCIT313_Milestone_2_Proposal.md`
- `pyproject.toml`
- `uv.lock`
- `research/submissions/R-01_Study_Area_Alajo_Boundary_and_Simulation_Scope.md`
- `research/submissions/R-02_Ethics_AI_Use_Privacy_Data_Governance_and_Licensing.md`
- `FLOODROUTE_RESEARCH_DECISION_REGISTER.md`
- GitHub Issue #27 (R-01), Issue #28 (R-02), Issue #29 (R-03)

The R-01 report is available in the repository and was reviewed for this update. It supports Alajo as the lecturer-approved study-area direction reported by the group leader, but it does not establish a verified final polygon, exact OSM object ID, core boundary or buffer. Issue #27 remains open. R-03's source and format recommendations can be reviewed now, but final extraction parameters and Issue #3 acquisition remain blocked on the boundary decision. The DCIT313 handbook (`DCIT313_Semester_Project_Handbook_2026_2027.docx`) was **not accessible locally**; no handbook requirement is asserted ([§12.9](#129-handbook-accessibility-and-evidence-limits)).

**Supporting editable diagrams (illustrative design concepts, not verified maps or screenshots):**

- `research/figures/R03_geographic_data_and_offline_pipeline.svg` — [geographic data and offline pipeline](../figures/R03_geographic_data_and_offline_pipeline.svg)
- `research/figures/FloodRoute_three_workflow_wireframe.svg` — [three-workflow wireframe](../figures/FloodRoute_three_workflow_wireframe.svg)
- `research/figures/R03_hybrid_data_storage_architecture.svg` — [hybrid data storage architecture](../figures/R03_hybrid_data_storage_architecture.svg)

**Related research and implementation tasks:**

- Issue #27 / R-01 — Study-area rationale and boundary evidence (report submitted; issue remains open pending review and boundary approval).
- Issue #28 / R-02 — Ethics, AI-use, privacy, data governance and licensing (report submitted; issue closed at group leader's direction; institutional/owner determinations remain pending).
- Issue #1 — Select and document the final Accra study area.
- Issue #3 — Acquire a static local OSM extract and record data-access evidence.
- Issue #4 — Implement the OSM graph loader and validation.
- Issue #24 — Add offline no-network enforcement checks.

R-03 does not complete or replace these implementation tasks.


---

## 15. R-03 Research Completion Status (27 December 2026)

The finalised research deliverable is prepared for group-leader review. It provides the required source comparison, recommended source and format, local-only acquisition procedure, boundary/buffer interface, provenance template, integrity checks, ODbL/attribution analysis, three editable illustrative SVG diagrams, extended geographic/terrain/hazard/workflow/multi-agency/storage/runtime analysis, limitations and references.

**Group-leader-confirmed direction recorded (26–27 December 2026):** scoped 3D Alajo modeled environment; Phase 1 simulated dispatch and Phase 2 simulated evacuation; developer-operated simulated scenarios; no real public participants; Alajo locality with core simulation boundary plus larger extraction boundary/buffer (exact geometry pending); OSM's three combined roles and confirmed 3D map layers; Workflows A/B and emergency-response dispatch with three distinct route objectives; multi-agency NADMO/Fire/medical resources; B0/B1/P1/P2 preserved; Python 3.12+ and no initial Spark; hybrid Git / conditional LFS / separate approved raw storage. These are recorded as group-leader confirmations, not approved technical specifications or lecturer technical sign-off.

The following are deliberately **not** claimed as completed or approved:

- No OSM extract, Copernicus DEM/SRTM raster, HYDRO dataset or other geographic data has been downloaded or acquired.
- No Alajo boundary polygon, OSM relation ID, core extent or buffer distance has been approved.
- The Geofabrik Ghana PBF source recommendation, Osmium extraction and OSMnx 2.2.0 local loading approach are **researcher recommendations, not a group-approved acquisition decision**.
- No final network filter, hazard/risk formula, numeric weight, radius, threshold, speed or Python runtime metadata change has been adopted (`pyproject.toml` still declares `>=3.11` / `py311`).
- No raw extract or derived graph storage/distribution decision has been finalised; no Git LFS enabled; no external storage provider selected.
- No graph loader, 3D environment, routing, dispatch or offline-guard implementation has been performed; Issues #1, #3, #4 and #24 have not been edited.
- The DCIT313 handbook was not locally accessible; its requirements are unverified.

**Recommended next decisions:** review and approve the R-01 boundary and buffer; confirm the OSM-derived 3D geometry pipeline and attribution/derived-database controls; decide whether to approve the dated Geofabrik PBF + Osmium + OSMnx 2.2.0 approach and the hybrid storage tiers; resolve the `docs/ALGORITHMS.md` §7 homogeneous-units conflict and `pyproject.toml`/`uv.lock` Python 3.12+ mismatch; freeze hazard/risk and multi-agency rules before implementation. The actual download and evidence capture belong to Issue #3, not R-03.

Submission of this research package means the research recommendation and extended analysis are ready for review. It does not authorise acquisition, approve a project-wide data decision, or close the dependent implementation issues.
