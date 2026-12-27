# R-03 — Research Static OpenStreetMap Data Sources, Acquisition and Licensing for FloodRoute

**Project:** FloodRoute — DCIT 313, University of Ghana  
**Related issue:** [#29 — R-03 Research Assignment](https://github.com/NANAOBENG1234/FloodRoute/issues/29)  
**Research status:** Revised research package for group-leader review  
**Research date:** 25–27 December 2026  
**Scope:** Research and recommendations only. No OSM extract has been downloaded or acquired under this task.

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

**Recommended decision:** adopt Geofabrik Ghana PBF as the preferred source, Osmium for local boundary extraction, PBF as the retained raw format, and OSMnx for local graph construction, subject to approval of the R-01 boundary and the acquisition procedure.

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

This is consistent with R-02's data-governance recommendations.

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

## 12. References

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

## 13. Repository and Scope Traceability

This research was checked against:

- `docs/PROJECT_SPECIFICATION.md`
- `docs/DATA_AND_SIMULATION.md`
- `docs/ALGORITHMS.md`
- `docs/ARCHITECTURE.md`
- `docs/DCIT313_Milestone_2_Proposal.md`
- `pyproject.toml`
- `uv.lock`
- GitHub Issue #27 (R-01)
- GitHub Issue #28 (R-02)
- GitHub Issue #29 (R-03)

The R-01 report is now available in the repository and was reviewed for this update. It supports Alajo as the lecturer-approved study-area direction reported by the group leader, but it does not establish a verified final polygon, exact OSM object ID, core boundary or buffer. Issue #27 remains open. R-03's source and format recommendations can be reviewed now, but final extraction parameters and Issue #3 acquisition remain blocked on the boundary decision.

**Related research and implementation tasks:**

- Issue #27 / R-01 — Study-area rationale and boundary evidence (report submitted; issue remains open pending review and boundary approval).
- Issue #28 / R-02 — Ethics, AI-use, privacy, data governance and licensing (report submitted; issue closed at group leader's direction; institutional/owner determinations remain pending).
- Issue #1 — Select and document the final Accra study area.
- Issue #3 — Acquire a static local OSM extract and record data-access evidence.
- Issue #4 — Implement the OSM graph loader and validation.
- Issue #24 — Add offline no-network enforcement checks.

R-03 does not complete or replace these implementation tasks.


---

## 14. R-03 Research Completion Status (27 December 2026)

The research deliverable is prepared for group-leader review. It provides the required source comparison, recommended source and format, local-only acquisition procedure, boundary/buffer interface, provenance template, integrity checks, ODbL/attribution analysis, limitations and references.

The following are deliberately **not** claimed as completed or approved:

- No OSM data has been downloaded or acquired.
- No Alajo boundary polygon, OSM relation ID, core extent or buffer distance has been approved.
- No OSM role (3D reference, road-geometry source, routing-graph substrate or combination) has been selected by the group.
- No final network filter or Python runtime support decision has been adopted.
- No raw extract or derived graph storage/distribution decision has been made.

**Recommended next decisions:** review and approve the R-01 boundary and buffer; choose the OSM role(s) for the 3D simulation; approve the dated Geofabrik PBF + Osmium local extraction + OSMnx local loading approach; and resolve Python 3.11 versus 3.12+ support before Issue #3/#4 implementation. The actual download and evidence capture belong to Issue #3, not R-03.

Submission of this research package means the research recommendation is ready for review. It does not authorise acquisition, approve a project-wide data decision, or close the dependent implementation issues.
