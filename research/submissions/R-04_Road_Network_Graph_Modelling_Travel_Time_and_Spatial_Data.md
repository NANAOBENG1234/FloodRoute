# R-04 — Road-Network Graph Modelling, Travel-Time Estimation and Spatial Data Handling

**Project:** FloodRoute — DCIT 313, University of Ghana  
**Related issue:** [#30 — Research Road-Network Graph Modelling, Travel-Time Estimation and Spatial Data Handling](https://github.com/NANAOBENG1234/FloodRoute/issues/30)  
**Research status:** **ACCEPTED FOR RESEARCH COMPLETION** by the group leader on 29 December 2026; Issue #30 closed as completed. Technical decisions remain pending.  
**Research date:** 2026-12-27  
**Prepared by:** Henry Jagoi — Software/Testing Lead (proposed primary researcher; Issue #30 remains unassigned and assignment is not assumed)  
**Editable figure:** [R04_graph_modelling_pipeline_and_examples.svg](../figures/R04_graph_modelling_pipeline_and_examples.svg) — illustrative design concept only (not an Alajo map, not measured geometry, not an approval record).

> **Scope and non-acquisition notice (required):** This is a research-and-recommendation submission only. It does **not** download or acquire OSM extracts, DEMs, hydrological datasets or any other geographic data; it does **not** call Overpass, geocoding, routing, weather or any external geographic/runtime API; it does **not** implement the graph loader, search algorithms, tests, simulation, UI, or any source code; it does **not** edit `pyproject.toml`, `uv.lock`, `src/`, `tests/`, or existing Issues #1–#29/#31–#38. No unapproved graph policy, speed table, snapping threshold, CRS choice, or documentation change is treated as approved. Research acceptance records completion of this report only; it does **not** mean `DECISION APPROVED` for any project-wide technical choice.

**Evidence labels used:** **[Verified evidence]** = checked against a cited primary/official source or a repository file on 2026-12-27. **[Group-leader-confirmed direction]** = recorded direction from group-leader confirmations captured in project docs/register (not technical approval). **[Research recommendation]** = proposed for review; not approved. **[Assumption]** = provisional input that must be validated/approved. **[Unresolved issue]** = requires explicit group decision.

---

## 1. Recommended graph structure

### Recommendation (proposed, not approved)

**[Research recommendation]** Use a **directed `networkx.MultiDiGraph`** as FloodRoute's canonical road-network representation for the local static OSM extract.

- **Nodes** represent OSM road-network nodes/intersections/endpoints retained after filtering/simplification.
- **Directed edges** represent traversable road segments in the direction of travel.
- **Parallel edges** are allowed by the MultiDiGraph key `(u, v, k)` so that distinct OSM ways/segments between the same endpoints (or same-direction parallel carriageway/service segments) are not silently collapsed.
- The graph is **immutable during a run**; dynamic flood conditions are represented as scenario/report attributes/cost overlays, not graph-topology edits (consistent with `docs/DATA_AND_SIMULATION.md` §4).

**[Research recommendation]** Do **not** make an undirected `Graph`/`MultiGraph` the canonical routing graph, because FloodRoute routing must respect one-way streets, access directionality and directed travel-time costs. A `DiGraph` may be derived only as a deterministic, documented export for a specific algorithm/test if the project explicitly accepts loss of parallel-edge identity; it is not the default canonical model.

### Alternatives comparison

| Option | Description | Strengths | Risks / limits | R-04 position |
|---|---|---|---|---|
| `nx.DiGraph` | Directed, no parallel edges per `(u,v)`. | Simple; no key management; many examples. | Drops/overwrites parallel edges; loses OSM way identity when two directed segments share endpoints; awkward for one-way + parallel service/bridge cases; requires lossy collapse rule. | **Not recommended** as canonical. Acceptable only as a derived view with deterministic collapse rule. |
| `nx.MultiDiGraph` | Directed, parallel edges keyed by `k`. | Preserves direction and parallel segments; matches OSM/OSMnx model; supports per-edge attributes/geometry/ids; safe for one-way and bidirectional representation. | Slightly more complex key handling; route reconstruction must carry edge keys; algorithms must specify tie-breaking over keys. | **Recommended** canonical structure. |
| `nx.MultiGraph` / undirected | Undirected edges. | Simple for symmetric walking networks. | Cannot represent one-way or asymmetric travel rules/costs directly; unsafe for driveable emergency routing. | **Reject** for FloodRoute driveable routing. |
| Non-NetworkX custom graph | Custom adjacency classes. | Could be minimal. | Breaks alignment with locked NetworkX/OSMnx stack; increases implementation/testing risk. | **Reject**. |

**[Verified evidence]** NetworkX documents `DiGraph` as directed edges with arbitrary data (no parallel keyed edges in the same way) and `MultiDiGraph` as a directed graph class that allows multiple edges between node pairs; NetworkX graph classes support node/edge attribute dicts. OSMnx 2.2.0 graph construction returns a `networkx.MultiDiGraph` and models travel direction/one-way streets. [NX-DI] [NX-MD] [OSMNX-GRAPH] [OSMNX-START]

**[Verified evidence / project context]** `docs/DATA_AND_SIMULATION.md` §4 already states "directed multigraph" and `docs/ARCHITECTURE.md` §10 selects NetworkX; R-04 reconciles this by making the choice explicit, adding parallel-edge/tie-break rules, and flagging that the current "nearest graph nodes" wording is a snapping-policy detail to be approved (see §9). [DATA] [ARCH]

### Research Question 1 answer

**Q1. Should the project use a directed NetworkX graph or a directed multigraph?**  
**[Research recommendation]** Use a directed NetworkX **`MultiDiGraph`**. It is consistent with OSM one-way semantics, OSMnx 2.2.0 output, and FloodRoute's need for reproducible edge-level attributes. A plain `DiGraph` is acceptable only as a derived deterministic view, not the canonical stored graph.

---

## 2. Node and edge representation

### 2.1 Nodes

**[Research recommendation]** Node identity is the OSM node ID (integer) as the NetworkX node key. Node attributes:

| Attribute | Type / unit | Required | Rule |
|---|---|---:|---|
| `osmid` / node key | int | yes | Stable OSM node identifier from the approved local extract. |
| `y` | float, decimal degrees | yes | WGS84 latitude (EPSG:4326) for storage/interchange. |
| `x` | float, decimal degrees | yes | WGS84 longitude (EPSG:4326) for storage/interchange. |
| `x_proj` / `y_proj` | float, metres | conditional | Projected coordinates in the approved metric CRS (see §8); may be computed on load rather than persisted redundantly. |
| `street_count` | int | optional | OSMnx-derived degree/connectivity aid; not authoritative at extract boundary. |
| `elevation_m` | float, metres | no (future) | Only if a DEM is later approved; not acquired/used by R-04. |

**[Verified evidence]** OSM node coordinates are latitude/longitude on WGS84; OSMnx stores graph nodes with `x`/`y` coordinates and can project graphs to metric CRS. OSMnx warns that node street-count attributes can undercount at extract boundaries. [OSM-WGS84] [OSMNX-GRAPH] [OSMNX-PBF]

### 2.2 Edges

**[Research recommendation]** Edge identity is `(u, v, k)` where `u`=source node, `v`=target node, `k`=MultiDiGraph key. Edge attributes:

| Attribute | Type / unit | Required | Rule |
|---|---|---:|---|
| `u`, `v`, `key` | int | yes | Directed endpoint IDs and MultiDiGraph key. |
| `osmid` | int or list[int] | yes | Source OSM way ID(s); list when simplified/merged. |
| `highway` | str or list[str] | yes | OSM highway class used for inclusion/speed defaults. |
| `oneway_raw` / direction fields | str/bool fields | yes | Raw `oneway` plus normalised direction decision (`direction_rule`, `forward_allowed`, `reverse_allowed`) per §4. |
| `length_m` | float, metres | yes | Authoritative physical edge length in metres; must be finite and > 0. Primary: complete projected merged edge geometry in EPSG:32630. Fallback (only when complete merged geometry unavailable): aggregated original unsimplified segment lengths with provenance. Never endpoint straight-line chord for curved/simplified edges (see §6.2). |
| `length_source` | enum | yes | `projected_merged_geometry` (primary) or `aggregated_original_unsimplified_segments` (fallback only when complete merged geometry unavailable); records which hierarchy method produced `length_m`. |
| `maxspeed_raw` | str/number/null | optional | Raw OSM `maxspeed` tag as stored (legal/posted speed-limit tag; not operating speed). |
| `legal_maxspeed_mps` | float, m/s | conditional | Parsed legal/posted speed limit in m/s when `maxspeed_raw` is reliably parseable; otherwise null. Never treated as measured operating speed. |
| `speed_mps` | float, m/s | yes (after costing) | **Modelled operating speed** used in travel-time calculation; source recorded. Not a measured traffic speed. |
| `speed_kph` | float, km/h | optional | Human-readable companion value for `speed_mps` (modelled operating speed); not used in formula. |
| `travel_time_s` | float, seconds | yes (after costing) | `length_m / speed_mps` using the modelled operating speed. |
| `speed_source` | enum | yes | E.g. `class_operating_default`, `approved_profile_default`, `capped_by_legal_maxspeed` (only if explicitly approved), `fallback_default`, `rejected` etc. Do not use `osm_maxspeed` to imply the legal limit is the operating speed. |
| `access` / mode tags | str/null | conditional | Preserve relevant access/vehicle restrictions used by filter. |
| `geometry` | LineString (WGS84) | recommended | Original linestring when available; simplifies snapping/plotting. |
| `name` / `ref` | str/null | optional | Debug/reporting only; not routing-critical. |
| `bridge`/`tunnel`/`service` | str/null | optional | Retained when present for audit/filtering. |
| `source_extract` | str | recommended | Provenance ID/hash from R-03 manifest. |

**[Verified evidence]** OSMnx stores edge geometries and length attributes (metres) and can convert graphs to/from GeoDataFrames. OSMnx `distance.add_edge_lengths` computes great-circle distance between edge endpoint coordinates for unsimplified edges and explicitly warns that it calculates straight-line distances which ignore curvilinear geometry after simplification; it is intended for unsimplified graphs. [OSMNX-DIST] [OSMNX-CONVERT]

**[Research recommendation]** For FloodRoute, `length_m` must represent physical traversable edge length, not endpoint chord distance. Primary: compute `length_m` from the complete projected merged edge geometry in EPSG:32630. Fallback (only when complete merged geometry is unavailable): aggregate original unsimplified segment lengths, preserving provenance and recording `length_source`. If neither reliable source exists, quarantine/reject per §10. For simplified/merged edges, preserve the complete merged geometry so the primary method applies; do not replace a curved simplified edge with endpoint-to-endpoint straight-line distance. If required geometry/source lengths are missing or unrecoverable, the edge is invalid under the length rule and must be reported.

### 2.3 Example node/edge dictionaries (illustrative)

```python
# Illustrative only - not from an OSM extract.
node = {
    "osmid": 1001,
    "y": 5.600123,      # WGS84 lat, degrees
    "x": -0.210456,     # WGS84 lon, degrees
    "street_count": 3,
}

edge = {
    "u": 1001,
    "v": 1002,
    "key": 0,
    "osmid": 50004567,
    "highway": "residential",
    "oneway_raw": "no",
    "direction_rule": "two_way_default",
    "forward_allowed": True,
    "reverse_allowed": True,
    "length_m": 150.0,
    "length_source": "projected_merged_geometry",  # primary; fallback only if complete merged geometry unavailable
    "maxspeed_raw": "50",            # raw OSM legal/posted speed-limit tag (if present)
    "legal_maxspeed_mps": 13.8889,   # parsed legal limit only; NOT measured operating speed
    "speed_mps": 8.3333333333,       # modelled operating speed - illustrative, NOT approved
    "speed_source": "class_operating_default",  # approved synthetic class operating-speed table (pending approval)
    "travel_time_s": 18.0,
    "geometry": "LINESTRING (-0.210456 5.600123, -0.209900 5.600900)", # WGS84
    "access": None,
    "source_extract": "sha256:<approved-extract-hash>",
}
```

**[Assumption]** The 50 km/h legal-limit parse and 30 km/h modelled operating-speed values are illustrative only. No real Accra legal-speed coverage, operating speed, road-class default, or measured edge length is claimed. A legal maxspeed is not used as measured/actual operating speed.

### Research Question 2 answer

**Q2. How should one-way roads and reverse-direction travel be represented?**  
**[Research recommendation]** Represent travel direction as directed edges in a `MultiDiGraph`: one-way roads get only the permitted direction edge(s); bidirectional roads get two directed edges (one per direction) unless a higher-fidelity per-lane model is later approved. Reverse travel is represented only when source tags/access rules permit it (see §4). Never encode forbidden reverse travel as a routable edge.

---

## 3. Required edge attributes

The minimum required edge attributes for Issue #4 implementation and B0/B1/P1/P2 routing are:

| Group | Attributes | Why required |
|---|---|---|
| Identity/provenance | `u,v,key,osmid,source_extract` | Stable route reconstruction, audit, reproducibility. |
| Topology/direction | `oneway`, `highway`, access tags used | Enforces legal direction and inclusion. |
| Distance objective | `length_m` | B0/B1 distance mode, snapping distance, sanity checks. |
| Time objective | `maxspeed_raw`, `legal_maxspeed_mps`, `speed_mps`, `speed_source`, `travel_time_s` | Separates posted/legal speed limit from modelled operating speed; supports auditable travel-time calculation. |
| Geometry/CRS | `geometry` (or endpoint coords), graph CRS metadata | Projection, snapping, plotting, 3D reference. |
| Validation flags | `is_valid`, `validation_notes` (or separate report) | Makes invalid/assumed values auditable; no silent repair. |

**[Research recommendation]** Keep edge costs numeric and unit-explicit. Do not mix metres and seconds in one unnamed `weight` field. Use `length_m` for distance objective and `travel_time_s` for travel-time objective; record the active objective in run config.

**[Verified evidence]** FloodRoute docs require edge length in metres, assumed speed, travel time `length/speed` seconds, and CRS/projection metadata. [DATA]

### Research Question 3/4 partial link

This section answers the "what attributes are required" part; road-class rules and length semantics are detailed in §§5–6.

---

## 4. Directionality rules

### 4.1 Deterministic precedence and encoding

**[Research recommendation]** Evaluate direction in this precedence order for the vehicle-routing MVP:

1. **Explicit `oneway` tag (highest precedence).** If present, normalise and apply it before any implied convention.
2. **Documented implied one-way convention** only where explicitly supported: `junction=roundabout` and `highway=motorway` / `motorway_link` (motorway links are directional ramps; motorway convention is applied conservatively only to these motorway-class ways, not to unrelated classes).
3. **Default for ordinary roads.** If no explicit `oneway` and no applicable implied convention, treat the way as two-way for the allowed mode (`u->v` and `v->u`), subject to access rules.
4. **Unsupported/ambiguous values.** Do not guess. Apply conservative deterministic handling (see table) and record a validation warning/quarantine decision.

Raw tags (`oneway`, `junction`, `highway`, access tags) must be preserved for audit; the normalised direction decision must be stored separately (e.g. `direction_rule`, `direction_source`, `forward_allowed`, `reverse_allowed`).

| OSM condition | Proposed graph encoding | Notes |
|---|---|---|
| `oneway=yes` / `true` / `1` | Emit forward edge(s) in stored OSM way-node order only (`n[i] -> n[i+1]`); do **not** emit reverse edge. | **[Verified evidence]** OSM `oneway=yes` means travel in way direction. [OSM-ONEWAY] |
| `oneway=-1` / `reverse` | Emit reverse edge(s) opposite to stored OSM way-node order only (`n[i+1] -> n[i]`); do **not** emit forward edge. This reverses stored node order exactly. | **[Verified evidence]** OSM allows `-1`/reverse for direction opposite to node order. [OSM-ONEWAY] |
| `oneway=no` / `false` / `0` | Emit both directions (`n[i] -> n[i+1]` and `n[i+1] -> n[i]`) when mode/access permits, even if a roundabout/motorway implication would otherwise apply. | Explicit override takes precedence. [OSM-ONEWAY] |
| `oneway` absent + `junction=roundabout` | Treat as one-way in stored OSM way-node order unless explicit `oneway` overrides. | **[Verified evidence]** OSM roundabouts are mapped as one-way by convention; do not generalise to non-roundabout roads. [OSM-ONEWAY] |
| `oneway` absent + `highway=motorway` or `motorway_link` | Treat as one-way in stored OSM way-node order unless explicit `oneway` overrides. | Conservative, motorway-class only; no generalisation to primary/residential/etc. [OSM-ONEWAY] [OSM-HWY] |
| `oneway` absent + ordinary two-way road class | Emit both directions when mode/access permits. | Default case. |
| Unsupported/conditional/unknown value (e.g. `alternating`, `reversible`, unknown token, unresolved `*:conditional`) | **Conservative deterministic policy:** do not guess travel direction; mark edge/way as `direction_unresolved`, exclude from routable graph build (quarantinable edge error) and report for review. | OSM documents conditional/complex cases; MVP loader must not invent semantics. [OSM-ONEWAY] |

### 4.2 Directionality policy

**[Research recommendation]**
1. Use OSMnx/OSM way node order and OSM tags as the source of travel direction.
2. Normalise direction into explicit fields (`oneway_raw`, `direction_rule`, `forward_allowed`, `reverse_allowed`) during load; store raw tag(s) for audit.
3. Never silently reverse a one-way road to "fix" connectivity.
4. Never create a forbidden reverse edge. Reverse travel is represented only by an actual permitted directed edge.
5. If a one-way/roundabout/motorway rule creates an isolated or contradictory subgraph, report it in validation; do not auto-repair topology.
6. For B0/B1/P1/P2, graph traversal uses directed edges only.

**[Verified evidence]** OSMnx `bidirectional_network_types` defaults to walk; drive networks are not treated as fully bidirectional by default. OSMnx graph construction preserves direction/one-way handling and uses stored OSM way topology. [OSMNX-PBF] [OSMNX-START]

### Research Question 4 answer

**Q4. How should road length be represented?**  
**[Research recommendation]** Represent physical edge length as `length_m` in **metres** (float). Primary: compute from the complete projected merged edge geometry in EPSG:32630. Fallback only when complete merged geometry is unavailable: aggregate original unsimplified segment lengths, preserving provenance and recording `length_source`. If neither reliable source exists, quarantine/reject per §10. Never use endpoint straight-line chord distance as physical length for curved/simplified edges (see §6.2). Validate as finite and `> 0`. Store `travel_time_s` separately.

---

## 5. Road inclusion/exclusion rules

### 5.1 Proposed inclusion policy (driveable emergency-road baseline)

**[Research recommendation]** For the FloodRoute MVP routing graph, include OSM `highway` classes that are generally driveable/publicly routable by motor vehicle, subject to access tags:

| Class | Proposed default | Rationale / caution |
|---|---|---|
| `motorway`, `trunk`, `primary`, `secondary`, `tertiary`, `unclassified`, `residential` | Include | Core driveable network classes. [OSM-HWY] |
| `motorway_link` ... `tertiary_link` | Include | Connectors/ramps; needed for continuity. [OSM-HWY] |
| `living_street` | Include with caution | Low-speed driveable street; speed assumption must be conservative. [OSM-HWY] |
| `service` | **Conditional / configurable (approval required)** | May be needed for facility access/last-metre connectivity, but may include parking/driveways/private access; include only under an approved access/connectivity policy and explicit configuration. [OSM-HWY] |
| `road` / `track` | Exclude by default; allow only by explicit reviewed exception | `road` is unknown classification; `track` may be unsuitable for emergency vehicles. [OSM-HWY] |
| `pedestrian`, `footway`, `path`, `steps`, `cycleway`, `bridleway`, `corridor`, `busway` (unless explicitly allowed) | Exclude | Not suitable for ordinary vehicle routing baseline. [OSM-HWY] |
| `construction`, `proposed` | Exclude | Not reliably traversable existing roads. [OSM-HWY] |

### 5.2 Access-tag precedence (deterministic)

**[Research recommendation]** Evaluate access for the approved routing profile. The actual mode-specific tag depends on the approved vehicle profile (ordinary motorcar, service vehicle, emergency vehicle, etc.); do not assume a profile that has not been approved.

**Ordinary motorcar profile (MVP baseline, no emergency exception):** evaluate applicable tags from most specific to most general:

1. **`motorcar`** (most specific vehicle subtype).
2. **`motor_vehicle`**.
3. **`vehicle`**.
4. **`access`** (general access).
5. **Approved network default** (highway-class/access default from the approved filter/profile).

The first explicitly supported applicable tag in this order determines the access decision for that mode. More-specific tags override more-general tags when their value is explicitly supported. Missing tags fall through to the next less-specific level, then to the approved network default.

**Emergency-specific access (separate, not MVP):** emergency access tags (e.g. `emergency`, mode-specific emergency tags) are a separate profile concern. No emergency-access exception is permitted in the MVP unless explicitly approved by group decision. If an emergency profile is later approved, its tag precedence must be documented as a profile-specific rule and must still not silently allow roads that are private/restricted without an explicit approved exception.

| Case | Deterministic handling |
|---|---|
| Explicit denial (`no`, `private`, or equivalent restricted value) on the applicable tag | Exclude for that mode. Do not silently allow private/restricted roads. Do not assume an emergency vehicle may use a private/restricted road. |
| Explicit permit (`yes`, `permissive`, `designated` as applicable) on the applicable tag | Allow only if highway class is otherwise included and no higher-specific applicable denial applies. |
| Conflicting explicit values at same specificity / unsupported conditional restriction (`*:conditional`) / unresolved country-specific legal exception | **Conservative default:** exclude from routable graph for that mode, mark `access_unresolved=true`, and report/quarantine per validation policy. No guess. |
| Missing tags | Fall back to next less-specific tag, then approved network/class default. |

Keep the filter deterministic and versioned in config. Record the selected network preset/rule set in the graph manifest (e.g., "driveable_mvp_v0_motorcar, service roads excluded unless approved access/connectivity rule, track excluded, emergency exceptions not assumed").

**[Verified evidence]** OSM access tagging is mode-specific and context-dependent; OSM highway values classify road type but do not alone prove legal routability in every case. OSMnx PBF loading supports network presets (`drive`, `drive_service`, `all`, etc.) and warns that PBF preset filtering uses default private-rule handling when `default_access` is customised. [OSM-ACCESS] [OSM-HWY] [OSMNX-PBF]

### 5.3 Research Question 3 answer

**Q3. Which road classes should be included or excluded?**  
**[Research recommendation]** Include driveable `motorway`-to-`residential` classes and links; treat `service` roads as conditional/configurable only under an approved access/connectivity policy (not universally included); exclude non-vehicle classes (`footway/path/steps/cycleway/pedestrian/...`), `construction/proposed`, and by default `road/track` unless reviewed. Final class list requires group approval before Issue #4.

---

## 6. Travel-time formula and units

### 6.1 Formula

**[Research recommendation]** Use SI units end-to-end:

- `length_m` = authoritative physical edge length in metres (`m`)
- `speed_mps` = **modelled operating speed** in metres per second (`m/s`) (not a legal limit and not a measured traffic speed)
- `travel_time_s` = travel time in seconds (`s`)

```text
speed_mps = speed_kph * 1000 / 3600
travel_time_s = length_m / speed_mps
```

`maxspeed`/`legal_maxspeed_mps` may be stored as a legal/posted reference, but it is not automatically substituted for `speed_mps`.

For the distance objective (if selected by B0/B1):

```text
distance_cost_m = length_m
```

For the travel-time objective (preferred for comparability in `docs/ALGORITHMS.md` §12, still not approved):

```text
time_cost_s = travel_time_s
```

### 6.2 Authoritative physical length method (deterministic)

**[Research recommendation]** Distinguish these length concepts:

| Concept | Use |
|---|---|
| Original unsimplified OSM segment length | Source segment length before simplification/merge; preserved for provenance and for the approved fallback only. |
| Simplified/merged edge geometry | The retained complete LineString for a merged/simplified edge; must represent the full traversable path, not just endpoints. |
| Projected merged-geometry length | Length of the complete projected merged edge LineString in EPSG:32630 (metres). **Primary authoritative `length_m`**. |
| Endpoint straight-line distance | Chord between endpoints only; **never** authoritative physical length for curved/simplified roads (sanity-check only, if used). |

Authoritative hierarchy (unambiguous):
1. **Primary (default):** compute `length_m` from the complete projected merged edge geometry in EPSG:32630 (full LineString geometric length in metres). Record `length_source=projected_merged_geometry`.
2. **Fallback (only when complete merged geometry is unavailable):** aggregate original unsimplified segment lengths to produce `length_m`. This fallback is permitted only when the merged geometry is missing/unavailable but original unsimplified segment lengths are complete and recoverable; preserve provenance (source segment ids/lengths/rule version) and record `length_source=aggregated_original_unsimplified_segments`.
3. **If neither reliable source exists:** do not guess. Quarantine/reject the edge according to the approved validation policy (§10) and report the reason.
4. **Never** use endpoint straight-line chord distance as physical length for curved/simplified edges. It may be used only as an optional validation sanity check, never stored as `length_m`.

Additional rules:
- When simplification merges consecutive segments, preserve the complete merged geometry so the primary method can be applied. The fallback is not a shortcut for available geometry.
- If both primary and fallback values are available, they may be cross-checked; the primary method remains authoritative.
- `length_m` must be finite and strictly `> 0`.

### 6.3 Worked calculation (illustrative)

**[Assumption / illustrative example]** A residential edge has `length_m = 150.0` and an assumed class operating speed of `30 km/h` (synthetic assumption, not measured and not derived from legal maxspeed):

```text
speed_mps = 30 * 1000 / 3600 = 8.333...
travel_time_s = 150.0 / 8.333... = 18.0 seconds
```

Another example: `length_m = 84 m`, assumed modelled operating speed `50 km/h` (`13.888... m/s`) gives `84 / 13.888... = 6.048 s`.

**Unit check:** `m / (m/s) = s`.

### 6.4 Consistency rule

**[Research recommendation]** B0/B1/P1/P2 must not compare mixed units. If B0/B1 use distance, they use `length_m`. If they use travel time, they use `travel_time_s` and the A* heuristic must use the same time units (`h(n)=distance_to_goal_m / v_max_mps`, as in `docs/ALGORITHMS.md` §2). The B0/B1 objective choice remains an unresolved decision (see §13).

**[Verified evidence]** Project docs define travel time as `length / speed`, in seconds, and define `h(n)=haversine(n,goal)/v_max`. [ALGO] [DATA]

### Research Question 5 answer

**Q5. How should travel time be calculated?**  
`travel_time_s = length_m / speed_mps`, where `speed_mps` is the modelled operating speed selected by an approved deterministic policy. Legal/posted `maxspeed` may be recorded as reference/constraint input but is not automatically the operating speed. This is deterministic, unit-consistent, and compatible with the existing FloodRoute A* heuristic.

---

## 7. Missing-speed policy

### 7.1 Legal speed limit vs modelled operating speed

**[Verified evidence]** OSM `maxspeed` is the posted/legal speed limit tag (or an explicitly tagged speed-limit value) and may be missing, unit-specific, or special-valued; it is not a measured traffic-speed dataset. [OSM-MAXSPEED]

**[Research recommendation]** FloodRoute must separate these concepts:
- `maxspeed_raw` / `legal_maxspeed_mps`: posted/legal limit reference (when available and parseable).
- `speed_mps`: **modelled operating speed** used for `travel_time_s` (synthetic assumption/profile, not measured).
- `speed_source`: where the modelled operating speed came from.

Do not automatically use a legal `maxspeed` as `speed_mps`. Do not label a parsed `maxspeed` as observed/measured/actual operating speed.

### 7.2 Deterministic speed-source precedence (proposed)

**[Research recommendation]** Resolve **modelled operating speed** (`speed_mps`) in this order:

1. **Approved synthetic road-class operating-speed table/profile** (Issue #5 / group decision) keyed by `highway` class and context needed by the approved model. This is the proposed baseline for travel-time estimation.
2. **Approved conservative fallback operating-speed value/profile** only when the class is unknown/missing but the edge is intentionally retained; mark `speed_source=fallback_default` and emit a validation warning.
3. **Reject/fail edge (or mark unusable for time objective)** if no defensible approved operating-speed assumption exists.

Separately parse and retain `maxspeed_raw` / `legal_maxspeed_mps` when available as legal-limit evidence/reference.

**Optional cap rule (NOT approved):** If the group later approves it, a modelled operating speed may be capped at `legal_maxspeed_mps` (or another approved relation) as an explicit assumption. This must not be applied silently, must be recorded (e.g. `speed_source=capped_by_legal_maxspeed`), and must state the assumption that the cap is a policy constraint, not an observed speed. Emergency-vehicle speed assumptions must remain separate and must not assume legal limits may be exceeded.

No value is silently invented as a measured local speed.

### 7.3 Invalid/implausible speed handling

**[Research recommendation]** Treat as invalid and do not use directly:
- missing/unparseable `maxspeed` where parsing is attempted (`""`, unknown token not mapped by an explicit rule);
- zero or negative speeds (legal-limit parse or operating-speed candidate);
- operating-speed values above an approved hard cap (cap value requires approval);
- operating-speed values below an approved minimum plausibility floor when clearly erroneous;
- contradictory multi-value tags that cannot be deterministically parsed.

Policy:
- record raw value (`maxspeed_raw`), parse status, and reason;
- keep `legal_maxspeed_mps` null when parsing is unreliable/unsupported;
- select modelled operating speed from approved operating-speed defaults/profile or reject per approved rule;
- never coerce invalid values into a guessed "reasonable" number without logging.

**[Verified evidence]** OSM `maxspeed` values may use `km/h` (default on many roads), `mph`, or special values such as `walk`; parsing must handle unit/tag conventions explicitly. [OSM-MAXSPEED]

### 7.4 Missing-speed default table status

**[Unresolved issue]** No road-class operating-speed table is approved in the repo. `docs/DATA_AND_SIMULATION.md` §12 and `docs/ALGORITHMS.md` §12 list assumed speeds as unresolved; R-04 provides the policy/units/field separation, not approved numeric defaults, caps, or legal-limit combination rules.

### Research Questions 6 and 7 answer

**Q6. How should missing speed information be handled?** Use a deterministic modelled-operating-speed policy: approved synthetic road-class operating-speed table/profile -> approved conservative fallback (if explicitly allowed) -> reject/fail when no defensible assumption exists. Parse/retain `maxspeed` separately as legal/posted reference when available; do not auto-substitute it as operating speed. Always record `speed_source`.

**Q7. How should invalid or implausible speed values be handled?** Flag as invalid, do not use raw/invalid value, keep parse status, and apply deterministic fallback/rejection per approved rule. No silent coercion. Invalid/unparseable `maxspeed` must not be converted into a guessed operating speed.

---

## 8. CRS recommendations

### 8.1 Recommendation

**[Research recommendation]** Use a dual-CRS policy:

| Operation | CRS | Why |
|---|---|---|
| Source storage / interchange | **EPSG:4326 (WGS 84 lon/lat)** | Matches OSM coordinates and GeoJSON/OSMnx default storage. |
| Distance, length checks, snapping, buffering, geometric nearest-edge calculations | **EPSG:32630 (WGS 84 / UTM zone 30N)** | Metric CRS in metres covering the Accra/Ghana longitude band (6°W–0°W); proposed for metric calculations in the Alajo/Accra study area, not as a universal projection for all Ghana use cases. |
| Long geodesic reference checks (optional) | WGS84 geodesic (haversine/pyproj.Geod) | Useful for sanity checks; not the primary projected snapping CRS. |

**[Verified evidence]** EPSG:32630 (WGS 84 / UTM zone 30N) is a projected CRS with metre units; its area of use includes Ghana and the 6°W–0°W northern-hemisphere zone. OSM coordinates are WGS84 latitude/longitude. OSMnx supports projected graphs and nearest-node/edge operations in projected graphs for accurate results. [EPSG-32630] [OSM-WGS84] [OSMNX-DIST] [OSMNX-CONVERT]

### 8.2 CRS rules

**[Research recommendation]**
- Persist the graph CRS metadata (`graph.graph["crs"]`) and the projection used for metric calculations.
- Do not compute metric lengths/snapping thresholds in raw degrees.
- Project inputs (incident/unit points) from EPSG:4326 to EPSG:32630 before Euclidean nearest-node/edge search.
- If a projected CRS is changed, record it in manifest and re-run validation.

### Research Question 8 answer

**Q8. Which coordinate reference systems are required?** EPSG:4326 for source coordinates/storage; EPSG:32630 for metre-based length/snapping/buffering in the Alajo/Accra study area (proposed, not universal for all Ghana); optional WGS84 geodesic checks for diagnostics.

---

## 9. Snapping policy and threshold justification

### 9.1 Recommendation

**[Research recommendation]** Default to **nearest-node snapping** for FloodRoute MVP routing, with an optional **nearest-edge snapping** mode documented for future point-on-edge routing. This keeps implementation aligned with current docs (`docs/DATA_AND_SIMULATION.md` §4, `docs/PROJECT_SPECIFICATION.md` §4/FR-02) while making the trade-off explicit.

| Option | Use | Pros | Cons | R-04 position |
|---|---|---|---|---|
| Nearest node | Snap incident/unit point to nearest routable node. | Simple; compatible with node-based Dijkstra/A*; deterministic; matches existing docs. | Can misplace point to intersection/end of segment; may add small detour. | **Default for MVP (proposed).** |
| Nearest edge/point-on-edge | Snap to nearest point on edge geometry, then insert/split virtual node or start at edge offset. | Better geometric fidelity; useful for mid-block incidents. | Requires edge splitting/virtual-node policy, key/ID management, and route reconstruction rules. | **Future/optional**; not default until approved and tested. |

### 9.2 Deterministic snapping procedure (proposed)

**MVP default (nearest-node):**
1. Validate input point is in EPSG:4326/WGS84 and within expected study-area bounds (or reject as invalid input).
2. Project graph nodes and point to EPSG:32630.
3. Compute nearest routable node candidate(s) using Euclidean distance in metres.
4. Apply maximum snapping distance `D_max_m` (parameter; unresolved; no numeric default).
5. If no candidate within `D_max_m`, return `UNSNAPPABLE` and trigger abstention/referral (no arbitrary snap).
6. Tie-break deterministically: smallest `distance_m`; then smallest node id; then stable lexical source id if present.
7. Log original coordinates, CRS, selected node id, `distance_m`, `D_max_m`, and rule version.

**Optional higher-fidelity alternative (nearest-edge, not MVP default):**
1. Project edge geometries and point to EPSG:32630.
2. Compute nearest point on routable edge geometries in metres.
3. Apply `D_max_m`; if none within threshold return `UNSNAPPABLE`.
4. Tie-break deterministically: smallest `distance_m`; then smallest edge id `(u,v,k)` in lexical tuple order; then smallest `offset_m` from edge start (metres); then stable source id.
5. Return candidate as `(u,v,k,offset_m,distance_m)` and log rule version. Point-on-edge use requires an approved virtual-node/edge-split policy before routing.

**Precision rule (one rule):** compute in floating-point metres but compare/store `distance_m` and `offset_m` rounded to 0.001 m (1 mm) for deterministic tie-breaking/logging.

**[Verified evidence]** OSMnx provides `nearest_nodes` and `nearest_edges` with projected CRS guidance: nearest-node uses k-d tree for projected graphs / ball tree for unprojected; nearest-edge uses an R-tree and Euclidean distance and is most accurate with projected graph and projected points. [OSMNX-DIST]

### 9.3 Threshold justification

**[Research recommendation]** `D_max_m` must be a **configurable validation parameter**, not a hard-coded guessed constant. Justification basis:
- must be small enough to avoid snapping an incident to an unrelated road;
- must be large enough to tolerate minor GPS/coordinate digitisation error and road-segment offset;
- must be selected on the approved Alajo-core extract by measuring snap-distance distributions and unsnappable-case rates in development scenarios.

**[Unresolved issue]** No numeric `D_max_m` is approved. `docs/PROJECT_SPECIFICATION.md` §12 and `docs/ALGORITHMS.md` §10 list snap distance as unresolved/tuned on dev set. R-04 does **not** invent a default threshold.

### 9.4 Unsnappable handling

**[Research recommendation]** If unsnappable (outside `D_max_m`, invalid coordinates, CRS mismatch, no routable candidate, or required entity cannot be attached under approved policy): do not snap; return a structured result with `status="UNSNAPPABLE"`, reason code (e.g. `outside_snap_threshold`, `invalid_coordinates`, `crs_mismatch`, `no_routable_candidate`), original coordinates, nearest-candidate distance if computed, and `D_max_m`/rule version. This triggers abstention/referral per `docs/ALGORITHMS.md` §8. Do not invent or apply a numeric `D_max_m`.

### Research Questions 9 and 10 answer

**Q9. How should incident and unit coordinates be snapped to graph nodes or edges?** Default to nearest-node in projected EPSG:32630 for MVP (distance to selected node). Nearest-edge is optional higher-fidelity mode requiring virtual-node/edge-split rules and edge id `(u,v,k)`. Both require deterministic tie-breaks, 0.001 m comparison precision, and logging.

**Q10. What snapping-distance limit is defensible?** A parameterised `D_max_m` selected after approved extract validation; no fixed value is defensible before evidence. Unsnappable outcomes return structured reason codes (no numeric default). Any candidate must be justified by snap-distance/error analysis and unsnappable-rate review.

---

## 10. Invalid/disconnected graph handling

### 10.1 Explicit failure categories

**[Research recommendation]** Classify every validation issue into one of three categories. No silent repair, no silent prune.

| Category | Meaning | Validation outcome/status | Routing permitted? | How recorded | Build outcome |
|---|---|---|---|---|---|
| **Fatal graph-build error** | Graph-wide condition invalidates the dataset/build. | `FAIL` | No. | Error record in validation report/manifest with reason, affected scope, and input identifiers. | Reject build; do not produce a routable graph artifact. |
| **Quarantinable edge error** | Edge-level condition makes one edge unusable, but graph can be built only under a documented auditable exclusion policy. | `PASS_WITH_QUARANTINE` or `FAIL` depending on approved policy; never silent. | Only if approved exclusion policy allows and affected edge is not required for connectivity to required facilities/units/incidents. | Quarantine record: edge id `(u,v,k)`, osmid(s), reason code, raw values, rule version. Connectivity/component impact reported before/after exclusion. | Return graph only with explicit warning/quarantine report; reject if policy disallows quarantine or required connectivity is broken. |
| **Warning** | Non-fatal anomaly; processing continues. | `PASS_WITH_WARNINGS` | Yes (if no fatal/quarantine rejection). | Warning record with reason, affected ids/counts. | Continue; include warning in manifest. |

| Issue | Category | Handling |
|---|---|---|
| CRS missing/mismatched | Fatal graph-build error | Stop before metric calculations/snapping; report CRS values. |
| Missing required source/provenance metadata | Fatal graph-build error | Reject build; cannot certify reproducibility. |
| Missing/invalid node coordinates | Fatal graph-build error if pervasive; otherwise Quarantinable edge error for affected edges only | Report affected nodes/edges; do not guess coordinates. |
| Non-finite or `length_m <= 0` | Quarantinable edge error (or Fatal if length method cannot be applied graph-wide) | Exclude affected edge only under approved rule; report reason and recompute connectivity impact. |
| Complete merged geometry unavailable and original unsimplified segment lengths unrecoverable (no reliable length source) | Quarantinable edge error | Do not substitute endpoint chord; exclude/report per §6.2 hierarchy. |
| Missing required `highway` or disallowed class | Warning (filtered by rule) / Quarantinable edge error if encountered post-filter | Exclude by deterministic filter; count by class/reason. |
| Missing/invalid speed after approved fallback policy | Quarantinable edge error for time objective (or Fatal if no approved policy) | Do not silently coerce; mark unusable for time routing and report. |
| Duplicate edge identity collision | Quarantinable edge error unless deterministic dedupe rule approved | Preserve MultiDiGraph key by default; if dedupe approved, log kept/removed edge. |
| Self-loop | Quarantinable edge error by default | Exclude unless explicitly justified; report. |
| Unsupported/ambiguous direction value | Quarantinable edge error | Do not guess; exclude/report. |
| Disconnected component | Warning + explicit component policy decision | Report all components; no silent drop. Retain-all or approved exclusion only. |
| Facility/responder-unit unsnappable or attached to invalid/missing node | Fatal graph-build error for required entities; Warning/quarantine only for explicitly optional entities | Report entity id, coordinates, nearest candidate distance, and reason. |

### 10.2 Disconnected components

**[Research recommendation]**
- Compute weakly connected components for directed graph diagnostics and strongly/weakly as needed for routing feasibility analysis.
- Always report component count, node/edge counts per component, and which component contains required facilities/responders/incidents when those are known.
- Default for MVP: report all components and retain all unless an approved exclusion policy is applied. If "largest weakly connected component" is approved, the build must record excluded components, confirm no required facility/responder/unit is outside the retained component, and mark the artifact as `PASS_WITH_QUARANTINE` (not a silent pass).
- Never drop a component silently.

**[Verified evidence]** OSMnx `graph_from_pbf`/graph builders can retain only the largest weakly connected component when `retain_all=False`; this is convenient but must be made explicit in FloodRoute's validation manifest because pruning affects reachability. [OSMNX-PBF]

### 10.3 Research Question 11 answer

**Q11. How should disconnected components and invalid edges be handled?** Use explicit categories (fatal graph-build error, quarantinable edge error, warning) with recorded status, routing permission, reason codes, connectivity impact, and build outcome. Never silently prune or repair. Required facilities/responders must attach to valid routable nodes; unattached required entities are fatal. Disconnected components are reported; any exclusion requires an approved, audited policy.

---

## 11. Graph validation checklist

**[Research recommendation]** Issue #4 should pass this checklist before a graph is used in routing tests/experiments:

- [ ] **Provenance:** source extract path/URL/date/hash recorded (R-03 manifest fields present).
- [ ] **CRS:** graph CRS is EPSG:4326; projected CRS used for metrics is recorded (EPSG:32630 proposed).
- [ ] **Schema:** required node/edge attributes present; types/units valid.
- [ ] **Geometry:** node coordinates finite and in expected bounds; edge geometries valid if present.
- [ ] **Lengths:** `length_m` finite and `> 0`. Primary: complete projected merged edge geometry in EPSG:32630 (`projected_merged_geometry`). Fallback only when complete merged geometry unavailable: aggregated original unsimplified segment lengths with provenance (`aggregated_original_unsimplified_segments`). If neither reliable source exists, quarantine/reject per policy. Never endpoint chord for curved/simplified edges. No zero/negative/NaN lengths.
- [ ] **Directionality:** oneway/access tags parsed deterministically; no forbidden reverse edge emitted.
- [ ] **Road classes:** only approved highway classes retained; excluded classes counted/reported.
- [ ] **Speeds:** `speed_mps > 0` (modelled operating speed), `speed_source` recorded; `maxspeed_raw`/`legal_maxspeed_mps` retained separately when present; no legal maxspeed auto-used as operating speed.
- [ ] **Travel time:** `travel_time_s = length_m / speed_mps` within floating tolerance (uses modelled operating speed only).
- [ ] **Duplicates/self-loops:** duplicates resolved by key/policy; self-loops excluded or justified.
- [ ] **Connectivity:** component counts/sizes reported; selected component policy recorded; no silent prune.
- [ ] **Facility/unit attachment:** required facilities and responder units snap/attach to valid routable graph nodes within approved snapping policy; unattached required entities reported (fatal for required set).
- [ ] **Snapping readiness:** nearest-node index buildable in projected CRS (MVP); unsnappable cases return structured refusal with reason/distance/rule version.
- [ ] **Determinism:** same input extract + config => same graph summary/hash (within documented ordering rules).
- [ ] **Isolation:** no runtime download/API call occurred; graph is static during runs.

**[Verified evidence]** OSMnx exposes `validate_graph` and graph-to-gdfs conversion utilities that can support structural checks; FloodRoute still needs domain-specific checks (units, speed policy, component policy, snapping). [OSMNX-CONVERT] [DATA] [TEST]

### Research Question 12 answer

**Q12. What graph-integrity checks are required?** The checklist above: provenance, CRS, schema, geometry, lengths, directionality, class filter, speed/travel-time validity, duplicates/self-loops, connectivity, snapping readiness, determinism, and offline isolation.

---

## 12. Example data structures

### 12.1 Graph metadata (illustrative)

```python
graph_attrs = {
    "name": "floodroute_alajo_core_candidate_v0",  # illustrative name only
    "crs": "EPSG:4326",
    "metric_crs": "EPSG:32630",
    "source_extract_sha256": "<sha256>",
    "extract_date": "YYYY-MM-DD",
    "boundary_id": "<approved R-01 boundary id>",
    "network_filter": "driveable_mvp_v0",
    "speed_policy_version": "r04-proposed-v0",
    "snap_max_m": "PARAMETER_UNAPPROVED",
    "component_policy": "report_all; retain_largest_weakly_connected=PROPOSED_NOT_APPROVED",
}
```

### 12.2 Edge table row (illustrative)

```python
edge_row = {
    "u": 1002, "v": 1003, "key": 0,
    "osmid": 50004568,
    "highway": "primary",
    "oneway_raw": "yes",
    "direction_rule": "explicit_oneway",
    "forward_allowed": True,
    "reverse_allowed": False,
    "length_m": 84.0,
    "length_source": "projected_merged_geometry",  # primary; fallback only if complete merged geometry unavailable
    "maxspeed_raw": "50",                 # legal/posted tag if present (illustrative)
    "legal_maxspeed_mps": 13.8888888889,   # parsed legal limit only; not operating speed
    "speed_mps": 11.1111111111,            # 40 km/h modelled operating speed (illustrative, NOT approved)
    "speed_source": "class_operating_default",
    "travel_time_s": 7.56,
    "geometry_wkt": "LINESTRING(-0.209900 5.600900, -0.209300 5.601300)",
    "is_valid": True,
    "validation_notes": ["legal_maxspeed_mps retained as reference; operating speed not auto-set from maxspeed"]
}
```

### 12.3 Validation report object (illustrative)

```python
validation_report = {
    "node_count": 4,
    "edge_count": 5,
    "invalid_edge_count": 0,
    "component_count": 2,
    "largest_weakly_component_nodes": 4,
    "excluded_components": [{"nodes": 2, "edges": 1, "reason": "disconnected"}],
    "unsnappable_inputs": [],
    "crs": "EPSG:4326",
    "metric_crs": "EPSG:32630",
    "status": "PASS_WITH_WARNINGS"
}
```

### 12.4 Worked mini-example (illustrative)

Small directed network (matches the figure):

| Edge | Direction | oneway | length_m | modelled operating speed (illustrative assumption) | travel_time_s |
|---|---|---:|---:|---:|---:|
| N1-N2 (A) | N1->N2 | no | 120 | 30 km/h = 8.333 m/s | 14.4 |
| N1-N2 (A rev) | N2->N1 | no | 120 | 30 km/h = 8.333 m/s | 14.4 |
| N2-N3 | N2->N3 | yes | 90 | 40 km/h = 11.111 m/s | 8.1 |
| N3-N4 k=0 | N3->N4 | no | 150 | 30 km/h = 8.333 m/s | 18.0 |
| N3-N4 k=1 | N3->N4 | no | 160 | 20 km/h = 5.556 m/s | 28.8 |
| N4-N1 | N4->N1 | no | 140 | 30 km/h = 8.333 m/s | 16.8 |
| N5-N6 | N5->N6 | no | 70 | 20 km/h = 5.556 m/s | 12.6 |

Interpretation:
- N2->N3 exists but N3->N2 does not (one-way).
- N3->N4 has two parallel directed edges (`k=0`, `k=1`); they remain independently available in the canonical MultiDiGraph for closure/hazard evaluation. An optional purpose-specific derived DiGraph export could deterministically keep `k=0` by the worked rule, but that is not the canonical routing graph.
- N5-N6 is disconnected from the main component and must be reported.

---

## 13. References

### Official / primary technical sources (verified 2026-12-27)

- [NX-DI] NetworkX Developers. *DiGraph — NetworkX 3.5 documentation*. https://networkx.org/documentation/stable/reference/classes/digraph.html (accessed 2026-12-27).
- [NX-MD] NetworkX Developers. *MultiDiGraph — NetworkX 3.5 documentation*. https://networkx.org/documentation/stable/reference/classes/multidigraph.html (accessed 2026-12-27).
- [OSMNX-DOC] Boeing, G. / OSMnx contributors. *OSMnx 2.2.0 User Reference*. https://osmnx.readthedocs.io/en/stable/user-reference.html (OSMnx 2.2.0 docs as displayed; stable alias URL, no distinct version-pinned Read the Docs URL verified; accessed 2026-12-27).
- [OSMNX-GRAPH] OSMnx contributors. *osmnx.graph module / graph_from_pbf (OSMnx 2.2.0)*. https://osmnx.readthedocs.io/en/stable/user-reference.html#module-osmnx.graph (2.2.0 docs shown via stable alias; no distinct version-pinned Read the Docs URL verified) and https://github.com/gboeing/osmnx/blob/v2.2.0/osmnx/graph.py (v2.2.0 source tag; accessed 2026-12-27).
- [OSMNX-DIST] OSMnx contributors. *osmnx.distance module (nearest_nodes, nearest_edges, add_edge_lengths) — OSMnx 2.2.0*. https://osmnx.readthedocs.io/en/stable/user-reference.html#module-osmnx.distance (2.2.0 docs shown via stable alias; no distinct version-pinned Read the Docs URL verified; accessed 2026-12-27).
- [OSMNX-CONVERT] OSMnx contributors. *osmnx.convert module (graph_to_gdfs, validate_graph) — OSMnx 2.2.0*. https://osmnx.readthedocs.io/en/stable/user-reference.html#module-osmnx.convert (2.2.0 docs shown via stable alias; no distinct version-pinned Read the Docs URL verified; accessed 2026-12-27).
- [OSMNX-PBF] OSMnx contributors. *graph_from_pbf (v2.2.0 source)*. https://github.com/gboeing/osmnx/blob/v2.2.0/osmnx/_osm_pbf.py (version-specific source tag; accessed 2026-12-27).
- [OSMNX-START] Boeing, G. / OSMnx contributors. *Getting Started — OSMnx 2.2.0*. https://osmnx.readthedocs.io/en/stable/getting-started.html (2.2.0 docs shown via stable alias; no distinct version-pinned Read the Docs URL verified; accessed 2026-12-27).
- [OSM-HWY] OpenStreetMap Wiki. *Key:highway*. https://wiki.openstreetmap.org/wiki/Key:highway (accessed 2026-12-27).
- [OSM-ACCESS] OpenStreetMap Wiki. *Key:access*. https://wiki.openstreetmap.org/wiki/Key:access (accessed 2026-12-27).
- [OSM-ONEWAY] OpenStreetMap Wiki. *Key:oneway*. https://wiki.openstreetmap.org/wiki/Key:oneway (accessed 2026-12-27).
- [OSM-MAXSPEED] OpenStreetMap Wiki. *Key:maxspeed*. https://wiki.openstreetmap.org/wiki/Key:maxspeed (accessed 2026-12-27).
- [OSM-PBF] OpenStreetMap Wiki. *PBF Format*. https://wiki.openstreetmap.org/wiki/PBF_Format (accessed 2026-12-27).
- [OSM-WGS84] OpenStreetMap Wiki. *Converting to WGS84 / coordinate reference information* and OSM node coordinate conventions. https://wiki.openstreetmap.org/wiki/Converting_to_WGS84 (accessed 2026-12-27).
- [EPSG-32630] EPSG.io / MapTiler (EPSG data). *EPSG:32630 — WGS 84 / UTM zone 30N*. https://epsg.io/32630 (accessed 2026-12-27). Area of use includes Ghana/Accra longitude band (6°W–0°W); used here as proposed metric CRS for the Alajo/Accra study area, not as a universal projection for all Ghana use cases.
- [PROJ] PROJ contributors. *PROJ coordinate transformation software / CRS operations documentation*. https://proj.org/en/stable/ (accessed 2026-12-27). Authoritative CRS/projection reference for projected/geodetic coordinate operations.
- [PYPROJ] Pyproj developers. *Transformer / CRS documentation*. https://pyproj4.github.io/pyproj/stable/api/transformer.html (accessed 2026-12-27, used for CRS transform recommendation context).
- [SHAPELY] Shapely developers. *Shapely manual (nearest_points / linear referencing)*. https://shapely.readthedocs.io/en/stable/manual.html (accessed 2026-12-27, nearest-edge geometric concept reference).

### Peer-reviewed / academic sources

- [BOEING-2025] Boeing, G. (2025). *Modeling and Analyzing Urban Networks and Amenities with OSMnx*. Geographical Analysis, 57(4), 567–577. https://doi.org/10.1111/gean.70009 (peer-reviewed; used in R-03 and relevant to OSM graph modelling).

### Project sources (repository, verified 2026-12-27)

- [SPEC] `docs/PROJECT_SPECIFICATION.md` — FR-02 snapping, abstention, unresolved snap distance/speeds. 
- [DATA] `docs/DATA_AND_SIMULATION.md` — §4 graph representation, §9.1 graph checks, §12 unresolved items.
- [ALGO] `docs/ALGORITHMS.md` — §2 cost/heuristic/units, §8 abstention, §10 sensitivity, §12 distance-vs-time unresolved.
- [ARCH] `docs/ARCHITECTURE.md` — Python 3.12+/OSMnx/NetworkX local offline stack.
- [TEST] `docs/TESTING_AND_EVALUATION.md` — fixtures, reproducibility, failure cases.
- [R01] `research/submissions/R-01_Study_Area_Alajo_Boundary_and_Simulation_Scope.md` — Alajo locality, provisional boundary rule, unresolved geometry.
- [R03] `research/submissions/R-03_Static_OSM_Data_Sources_Acquisition_and_Licensing.md` — local PBF/Osmium/OSMnx workflow, provenance, no runtime downloads.
- [REG] `FLOODROUTE_RESEARCH_DECISION_REGISTER.md` — DR-04 pending; R-01/R-02/R-03 status constraints.

---

## Executive summary

FloodRoute needs a reproducible, offline, directed road graph with explicit units and validation rules before Issues #4–#8 can be implemented. This R-04 package recommends a **`networkx.MultiDiGraph`** canonical graph (EPSG:4326 storage, EPSG:32630 metric calculations), driveable-road filtering with explicit one-way/access handling, `travel_time_s = length_m / speed_mps` as the unit-consistent time formula using a **modelled operating speed** (not a legal/posted maxspeed), a deterministic speed-resolution policy that separates legal `maxspeed` from operating-speed assumptions, projected nearest-node snapping as the MVP default with a parameterised `D_max_m`, and a validation checklist that fails or flags bad inputs instead of silently repairing them.

**Key findings:** (1) MultiDiGraph is the best fit for OSM one-way/parallel-edge semantics and OSMnx 2.2.0; (2) current docs already imply this but leave speed/snap/objective decisions unresolved; (3) nearest-node is the lowest-risk MVP snap mode because FR-02/loader docs already assume node snapping, but nearest-edge is geometrically better if point-on-edge insertion is later approved; (4) operating-speed defaults, any legal-limit cap rule, and `D_max_m` cannot be responsibly fixed without approved extract evidence.

**Recommendation:** Adopt the MultiDiGraph + SI-unit + projected-CRS + deterministic-validation rules as the R-04 specification candidate; keep numeric operating-speed assumptions, any maxspeed-cap rule, `D_max_m`, and B0/B1 distance-vs-time objective as explicit group decisions.

**Research status:** Accepted by the group leader for research completion on 29 December 2026; Issue #30 closed. **DR-04 technical decisions remain pending** unless separately recorded as approved in the decision register.

## Research methodology

This report used repository-first analysis and primary technical-source verification. I inspected the Issue #30 requirements, FloodRoute docs (`SPEC/DATA/ALGO/ARCH/TEST`), R-01/R-03 submissions, and the decision register to extract existing constraints and conflicts. I then verified current official OSM Wiki pages for highway/access/oneway/maxspeed/PBF semantics; NetworkX 3.5 DiGraph/MultiDiGraph docs; OSMnx 2.2.0 user reference and graph/graph_from_pbf implementation notes; EPSG:32630 definition; and pyproj/shapely documentation context for CRS/nearest-point operations. I compared alternatives against FloodRoute constraints (offline local extract, deterministic behaviour, Python 3.12+/NetworkX/OSMnx stack, human-review gate, no data acquisition). Worked examples are illustrative only and were hand-calculated (unit checks included). No OSM extract was downloaded, no graph was built, and no external geographic API was called.

## Alternatives comparison

The main alternatives are summarised in §§1, 5, 8, and 9. The key trade-off is **fidelity vs implementation risk**: MultiDiGraph + nearest-edge snapping is most geometrically faithful but adds edge-splitting complexity; MultiDiGraph + nearest-node snapping preserves directionality/parallel edges while keeping MVP routing simple and consistent with existing FR-02/spec text. R-04 recommends the latter as default and documents the former as an optional upgrade.

## Worked calculations

1. **Travel-time conversion:** 30 km/h = 30 × 1000 / 3600 = 8.333... m/s.  
2. **Travel time:** 150 m / 8.333... m/s = 18.0 s.  
3. **Second example:** 84 m at 50 km/h (13.888... m/s) = 6.048 s.  
4. **Nearest-node snapping example (MVP, illustrative):** in projected EPSG:32630, incident point P is 55 m from node N2 and 72 m from node N3. With `D_max_m` set above 55 m (value not approved), P snaps to node N2 (`distance_m=55.0`, tie-break would apply only for equal distances: smallest node id). Point Q's nearest routable node is 360 m away => if `D_max_m < 360`, Q is `unsnappable_location` (no snap; structured abstention/referral).
   Optional nearest-edge alternative (not MVP default): if evaluated against edge (N2,N3,k=0), the projected nearest point on that edge is 40 m away at edge offset 30 m; this would be reported as `(u=1002,v=1003,k=0,offset_m=30.0,distance_m=40.0)` only under an approved point-on-edge mode.
5. **Parallel-edge deterministic collapse example:** choose edge with minimum `travel_time_s` (18.0 s over 28.8 s), tie-break by `length_m`, then key.

> This is an illustrative collapse rule for a purpose-specific derived `DiGraph` export only; it must never collapse the canonical `MultiDiGraph` used for routing, where parallel edges remain independently available for closure and hazard evaluation.

## Technical recommendations

- Use `networkx.MultiDiGraph` canonical graph; no undirected canonical graph.
- Store WGS84/EPSG:4326; compute metrics in EPSG:32630 (proposed for Alajo/Accra study area; not universal for all Ghana).
- Use SI units (`m`, `m/s`, `s`) and separate `length_m` / `travel_time_s`.
- Apply deterministic road-class inclusion and one-way/access rules; treat `service` roads as conditional/configurable only under approved access/connectivity policy.
- Resolve **modelled operating speeds** from an approved synthetic road-class operating-speed table/profile (or approved fallback/reject). Retain `maxspeed_raw`/`legal_maxspeed_mps` separately as legal/posted reference; do not auto-use legal maxspeed as operating speed. Any cap-by-legal-limit rule is an explicit assumption requiring group approval.
- Default to projected nearest-node snapping with parameterised `D_max_m`; reject unsnappable inputs with structured reason codes; no numeric threshold invented.
- Require graph validation report before routing experiments.
- Keep all numeric operating-speed defaults, any legal-limit cap rule, `D_max_m`, and B0/B1 objective as group-approved decisions.

## Evidence vs assumptions

| Item | Status | Notes |
|---|---|---|
| MultiDiGraph/DiGraph behaviour; OSMnx returns MultiDiGraph | [Verified evidence] | NetworkX/OSMnx docs. |
| OSM oneway/access/maxspeed/highway semantics | [Verified evidence] | OSM Wiki pages. OSM `maxspeed` is a legal/posted limit tag, not measured operating speed. |
| EPSG:32630 suitability for Alajo/Accra study-area metric calculations | [Verified evidence] | EPSG.io/authority metadata (area includes Ghana/6°W–0°W band); proposed for study area, not universal for all Ghana. |
| Existing FloodRoute graph/cost fields and unresolved snap/speed/objective | [Verified evidence] | `docs/*` and R-03. |
| 30/40/50 km/h worked values, 150 m/84 m examples | [Assumption] | Illustrative only; not defaults, not measurements, and not auto-derived from legal maxspeed. |
| `D_max_m` value | [Unresolved issue] | Must be selected after approved extract validation. |
| B0/B1 uses distance or travel time | [Unresolved issue] | `docs/ALGORITHMS.md` §12 unresolved; travel time preferred but not approved. |
| Nearest-node vs nearest-edge final policy | [Research recommendation] | Nearest-node default for MVP; nearest-edge optional. |
| Service roads included/excluded | [Research recommendation] | Conditional/configurable only under approved access/connectivity policy; not universally included. |
| Operating speed from legal maxspeed | [Unresolved issue] | No approved rule. Legal maxspeed may be retained as reference; any cap/use rule requires group approval. |

## Limitations

- No Alajo OSM extract was acquired/inspected; no local road counts, tag completeness, speed-tag coverage, or connectivity metrics are known.
- OSM tags can be missing or inconsistent (oneway/access/maxspeed/service roads), so loader rules must be defensive and audited.
- `maxspeed` coverage/quality is unknown for the study area and represents legal/posted limits, not observed operating speeds or travel times.
- EPSG:32630 is appropriate for Ghana/Accra but any future area outside UTM 30N would require CRS review.
- Nearest-node snapping can introduce endpoint bias; nearest-edge requires additional implementation complexity.
- No approved road-class operating-speed table, maxspeed-cap rule, or `D_max_m` exists; this report cannot safely supply final numbers.
- The handbook was not locally available in this pass; no handbook requirement is asserted.

## Outstanding group-leader decisions

1. Approve canonical graph structure (`MultiDiGraph` recommended) and whether derived `DiGraph` exports are allowed.
2. Approve road inclusion/exclusion list (especially conditional `service`-road inclusion rule, `track`, `road`, restricted-access roads) and the required access/connectivity policy.
3. Approve B0/B1 objective for comparability (distance `length_m` or travel time `travel_time_s`).
4. Approve modelled-operating-speed precedence and numeric synthetic road-class operating-speed table/profile (Issue #5 dependency).
5. Approve whether/how parsed legal `maxspeed` may cap or constrain modelled operating speed (or remain reference-only), and any invalid-speed hard-cap/fallback/reject thresholds.
6. Approve snapping mode (nearest-node default vs nearest-edge) and `D_max_m` after extract validation.
7. Approve disconnected-component policy (retain largest weakly connected component vs retain all with unreachable handling).
8. Approve whether emergency-vehicle access/speed assumptions are modeled separately; do not assume legal limits may be exceeded.

## Implementation handoff to Issue #4

Issue #4 may implement, after group decision where required:
- a local-only loader that reads an approved local `.osm.pbf`/supported local extract and builds a `MultiDiGraph` with the schema in §2/§12;
- deterministic filter, direction, operating-speed, and validation pipelines with manifest output (including `maxspeed_raw`/`legal_maxspeed_mps` separated from `speed_mps`);
- projected CRS handling (EPSG:4326 storage, EPSG:32630 metric calculations);
- snapping utility returning node/edge candidate + distance + unsnappable reason (no snap beyond `D_max_m`);
- tests/fixtures for one-way, parallel edges, missing/invalid speeds, legal-maxspeed-vs-operating-speed separation, disconnected components, and unsnappable points.

Issue #4 must not download data, call external APIs, invent defaults, auto-treat legal `maxspeed` as measured operating speed, or change approved scope.

## Reproducibility considerations

- Pin and record tool/runtime versions (Python, OSMnx, NetworkX, pyproj, shapely/geopandas/osmium as used).
- Record extract provenance (source URL/date/hash/size/boundary) per R-03.
- Version-control the graph-building config (filters, speed table version, CRS, `D_max_m`, component policy).
- Make loading deterministic: stable sort/order rules where applicable, fixed tie-breaks, no network calls.
- Emit a validation manifest (counts, CRS, component report, invalid rows, parameter values).
- Keep raw extract immutable; derive graph artifacts reproducibly.

## Research Questions (Issue #30) — direct answers

1. **Directed graph or directed multigraph?** Directed multigraph (`MultiDiGraph`) recommended.  
2. **One-way/reverse travel?** Directed edges only where permitted; no forbidden reverse edge.  
3. **Road classes included/excluded?** Driveable classes + links; `service` roads conditional/configurable only under approved access/connectivity policy (not universal); exclude non-vehicle/proposed/construction; `road/track` excluded by default.  
4. **Road length representation?** `length_m` in metres, positive finite.  
5. **Travel-time calculation?** `travel_time_s = length_m / speed_mps`, where `speed_mps` is modelled operating speed (not legal maxspeed).  
6. **Missing speed info?** Deterministic modelled-operating-speed precedence (approved synthetic road-class operating-speed table/profile -> approved fallback/reject). Retain `maxspeed` as legal/posted reference only; do not auto-substitute as operating speed; record `speed_source`.  
7. **Invalid/implausible speeds?** Flag, reject/fallback by approved rule, log; no silent coercion; no guessed operating speed from invalid/unparseable maxspeed.  
8. **CRS required?** EPSG:4326 storage; EPSG:32630 metric calculations.  
9. **Snapping coordinates?** Nearest-node default (MVP), nearest-edge optional; projected CRS; deterministic tie-breaks.  
10. **Defensible snapping-distance limit?** Parameterised `D_max_m`, evidence-fitted after approved extract; none invented now.  
11. **Disconnected components/invalid edges?** Report explicitly; deterministic prune/reject policy; no silent drops.  
12. **Graph-integrity checks required?** See §11 checklist.
