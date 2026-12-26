# FloodRoute — Data and Simulation

**Status:** Design only. Study-area direction was reported by the group leader on 26 Dec 2026 as lecturer-approved: **Alajo, Accra** (modeled 3D simulation; Phase 1 dispatch + Phase 2 evacuation; developer-operated simulated scenarios; no real public participants). **Exact Alajo boundary, buffer, OSM role, and extract remain unapproved/not acquired.** No static OpenStreetMap extract has been acquired as a local file, and no generator exists. All counts, dates and parameters below are explicitly unresolved.  
**Last updated:** 8 December 2026  
**Related:** [Project Specification](PROJECT_SPECIFICATION.md) · [Architecture](ARCHITECTURE.md) · [Algorithms](ALGORITHMS.md) · [Testing and Evaluation](TESTING_AND_EVALUATION.md) · [Proposal §17–§19](DCIT313_Milestone_2_Proposal.md#17-dataset-and-geographical-area-selection)

---


> **Scope reconciliation note (2026-12-26):** The data/simulation design must support Phase 1 dispatch and Phase 2 evacuation as developer-operated simulations (no real public participants) while preserving the original B0/B1/P1/P2 dispatch experiment definitions unless group/lecturer explicitly changes them. Distinguish OSM-derived geography, 3D model assets, synthetic scenario inputs, agent-visible reports, and hidden evaluation truth.
## 1. What this document covers

This document defines the data contract and simulation design for FloodRoute:

- how the study area is selected and evidenced;
- how the OpenStreetMap road graph is acquired, represented and validated;
- how responder units and facilities are represented;
- how synthetic flood closures and noisy reports are generated;
- how hidden ground truth is separated from agent-visible information;
- which data-quality checks and limitations apply.

It does **not** claim that any dataset has been acquired. The final study area, acquisition date, node count, edge count, speeds and generator parameters remain unresolved.

## 2. Study-area requirements

The lecturer-approved scope direction (reported by group leader, 26 Dec 2026) selects **Alajo, Accra** as the study-area direction for the modeled 3D simulation. The earlier brief-listed candidate neighbourhoods (Alogboshie, Nima, Akweteman, Alajo) are no longer an undecided selection set for this direction; however, the **exact Alajo boundary, core experimental area, buffer/model extent, and OSM data role remain pending** R-01 review and group approval.

| Criterion | Requirement | Why it matters |
|---|---|---|
| Flood relevance | Includes roads plausibly affected by flooding | The experiment must exercise closures |
| OSM completeness | Connected, driveable roads with adequate attributes | Routing and snapping depend on it |
| Size | Small enough for repeated experiments and debugging | Keeps search and evaluation tractable |
| Responder access | Includes or is near plausible responder bases or hospitals | Unit start locations must be meaningful |
| Contiguity | A single contiguous area | Avoids ambiguous boundaries and disconnected fragments |
| Licensing | OpenStreetMap data used under the ODbL | Legal reuse and attribution |
| Reproducibility | Extract date, query and boundary recorded | Another person must be able to repeat the work |

**Selection procedure (proposed):**

1. Verify Alajo boundary evidence (OSM-derived lead and/or authoritative local planning source) and define a provisional candidate boundary polygon. Do not invent coordinates/IDs.
2. After boundary approval, obtain a static local OSM extract as a local file for the approved area (for example, a `.osm.pbf`/`.osm` extract acquired outside the runtime). Do not use OSMnx online download helpers or any external routing/geocoding/weather API. OSM role (3D reference / road geometry / routing substrate / combination) must be documented before acquisition.
3. Measure connected components, isolated fragments, missing road classes and facility coverage from the local extract.
4. Choose the smallest area that passes the completeness criteria and contains plausible responder access.
5. Record the boundary, source file, acquisition date and statistics as data-access evidence.
6. Do not adjust the boundary after seeing test results.

The final choice must be justified in the datasheet, not assumed in advance.

## 3. OpenStreetMap acquisition

| Item | Plan | Status |
|---|---|---|
| Source | OpenStreetMap, driveable roads | Not acquired |
| Acquisition method | Static OSM extract acquired as a local file and processed locally | Not acquired |
| Tooling | OSMnx/NetworkX for local graph loading and analysis only (no online download helpers) | Dependency installed; no extract used yet |
| Network type | Driveable roads, exact filter to be documented | Not fixed |
| Boundary | Final study-area polygon | Not selected |
| Extract date | To be recorded at acquisition time | Not available |
| Node and edge counts | To be computed by the loading script | Not available |
| Projection | Metric projected graph for distance calculations | Not fixed |
| Attribution | © OpenStreetMap contributors, ODbL 1.0 | Required |
| Evidence | Script, output, counts, plotted map and date/source file metadata | Not captured |

The acquisition/ingest script must be committed and must print or write:

- the selected boundary or source extract file identifier;
- the acquisition timestamp or source file metadata;
- the raw and simplified node and edge counts;
- the number of connected components;
- the road-class distribution;
- a plotted map of the resulting graph.

No external API, OSMnx online download helper, or live network lookup is permitted in the acquisition or graph-loading workflow.

These values must not be estimated in advance. The brief requires evidence that the data can be accessed; the evidence format still needs lecturer confirmation.

## 4. Graph representation

The planned graph is a directed multigraph derived from the OSM extract.

| Element | Planned attribute | Notes |
|---|---|---|
| Node | OSM node ID, x, y | Projected coordinates for distance calculations |
| Edge | Source, target, length in metres | Directional; one-way streets respected |
| Edge | Road class | Used for assumed speed and reporting |
| Edge | Assumed speed | Assumption, not measured traffic data |
| Edge | Travel time | `length / speed`, in seconds |
| Edge | Geometry | Optional; useful for plotting and debugging |
| Graph | CRS and projection metadata | Recorded with the cached graph |

Preprocessing steps:

1. Load the static OSM extract for the chosen boundary from a local file.
2. Project the graph to a metric coordinate reference system.
3. Retain driveable roads and remove unsupported highway classes; document the filter.
4. Build the directed graph with length, class and travel time.
5. Check connectivity; document pruning of isolated components.
6. Attach facilities and simulated units to the nearest graph nodes.
7. Validate counts, CRS, duplicates and missing values.
8. Cache the graph with a version identifier.

The graph is static during a run. Flood conditions are represented as time-varying edge costs and reports, not as physical graph edits.

## 5. Responder units and facilities

| Item | Plan | Status |
|---|---|---|
| Facility source | OpenStreetMap points of interest, with documented manual gaps | Not checked |
| Candidate facility types | Hospitals, police stations and fire stations; exact tags to be confirmed | Not fixed |
| Unit model | Homogeneous responder units | Proposed |
| Unit state | Identifier, start node, availability | Not implemented |
| Capability modelling | Fuel, crew, equipment and vehicle type excluded | Out of scope |
| Manual additions | Permitted only if documented as assumptions | Not started |

The project does not claim that the facility list is an authoritative register of emergency services. Gaps and manual additions must be disclosed in the datasheet.

## 6. Synthetic flood generator

The generator creates controlled, reproducible flood conditions with hidden ground truth. It is a stress-testing tool, **not** a hydrological model.

### 6.1 Inputs

| Input | Values | Status |
|---|---|---|
| Rainfall intensity | Low, medium, high | Fixed levels proposed |
| Susceptibility score | Proximity to mapped drains and waterways, used as a proxy for low-lying ground | Method to be computed |
| Closure probability | Function of intensity and susceptibility | Not fixed |
| Closure start time | Random within the event window | Not fixed |
| Reopening probability and time | Some closures reopen | Not fixed |
| Miss rate | Probability a closure is not reported | Not fixed |
| Report delay | Delay between closure and report | Not fixed |
| False-positive rate | Probability a passable edge is reported closed | Not fixed |
| Report reliability | Weight assigned to a report | Not fixed |
| Seed | Recorded per scenario | Required |

### 6.2 Generation steps

1. Create a seeded random number generator.
2. Compute a susceptibility score for each edge.
3. Sample true closures from the intensity-dependent probability.
4. Sample closure start times and reopening times.
5. Sample reports: some closures missed, some delayed, some false.
6. Write two separate outputs: hidden ground truth and agent-visible reports.
7. Validate the scenario invariants.
8. Record the generator version, parameters and seed.

The proposal's illustrative pseudocode is in [Proposal §18.5](DCIT313_Milestone_2_Proposal.md#185-generator-algorithm). The implementation must define the sampling distributions and test determinism.

### 6.3 Proposed scenario matrix

The brief fixes the test-set size at 40 incident locations × 5 scenarios but does not name the five scenarios. The following matrix is a **proposed operationalisation**, not a team decision.

| Scenario | Rainfall | Closure pattern | Report noise | Purpose |
|---|---|---|---|---|
| S1 | Low | Few closures | Low | Clear-route baseline |
| S2 | Medium | Moderate closures | Medium | Typical stressed conditions |
| S3 | High | Many closures | Medium | High-risk conditions |
| S4 | High, sudden onset after dispatch | Closures appear mid-journey | Medium | Replanning stress test |
| S5 | High | Many closures plus conflicting or false reports | High | Abstention and referral stress test |

The final labels and parameters must be frozen in the datasheet before the test set is generated.

## 7. Report noise model

The agent sees only reports, never truth. Each report should carry, at minimum:

- edge identifier;
- reported status (closed or open);
- report time;
- stated reliability;
- a source or channel label for simulated reports.

The model must support:

| Phenomenon | Meaning | Agent-visible effect |
|---|---|---|
| Miss | A true closure is not reported | The agent may route through a closed edge |
| Delay | A report arrives after the closure | The agent learns late |
| False positive | A passable edge is reported closed | The agent may avoid a usable edge |
| Conflict | Reports disagree about the same edge | The agent may abstain or apply a conflict rule |
| Reopening | A closed edge becomes passable again | The agent must not treat old reports as permanent without a documented rule |
| Stale report | A report is old at decision time | Recency weighting should reduce its influence |

The exact treatment of reopening and conflict is unresolved and must be documented before evaluation.

## 8. Hidden ground truth and outcome simulation

The generator produces two outputs with different consumers:

| Output | Consumer | Contents |
|---|---|---|
| Agent-visible reports | Report parser and risk estimator | Noisy, delayed, partial and possibly false reports |
| Hidden ground truth | Outcome simulator only | True closure and reopening timeline per edge |

The outcome simulator checks the confirmed route against the true closure timeline and records:

- whether the route entered a truly closed edge;
- safe-arrival flag;
- travel time;
- number of replans;
- nodes expanded by the search;
- runtime.

The truth must never flow back to the agent. The boundary is enforced by separate interfaces, separate logs and a test that asserts the agent input contains no ground-truth fields. See [Architecture §5](ARCHITECTURE.md#5-data-boundary-and-trust-zones) and [Proposal §23](DCIT313_Milestone_2_Proposal.md#23-data-leakage-prevention).

## 9. Data validation

The following checks are required before a scenario or graph is used:

### 9.1 Graph checks

- Node and edge counts match the recorded extract statistics.
- CRS and projection metadata are present.
- No duplicate or self-loop edges unless documented.
- All retained edges have positive length and a known road class.
- The largest connected component is documented; isolated fragments are pruned or justified.
- Facility and unit nodes exist in the graph.

### 9.2 Scenario checks

- Closure rates increase with rainfall intensity.
- Closures cluster near mapped drains and waterways, as expected by the susceptibility proxy.
- Closure start times fall inside the event window.
- Reopening times are after closure times.
- Report delays are non-negative.
- Miss and false-positive rates match their configured values within sampling error.
- The same seed produces identical ground truth and reports.
- Agent-visible reports contain no ground-truth fields.

These checks test internal consistency, not hydrological realism.

## 10. Data management

| Decision | Current position |
|---|---|
| Raw extracts | Not committed by default; acquire as a static local file and process through a reproducible local script (no online download helper) |
| Cached graph | Commit only if size and licence obligations permit; otherwise document the rebuild command |
| Scenario data | Generated from seeds and parameters; commit the case list and manifest, not necessarily every scenario file |
| Decision logs | Append-only JSONL; simulated case data only |
| Personal data | None |
| Secrets | None |
| Licence | OSM data under ODbL 1.0; attribution required; share-alike interpretation to confirm |
| Retention | Course assessment period; sharing per course policy |

## 11. Limitations

- OpenStreetMap completeness, positional accuracy and attribute coverage vary by neighbourhood.
- A well-mapped area may not be the most flood-prone area, and a flood-prone area may be sparsely mapped.
- The graph does not capture narrow passages, temporary obstructions or unmapped informal roads.
- Kofie et al. (2024) found that computed routes can be unsuitable because of narrow passages and flood conditions; the graph alone cannot represent all of that.
- Synthetic closures are not real flood events.
- The generator does not model water depth, flow velocity or drainage capacity.
- Daily rainfall totals cannot drive minute-level closures (Balstrøm et al., 2024).
- Assumed speeds are not measured traffic data.
- The study area is small, so results are not generalisable to all of Accra.
- Facility and unit data may be incomplete or manually adjusted.

## 12. Unresolved decisions and evidence tracker

| Item | Status | Evidence required | Owner |
|---|---|---|---|
| Final study area and boundary | Not started | Boundary polygon and selection note | Data and Evaluation Lead |
| OSM extract date | Not available | Timestamp in script output | Data and Evaluation Lead |
| OSM node and edge counts | Not available | Script output and cached graph statistics | Data and Evaluation Lead |
| Data-access screenshot or plot | Not captured | Map figure in `docs/` or `assets/` | Data and Evaluation Lead |
| Road-class speed table | Not fixed | Datasheet table and rationale | Data and Evaluation Lead |
| Facility and unit list | Not checked | Source, tags and manual gaps | Data and Evaluation Lead |
| Generator parameters | Not fixed | Datasheet with distributions and seeds | Data and Evaluation Lead |
| Reopening and conflict rules | Not fixed | Algorithm note and tests | Agent and System Lead |
| ODbL share-alike interpretation | Not confirmed | Licence note | Team |

## 13. Status

| Area | Status |
|---|---|
| Study area | Direction: Alajo (lecturer-approved direction reported 26 Dec 2026). Exact boundary/buffer pending. |
| OSM extract | Not acquired |
| Graph representation | Designed only |
| Unit and facility data | Not checked |
| Generator | Not implemented |
| Report noise model | Designed only; parameters unresolved |
| Outcome simulator | Not implemented |
| Data-access evidence | Outstanding |

No value in this document should be replaced with an estimate. Unresolved items remain visible so that the team, the lecturer and the final report can distinguish design from evidence.
