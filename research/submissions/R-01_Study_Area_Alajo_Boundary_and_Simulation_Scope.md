# R-01 — Alajo Study-Area Rationale, Boundary Evidence and Simulation Scope

**Project:** FloodRoute — DCIT 313, University of Ghana  
**Related issue:** [#27 — R-01 Research Assignment](https://github.com/NANAOBENG1234/FloodRoute/issues/27)  
**Research status:** Draft for group review (not approved)  
**Research date:** 26 December 2026  
**Prepared by:** Nana Obeng (documented in repository research workflow; issue assignment/acceptance not independently verified in this report)

> **Scope and evidence notice (required):** This report is research and recommendations only. It does **not** approve a final boundary, buffer, incident taxonomy, responder model, OSM extract, graph, 3D asset, or implementation design. The group leader confirmed on **26 December 2026** that the lecturer approved the FloodRoute scope direction (modeled 3D Alajo environment; Phase 1 dispatch; Phase 2 evacuation guidance; developer-operated simulated scenarios; no real public participants). This report records that confirmation as reported evidence only. It does **not** invent a lecturer name, written approval, meeting record, ethics approval/exemption, or additional approval. All recommended decisions below require group review and explicit approval before implementation.

---

## 1. Executive Summary

This R-01 draft evaluates Alajo, Accra, as the FloodRoute study area and proposes a bounded simulation scope consistent with the lecturer-approved direction reported by the group leader on 26 December 2026.

**Study-area rationale (evidence-based):** Alajo is a plausible small-area FloodRoute case because published peer-reviewed research places it in Accra's Ayawaso Central area near the Odaw/Onyasia drainage context and documents recurrent flood exposure and household coping responses (Owusu & Abubakari, 2019). The area is also small enough in published description (~1 km², per Owusu & Abubakari) to support a bounded semester simulation, while still containing road-network complexity, drainage/flood-risk context, and identifiable localities for scenario design.

**Boundary evidence (incomplete):** The available evidence does **not** yet establish an authoritative, final Alajo project polygon. OpenAlfa displays an OSM-derived Alajo feature tagged `boundary=administrative`, `admin_level=9`, `name=Alajo`, `type=Boundary`, `wikidata=Q20644914` (OpenStreetMap-derived display; no relation ID shown on the page). This is a useful lead, not official boundary certification. A direct OSM relation/way ID for Alajo was not verified from accessible sources during this review (no Overpass/API query was run; no OSM extract was acquired). Ayawaso Central Municipal Assembly (ACMA) documents confirm Alajo as a locality/electoral area within ACMA but do not provide a machine-readable Alajo neighbourhood polygon in the sources accessed.

**Boundary recommendation (provisional, pending approval):** Do not invent coordinates. Use a provisional, reproducible project study boundary workflow: (1) locate/verify the underlying OSM Alajo boundary object (relation/way) and record exact ID/tags/geometry validity; (2) compare its extent against published local references; (3) derive a core experimental area and separate buffered extraction/model extent; (4) obtain group approval before Issue #1/#3 use. If no verifiable OSM polygon is suitable, manually digitize a provisional boundary from named roads/landmarks in cited sources and mark it "provisional project boundary, not official".

**Buffer:** Do **not** retain a 500 m buffer by default. Compare no-buffer, modest-buffer, and evidence-based alternatives after the core boundary is verified. Buffer selection must be justified by road-network continuity, route-access needs, and 3D model extent; it is not a flood-risk zone.

**Simulation scope:** Two distinct phases. Phase 1 (dispatch): simulated incident -> evaluate simulated units/resources -> recommend unit + route -> replan on condition changes -> log recommendation/rationale/outcome. Phase 2 (evacuation): simulated affected origin -> evaluate routes to modeled safer destinations -> recommend evacuation route -> log feasibility/risk/cost/destination. Both are developer-operated simulations with synthetic scenarios and no real public participants.

**Key unresolved decisions:** verified Alajo polygon/OSM object, core-vs-buffer extent, incident taxonomy approval, responder/resource capability assumptions, safe-destination modeling rules, phase-specific metrics, and reconciliation of the 3D two-phase direction with the original B0/B1/P1/P2 dispatch experiment.

## 2. Research Question and Methodology

### Research question

What study-area boundary, simulation scope, and evaluation framing should FloodRoute use for a modeled 3D Alajo, Accra simulation that supports (Phase 1) emergency dispatch and (Phase 2) evacuation guidance, while remaining feasible, ethical, reproducible, and consistent with DCIT 313 constraints?

### Methodology (desk research only)

1. **Repository/scope review:** Reviewed `docs/PROJECT_SPECIFICATION.md`, `docs/DATA_AND_SIMULATION.md`, `docs/ALGORITHMS.md`, `docs/ARCHITECTURE.md`, `FLOODROUTE_RESEARCH_DECISION_REGISTER.md`, R-02, and R-03 for existing constraints and conflicts.
2. **Source investigation:** Directly accessed and cited the four user-identified sources where possible (PMC article and OpenAlfa page accessed on 26 Dec 2026). Attempted direct retrieval of the KNUST PDF and World Bank PDF; direct download/access was not successful in this environment (KNUST: HTTP 429; World Bank: HTTP 403). Those two sources are cited as provided URLs but claims are limited to what could not be independently re-extracted in this run.
3. **Boundary-source search:** Searched for authoritative Alajo boundary evidence (ACMA/MOFEP/NDPC documents, OSM-related pages). No Overpass query, no OSM extract download, and no online graph/network API call was performed.
4. **Synthesis:** Compared boundary evidence quality, proposed provisional boundary workflow, and separated dispatch/evacuation simulation designs and metrics.
5. **Constraint:** No fieldwork, no interviews, no real personal data, no OSM data acquisition, no graph implementation.

## 3. Alajo Study-Area Rationale

### 3.1 Why Alajo is plausible (supported)

| Criterion | Evidence | Assessment |
|---|---|---|
| Flood relevance | Owusu & Abubakari (2019) study flood coping strategies in Alajo, an urbanised suburb in Accra metropolis described as a slum community that easily floods; located near Odaw and Onyasia rivers; flood exposure discussed. | Supported for simulation relevance (historical/qualitative flood exposure evidence). Not evidence of current real-time flood conditions. |
| Small-area feasibility | Owusu & Abubakari (2019) describe Alajo as relatively small, approximately 1 km². | Supports bounded semester-scale simulation. The area figure is reported from the cited study, not independently re-measured here. |
| Administrative context | ACMA/MOFEP/NDPC/Wikipedia sources identify Alajo as a community/electoral area within Ayawaso Central Municipal context (Accra). | Supports locality identification and stakeholder/administrative context. |
| Road/network context | OpenAlfa OSM-derived street listing shows named streets/road classes in Alajo (e.g., tertiary/service roads). | Supports plausibility of road-network modeling; not proof of completeness/correctness. |
| 3D visualization feasibility | Small area + identifiable roads/localities/landmarks/drain context. | Plausible for a scoped 3D model, but asset creation is unimplemented and requires workload control. |

### 3.2 Rationale limitations

- Flood studies do not provide a project-ready simulation boundary.
- OSM-derived street presence does not prove navigability, completeness, or current condition.
- The ~1 km² figure is a published description (Owusu & Abubakari) and should be treated as approximate context unless independently verified by an approved boundary geometry.
- Alajo-specific quantitative flood frequency/loss data suitable for model calibration was not verified in this R-01 pass.

## 4. Comparison of Available Boundary Evidence

| Source | What it provides | Boundary usefulness | Limitations / verification status |
|---|---|---|---|
| Owusu & Abubakari (2019), PMC | Locates Alajo in Ayawaso Central sub-metropolitan area, ~1 km², near Odaw/Onyasia confluence; flood exposure context and local maps/figures in article. | **Context evidence** for study-area rationale and approximate extent. | Not a machine-readable boundary polygon; article figure coordinates/boundary not extracted as GIS polygon here. Accessed 26 Dec 2026. |
| OpenAlfa Alajo page (OSM-derived) | Displays Alajo as suburb; lists streets; shows OSM tags: `Admin. level=9`, `Boundary=Administrative`, `name=Alajo`, `type=Boundary`, `place type=Suburbs`, `wikidata=Q20644914`; states data © OSM contributors. | **Lead to underlying OSM feature**. Useful for identifying candidate OSM object and local names. | **Not official boundary certification.** No OSM relation ID shown on page; geometry/closure not verified; may be incomplete/outdated. Accessed 26 Dec 2026. |
| KNUST thesis/IR bitstream (URL provided) | User-identified as KNUST research on flooding in Alajo. | Potential historical field-observation context. | **Not directly accessible in this run** (HTTP 429 when attempted). No claim from its contents is asserted beyond user-provided identification. Must be manually reviewed before citing substantive findings. |
| World Bank Greater Accra flood-risk document (URL provided) | User-identified as World Bank Greater Accra flood-risk document. | Potential broader flood-risk context. | **Not directly accessible in this run** (HTTP 403 when attempted). No claim from its contents is asserted. Use only claims actually supported after manual review. |
| ACMA / MOFEP composite budgets & ACMA website | Confirms Alajo as electoral/local area in Ayawaso Central; ACMA area 6 km²; project references (e.g., drains/Astroturf) in Alajo. | **Administrative context** and locality confirmation. | Municipality-level, not Alajo-neighbourhood polygon. No GIS boundary for Alajo. |
| NDPC ACMA APR 2020 | Confirms Alajo flood/drain issues and local projects in municipal reporting. | Supports flood relevance/administrative context. | Not boundary geometry; not a controlled simulation dataset. |
| OSM wiki / admin_level table | Ghana admin_level 9 proposed as Neighborhood/Borrow. | Helps interpret OpenAlfa/OSM tag. | "Proposed" status; not authoritative boundary evidence. |

### Evidence gap (critical)

No authoritative, verifiable Alajo polygon (government GIS shapefile/official planning boundary with reusable licence) was found in accessible sources during this pass. No verified OSM relation ID/closed way geometry was confirmed. Therefore the exact boundary remains unresolved.

## 5. Boundary Recommendation and Limitations

### Recommendation (provisional workflow, not approved)

1. **Do not invent** polygon coordinates, OSM relation IDs, street-limit claims, or area measurements.
2. **Locate the underlying OSM boundary object** referenced by OpenAlfa's tags (`boundary=administrative`, `admin_level=9`, `name=Alajo`, `wikidata=Q20644914`) via manual OSM inspection (not Overpass/API in runtime code). Record: exact relation/way ID, version/timestamp, tags, geometry completeness, whether closed polygon, and retrieval date/URL.
3. **Validate geometry and plausibility:** check closure, self-intersections, obvious gaps, and whether extent is reasonably consistent with published context (~1 km² description; Ayawaso Central locality context; Odaw/Onyasia proximity as context only).
4. **If OSM object is usable:** propose it as *candidate project boundary source* with ODbL attribution and documented limitations; still mark as OSM-derived, not official government boundary.
5. **If no verifiable polygon is suitable:** create a *provisional project study boundary* by digitizing a simple polygon around named roads/landmarks from cited OSM-derived/local references, store as GeoJSON with provenance, label clearly as provisional/non-official, and submit for group/lecturer review.
6. **Separate boundaries:** define (a) **core experimental area** (incidents/origins/destinations allowed) and (b) **extraction/model extent** (surrounding roads/terrain for continuity). Never treat extraction extent as experimental area.
7. **Approval gate:** group reviews boundary evidence and explicitly approves boundary before Issue #1 closure and before Issue #3 extract acquisition.

### Limitations

- OSM boundary is community-mapped and may not match administrative or lived neighbourhood boundaries.
- Wikidata linkage (Q20644914) was observed via OpenAlfa tag but not independently validated in this pass.
- No official Accra/Ayawaso Central GIS boundary for Alajo was retrieved.
- The R-01 report cannot claim the boundary is final.

## 6. Buffer Analysis and Recommendation

### Do not assume 500 m

A 500 m buffer must **not** be retained by default. No evidence in this R-01 pass supports 500 m as the correct value for Alajo routing continuity or 3D extent.

### Options to compare (after core boundary is verified)

| Option | Description | Pros | Risks | Evidence needed |
|---|---|---:|---:|---:|
| No buffer | Use core boundary only | Smallest data/model scope | Routes may be cut at edge; unnatural entry/exit; disconnected graph | Graph connectivity/origin-destination reachability test |
| Modest buffer (candidate) | Small margin around core (value TBD) | Preserves nearby connectors with limited scope | Arbitrary if not evidence-based | Edge-crossing analysis, route feasibility tests |
| Larger evidence-based buffer | Larger margin justified by network access | Better continuity/access realism | Bigger graph/model workload; scope creep | Demonstrated need from disconnected OD pairs/access routes |

### Recommendation

- Select buffer only after core boundary is fixed.
- Compute buffer in a projected metric CRS (not lat/lon degrees).
- Choose the smallest buffer that preserves required road continuity and plausible simulated unit access/evacuation exits.
- Document buffer as **data-processing/model-extent margin**, not a flood-risk zone.
- Record chosen value, CRS, method, and rationale in `data/README.md`/metadata when decided.

## 7. 3D Geographical-Model Requirements

The 3D model is a **proposed** simulation environment (not implemented). Minimum requirements for R-01 planning:

| Requirement | Purpose | Notes |
|---|---|---|
| Core Alajo boundary layer | Defines model extent and experimental area | Pending verified boundary |
| Road/path geometry | Visual routes and movement corridors | May be informed by OSM-derived data if approved/licensed; distinguish OSM source from model assets |
| Terrain/elevation representation | Flood accumulation/route realism cues (conceptual) | Use only evidence-supported/simple assumptions; no fabricated elevation claims |
| Drainage/channels (Odaw/Onyasia context) | Flood-risk context visualization | Represent schematically unless verified geometry/data available |
| Landmarks/localities | Scenario readability (Alajo Central, Quaye Mensah, named roads) | Use non-sensitive public/locality names |
| Incident points / origins / safe destinations | Phase 1 and 2 scenario anchors | Synthetic/configured only |
| Simulated unit markers/routes | Dispatch visualization | Synthetic only |
| Hazard overlays (flooded/blocked segments) | Condition changes/replanning | Scenario-generated; not real-time |
| Provenance manifest | Separate OSM-derived inputs, original assets, synthetic scenario data | Required for licensing/ethics |

**Not required / not claimed:** photorealistic city twin, real-time sensor feeds, real resident locations, live traffic, or verified building-level flood vulnerability.

## 8. Synthetic Incident Categories

All incidents are **simulated scenario inputs** (no real victims/calls). Recommended manageable taxonomy (pending group approval):

| ID | Category | Example simulated scenario | Phase relevance | Notes |
|---|---|---|---|---|
| INC-01 | Flood-trapped person(s) | Persons represented at a flooded road segment/building edge needing assisted evacuation | Phase 1 and 2 | No real persons; synthetic count/severity |
| INC-02 | Medical emergency during flood | Simulated medical case in flood-affected area | Phase 1 | Dispatch priority test |
| INC-03 | Road blockage / impassable segment | Flooded/obstructed road reported | Phase 1/2 | Affects routing and replanning |
| INC-04 | Stranded vehicle/occupants | Vehicle stuck on flooded segment | Phase 1 | May require rescue/resource selection |
| INC-05 | Infrastructure hazard (non-electrical by default) | Fallen debris/tree blocking route | Phase 1/2 | Keep low-complexity |
| INC-06 | Community evacuation need | Group at affected origin requiring route to safe destination | Phase 2 | Aggregate simulated population only |

**Separate from incidents:** flood/road-condition events and closure/hazard reports are scenario-state inputs that may trigger replanning; they are not incident categories by themselves.

## 9. Simulated Responder/Resource Categories and Capabilities

**Simulation assumptions only (pending approval).** No real emergency-service capability claims.

| Resource type (simulated) | Example capability assumption | Limits/notes |
|---|---|---|
| Ambulance unit | Medical response; road-bound; moderate speed | Cannot traverse impassable flooded segment |
| Fire/rescue unit | Rescue support; road-bound | Capability abstracted for simulation |
| Evacuation support unit | Assists movement to safe point/shelter | Not a real agency deployment model |
| Community response team (abstract) | Low-capacity local assistance | Fictionalized/simplified |
| Barrier/road-closure marker (system object) | Indicates blocked route | Not a physical responder |

**Capability fields (proposed):** `unit_id`, `type`, `start_node/location`, `speed_profile`, `availability`, `service_radius` (optional), `can_traverse_flood_depth` (default no), `capacity` (abstract). All values require group-approved assumptions.

## 10. Phase 1 Dispatch Workflow

**Objective:** Recommend a suitable simulated response unit/resource and feasible route to a simulated incident under modeled conditions.

1. **Scenario setup (simulation):** load 3D/model area, road graph/reference, units, incident, hazard states.
2. **Incident appears:** synthetic incident with location/type/severity/time.
3. **System observes agent-visible info:** incident report + known unit states + road-condition reports (may be noisy/delayed/partial per simulation design).
4. **Decision:** select candidate unit/resource using approved rules (e.g., availability, ETA, capability match).
5. **Routing:** compute route from selected unit to incident on traversable network.
6. **Reassessment/replanning:** if new report/closure/flood condition invalidates route or changes unit suitability, replan and log trigger.
7. **Human review (simulated):** developer/operator reviews recommendation/rationale; confirm/override in evaluation runs.
8. **Log:** incident, inputs seen, chosen unit, route, rationale, replans, outcome/evaluation labels.

**Not live dispatch.** No real responders contacted.

## 11. Phase 2 Evacuation Guidance Workflow

**Objective:** Recommend a feasible evacuation route from a simulated affected origin to a modeled safer destination.

1. **Scenario setup:** load affected origins, safe destinations, hazard states, traversable routes.
2. **Affected origin identified:** synthetic individual/group location in hazard-affected area.
3. **System observes agent-visible info:** origin, destination candidates, road/flood conditions (possibly uncertain).
4. **Destination/route evaluation:** evaluate candidate safe destinations and routes (feasibility, risk/cost, distance/time).
5. **Recommendation:** provide selected route and destination with rationale/constraints.
6. **Replanning:** if conditions change or route becomes blocked, recompute.
7. **Developer evaluation:** operator evaluates recommendation in simulation; no real residents instructed.
8. **Log:** origin, destination chosen, route, risk/cost, rationale, replans, outcome.

**Not public guidance.** No real evacuation instructions issued.

## 12. Separate Evaluation Objectives and Metrics for Both Phases

### Phase 1 (dispatch) — objective and metrics

**Objective:** evaluate whether the system selects an appropriate simulated unit/resource and a feasible/efficient route under changing simulated flood conditions.

| Metric | Meaning | Notes |
|---|---|---|
| Dispatch success rate | % incidents where a suitable unit and feasible route are produced | Define "suitable" before runs |
| Route feasibility rate | % recommended routes traversable under scenario truth/constraints | Distinguish agent-visible vs truth |
| ETA/travel-time cost | Estimated travel time/distance | Model assumption |
| Replan correctness/success | % changed-condition cases where replanning produced valid route | Trigger-defined |
| Unit-selection appropriateness | Rule-based match of unit capability/availability to incident | Needs approved rules |
| Time-to-recommendation (optional) | Computational/runtime latency | Secondary |
| Rationale completeness | Log contains inputs, decision, trigger, route | Auditability |

### Phase 2 (evacuation) — objective and metrics

**Objective:** evaluate whether the system recommends safe/feasible evacuation routes to suitable destinations for simulated affected origins.

| Metric | Meaning | Notes |
|---|---|---|
| Evacuation route success rate | % origins with feasible route to a safe destination | Core |
| Destination suitability rate | % selected destinations meeting modeled safety/access criteria | Must define "safer destination" |
| Route risk score/cost | Risk-weighted cost (flood exposure, blocked segments) | Simulation-defined |
| Time/distance to safety | Estimated travel cost to destination | Compare alternatives |
| Replan success under changing conditions | Valid reroute after hazard update | Phase-specific |
| Avoided hazardous-segment rate | % routes avoiding known blocked/flooded segments (given visible info) | Depends on info model |
| Rationale completeness | Logs origin, destination options, chosen route, risk | Auditability |

**Do not reuse dispatch metrics automatically:** dispatch success/unit suitability are not equivalent to evacuation safety/destination suitability. Shared metrics (feasibility, cost, replanning) may be reused only with phase-specific definitions.

## 13. Data Sources, Licensing and Provenance Requirements

| Data class | Source / status | Licensing/provenance requirement |
|---|---|---|
| OSM geography/roads (if used) | OSM/Geofabrik/BBBike etc., per R-03 | ODbL attribution; retain source URL/date/checksum; record extraction boundary; assess derived DB/produced work obligations |
| OpenAlfa/OSM-derived locality context | OpenAlfa page cites OSM contributors | Treat as OSM-derived lead only; not official boundary |
| ACMA/municipal documents | MOFEP/ACMA/NDPC public docs | Cite URL/date; do not treat as GIS boundary unless geometry provided |
| Peer-reviewed/local studies | Owusu & Abubakari (PMC), KNUST/World Bank (pending manual review) | Cite accurately; distinguish historical observation/context from current conditions |
| 3D model assets | To be created/selected | Record provenance/licence; separate original assets from OSM-derived inputs |
| Synthetic scenarios | Generated/configured by team | Versioned seeds/configs; no real personal data |
| Evaluation logs | Produced by runs | Reproducible, no PII |

All datasets/artifacts must have source, date, licence/permission, transformation, and storage location recorded.

## 14. Limitations and Unresolved Decisions

- No verified Alajo polygon/OSM relation ID/closed geometry.
- KNUST and World Bank PDFs not directly re-extracted in this run (access errors); substantive claims from them remain unverified here.
- No OSM extract downloaded/inspected; no road counts/graph metrics.
- No 3D model implemented; no simulation runs.
- Resource capabilities, incident taxonomy, safe-destination rules, and metrics are proposals only.
- Lecturer-approved direction is recorded as group-leader confirmation (26 Dec 2026) only; no written approval artifact captured.
- Reconciliation needed with original B0/B1/P1/P2 dispatch experiment and R-03 static-graph framing.

## 15. Explicit Recommended Decisions and Approval Gates

| ID | Recommended decision (proposed) | Approval gate before implementation |
|---|---|---|
| D-R01-1 | Adopt Alajo (Ayawaso Central context) as study-area direction (lecturer-approved direction reported 26 Dec 2026). | Group confirms; keep in register. |
| D-R01-2 | Use provisional OSM-derived boundary verification workflow; no invented coordinates. | Group approves boundary source/method; Issue #1. |
| D-R01-3 | Separate core experimental area from buffered extraction/model extent; no default 500 m. | Group approves buffer after evidence. |
| D-R01-4 | Use two distinct phases (dispatch, evacuation) with separate metrics. | Group/lecturer confirms scope fit and evaluation design. |
| D-R01-5 | Use synthetic incidents/resources/reports only; developer-operated testing; no real public participants. | Ethics/governance confirmation as needed (R-02). |
| D-R01-6 | Treat OSM role (reference/model/graph substrate/combination) as technical decision requiring licensing review. | Group approves after R-03/R-04/implementation review. |
| D-R01-7 | Keep B0/B1/P1/P2 definitions intact; map each to applicable phase/experiment. | Group approves any research-question/evaluation change. |

## 16. References

1. Owusu Twum, K., & Abubakari, M. (2019). Cities and floods: A pragmatic insight into the determinants of households’ coping strategies to floods in informal Accra, Ghana. *Jàmbá: Journal of Disaster Risk Studies, 11*(1), 608. https://pmc.ncbi.nlm.nih.gov/articles/PMC6407457/ (accessed 26 Dec 2026).
2. OpenAlfa. Alajo (Accra) Street Guide and Map. https://ghana-streets.openalfa.com/alajo (accessed 26 Dec 2026; OSM-derived; © OpenStreetMap contributors).
3. KNUST Institutional Repository. Research on flooding in Alajo (user-provided URL): https://ir.knust.edu.gh/server/api/core/bitstreams/727280df-5bd8-43e6-bbdf-7c2c23526fbf/content (access attempted 26 Dec 2026; direct access unavailable in this run; substantive claims not extracted).
4. World Bank. Greater Accra flood-risk document (user-provided URL): https://documents1.worldbank.org/curated/en/462521501525274641/pdf/SFG3426-V11-EA-P119063-Box405291b-PUBLIC-Disclosed-7-31-2017.pdf (access attempted 26 Dec 2026; direct access unavailable in this run; use only supported claims after manual review).
5. Ayawaso Central Municipal Assembly (ACMA). About/Assembly information. https://acma.gov.gh/about/ and https://acma.gov.gh/ (accessed 26 Dec 2026).
6. ACMA. Department of Physical Planning. https://acma.gov.gh/department-of-physical-planning/ (accessed 26 Dec 2026).
7. Ministry of Finance, Ghana. Ayawaso Central Composite Budget (2024-2027 / 2024 programme estimates). https://www.mofep.gov.gh/sites/default/files/composite-budget/2024/GR/Ayawaso_Central.pdf (accessed 26 Dec 2026).
8. NDPC. Ayawaso Central Municipal Assembly Annual Progress Report 2020. https://www.ndpc.gov.gh/media/GR_Ayawaso_Central_APR_2020_aiDZgM7.pdf (accessed 26 Dec 2026).
9. OpenStreetMap Wiki. Tag:boundary=administrative / admin_level (Ghana admin_level table). https://wiki.openstreetmap.org/wiki/Tag:boundary=administrative (accessed 26 Dec 2026).
10. FloodRoute R-02. `research/submissions/R-02_Ethics_AI_Use_Privacy_Data_Governance_and_Licensing.md` (repo).
11. FloodRoute R-03. `research/submissions/R-03_Static_OSM_Data_Sources_Acquisition_and_Licensing.md` (repo).
12. FloodRoute docs: `docs/PROJECT_SPECIFICATION.md`, `docs/DATA_AND_SIMULATION.md`, `docs/ALGORITHMS.md`, `docs/ARCHITECTURE.md`.
