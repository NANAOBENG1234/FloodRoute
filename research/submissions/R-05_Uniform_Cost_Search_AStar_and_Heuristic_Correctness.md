# R-05 — Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute

**Project:** DCIT313 FloodRoute — DCIT 313, University of Ghana\
**Related issue:** [#31 — Research Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute](https://github.com/NANAOBENG1234/FloodRoute/issues/31)\
**Repository:** `NANAOBENG1234/FloodRoute`\
**Research branch examined:** `chore/development-foundation`\
**Report status:** Corrected draft prepared for group-leader review (controlled correction; not submitted)\
**Research status:** NOT SUBMITTED / NOT ACCEPTED\
**Decision status:** NO project-wide algorithm decision approved by this report

> **Scope and non-approval notice (required):** This is a research-and-recommendation draft only. It does **not** implement B0/B1/P1/P2, edit source code/tests/config, edit GitHub issues, acquire OSM/DEM/hydrological data, run external routing/geocoding/Overpass/runtime geographic APIs, or read hidden simulation ground truth. It does **not** claim R-04 is approved, does **not** claim DR-05 decisions are made, and does **not** silently resolve project conflicts. Only an explicit group decision recorded in `FLOODROUTE_RESEARCH_DECISION_REGISTER.md` can approve a project-wide decision.

**Evidence labels used:** **[Verified project evidence]** = directly stated in inspected FloodRoute files/issues on 2026-12-29. **[Verified external evidence]** = directly supported by an accessed primary/authoritative source cited in this report. **[Established algorithm result]** = standard result supported by cited algorithm literature. **[Derived result]** = mathematical conclusion derived in this report from stated assumptions. **[Illustrative example]** = hand-built example, not Alajo/OSM measurement. **[Research recommendation]** = proposed direction for group review. **[Unresolved decision]** = requires explicit group approval.

---

## 0. Explicit cross-reference to Issue #31 required submission items

Issue #31 requires 12 submission items and additional acceptance criteria. This table maps each required item to the section(s) where it is addressed.

| Issue #31 required item | Report section(s) | Notes |
|---|---|---|
| 1. B0 definition | §4 (B0 definition), §3 (graph/cost assumptions), §6 (objective variants), §10 (no-path) | B0-D and B0-T are both fully defined; project selection pending DR-05. |
| 2. B1 definition | §5 (B1 definition), §6 (objective variants), §8 (heuristic) | B1-D and B1-T are both fully defined; project selection pending DR-05. |
| 3. Pseudocode for both | §7 (UCS/B0 pseudocode; A*/B1 pseudocode) | Includes validation, stale-entry handling, reopening policy, reconstruction, no-path, start==goal. |
| 4. Cost-function definitions | §3.4 (path costs), §6.1-§6.2 (distance/time cost functions), §13 (P1/R-07 boundary) | Units and comparability conditions stated. |
| 5. Heuristic derivation | §8.1-§8.4 (distance and travel-time heuristics) | Derivation tied to R-04 geometry assumptions and speed-bound assumptions. |
| 6. Admissibility explanation | §8.5, §8.7, §8.9 | Proofs + failure condition/counterexample. |
| 7. Consistency explanation | §8.6, §8.8, §8.9 | Proofs + distinction from admissibility + reopening implication. |
| 8. Deterministic tie-breaking proposal | §9 | Stable node/edge IDs, queue keys, edge iteration order, equal-cost policy. |
| 9. No-path behaviour | §10 | Explicit `NO_PATH` result, start==goal, unreachable, invalid input handling boundary. |
| 10. Complexity discussion | §12 | Indexed decrease-key heap, lazy duplicate-entry heap, consistent/inconsistent A*, validation pass, edge-instance counts. |
| 11. Correctness-test cases | §14 | Hand fixtures, reference checks, admissibility/consistency, reopening, ties, parallel edges, zero-cost cycle, invalid costs, unreachable, determinism. |
| 12. References | §18 | Dijkstra, Hart-Nilsson-Raphael, CLRS, AIMA, NetworkX, PROJ, project sources. |

**Issue #31 acceptance-criteria status in this draft (self-check):** criteria 1-9,11 are addressed as research content with explicit pending decisions where required; criterion 10 (submission comment posted) is **NOT satisfied** by this draft creation and must not be claimed satisfied.

---

## 1. Executive summary

This report provides mathematically grounded, testable research specifications for FloodRoute's B0 uniform-cost search (UCS) and B1 A* baselines. It defines graph assumptions, cost objectives, heuristic conditions, admissibility/consistency, deterministic tie-breaking, reopening policy, route reconstruction, no-path behaviour, complexity, worked examples, and correctness tests.

**[Verified project evidence]** The current FloodRoute materials contain a real objective conflict:
- The proposal method matrix states B0/B1 as distance-based (§13.1) but allows B0 distance or travel time (§13.3) and gives B1 a distance objective with a distance/max-speed heuristic (§13.4) while §14 uses travel time `t(e)` and `h(n)=haversine(n,goal)/v_max` (`docs/DCIT313_Milestone_2_Proposal.md:606-612, 624-629, 652-657, 731-775`).
- `docs/ALGORITHMS.md` mixes distance-or-travel-time framing and uses haversine/max-speed heuristic with travel-time language (`docs/ALGORITHMS.md:15-18, 42-56, 62-97`).
- Issue #6 requires travel time as B0 cost; Issue #7 requires same travel-time cost and `h(n)=haversine(n,goal)/v_max` (`gh issue view 6/7`).
- Issue #12 uses additive `c(e,t)=t(e)+λ r(e,t)T_ref`, while proposal §14 uses multiplicative `c(e)=t(e)(1+λr(e))` (`gh issue view 12`; `docs/DCIT313_Milestone_2_Proposal.md:731-747`).

**[Research recommendation]** This report therefore defines **two complete, unambiguous objective alternatives** (distance and travel-time). It does **not** select one for the project.

**PROJECT-SELECTED B0/B1 OBJECTIVE: PENDING DR-05 GROUP DECISION.**

**[Derived result]** For either objective, B1 is optimal only when its edge costs and heuristic use the same objective/units and the heuristic is admissible (and consistency/reopening policy is handled correctly). A projected-Euclidean heuristic is mathematically compatible with R-04's primary projected merged-edge geometry method; a haversine heuristic is only justified if its lower-bound relationship to the actual edge-cost metric is established. R-04 fallback aggregated segment lengths require metric/provenance compatibility before being used in an admissibility proof.

**[Verified project evidence]** R-04 is submitted, review not started, decision pending, and not accepted/approved (`FLOODROUTE_RESEARCH_DECISION_REGISTER.md:21`; `research/submissions/R-04_Road_Network_Graph_Modelling_Travel_Time_and_Spatial_Data.md:5`). R-04 recommendations are inputs, not approved DR-04 decisions.

---

## 2. Scope, boundaries, and evidence rules

### 2.1 Scope
This report covers: B0 UCS definition; B1 A* definition; distance and travel-time cost alternatives; heuristic derivation/admissibility/consistency; reopening; deterministic tie-breaking; route reconstruction; no-path/invalid-input behaviour; complexity; worked examples; correctness tests; R-04 compatibility; and Issue #6/#7/#12 conflict documentation.

### 2.2 Boundaries (not done)
No algorithms/tests/code/config were implemented. No GitHub issues/docs/register were edited. No datasets were acquired. No external routing/geocoding/Overpass/runtime geographic API calls were made. No hidden simulation ground truth was used. No DR-05 decision is made or assumed.

### 2.3 Evidence categories
| Category | Meaning |
|---|---|
| Verified project evidence | Directly observed in local FloodRoute docs/files or live GitHub issue bodies. |
| Verified external evidence | Supported by an accessed authoritative source cited below. |
| Established algorithm result | Standard algorithmic result supported by cited literature. |
| Derived result | Proof/calculation derived here from stated assumptions. |
| Illustrative example | Hand-built example only; no empirical claim. |
| Research recommendation | Proposed option for review; not approval. |
| Unresolved decision | Requires group-leader/group decision. |

### 2.4 R-04 status (correction)
**[Verified project evidence]** R-04 is **SUBMITTED**, **review NOT STARTED**, **DECISION PENDING**, **NOT accepted**, and **NOT approved** (`FLOODROUTE_RESEARCH_DECISION_REGISTER.md:21,97-112`; `R-04 report:5`). This R-05 draft may use R-04 as a submitted technical recommendation/constraint candidate, but must not treat DR-04 as approved.

---

## 3. Graph model and formal assumptions

### 3.1 Directed multigraph
**[Verified project evidence / R-04 recommendation]** R-04 recommends a canonical directed `networkx.MultiDiGraph` (`R-04:20,76-84`). **[Verified external evidence]** NetworkX documents `MultiDiGraph` as a directed graph class allowing parallel edges keyed by edge keys [NX-MDG].

Let `G=(V,E)` be a finite directed multigraph. Each traversable edge instance is identified as `e=(u,v,k)` with source `u`, target `v`, and key `k`.

### 3.2 Required attributes (R-04 submitted recommendation)
**[Verified project evidence]** R-04 requires/recommends: `length_m` finite and > 0; primary length source = complete projected merged edge geometry in EPSG:32630; fallback = aggregated original unsimplified segment lengths only when complete merged geometry unavailable, with provenance and `length_source`; never endpoint straight-line chord for curved/simplified edges; `travel_time_s = length_m / speed_mps`; `speed_mps` is modelled operating speed (not legal/posted maxspeed) (`R-04:76-82,198,259-265,293-301,337-345,521-523`).

### 3.3 Edge validity preconditions (for B0/B1 correctness claims)
For the selected objective, every traversable edge used by search must satisfy:
- edge exists in `G` with valid `(u,v,k)` identity;
- objective cost is present (or explicitly computed by approved rule), finite, and non-negative;
- no NaN / +inf / -inf;
- units match the selected objective;
- for distance objective, `length_m > 0` and metric provenance satisfies the heuristic proof condition used;
- for travel-time objective, `speed_mps > 0`, `length_m > 0`, and `travel_time_s` is computed consistently.

Invalid/missing values are not silently coerced. Handling is an explicit validation outcome (reject build/query, or quarantine by approved policy) per R-04 §10.

### 3.4 Path cost and optimality
A path is an ordered sequence of directed edge instances `P=(e1,...,em)` where each consecutive edge connects. For edge cost function `w`:
- `C_w(P)=Σ w(ei)`
- `C*_w(s,g)=min_{P:s~>g} C_w(P)` if reachable, else undefined/unreachable.

For non-negative edge costs, UCS/A* optimality is defined over this minimum path-cost value [Dijkstra][CLRS][Hart].

---

## 4. Cost-function definitions (Issue #31 item 4)

Two objective alternatives are defined. **No project objective is selected.**

### 4.1 Distance objective (D)
- Edge cost: `w_D(e)=length_m(e)` (metres).
- Path cost: `C_D(P)=Σ length_m(e)`.
- B0-D objective: minimize `C_D(P)`.
- B1-D objective: minimize the same `C_D(P)` (heuristic only changes ordering).

### 4.2 Travel-time objective (T)
- Edge cost: `w_T(e)=travel_time_s(e)=length_m(e)/speed_mps(e)` (seconds).
- Path cost: `C_T(P)=Σ travel_time_s(e)`.
- B0-T objective: minimize `C_T(P)`.
- B1-T objective: minimize the same `C_T(P)`.

### 4.3 Comparability rule
**[Derived result]** A B0/B1 pair is comparable only when both use identical graph, edge-availability policy, and identical `w`/units. A* must not be compared to UCS if one uses distance and the other uses travel time.

### 4.4 P1 risk-cost boundary (R-07 dependency)
**[Verified project evidence]** Proposal §14 uses multiplicative `c(e)=t(e)(1+λr(e))` (`DCIT313_Milestone_2_Proposal.md:731-747`). Issue #12 uses additive `c(e,t)=t(e)+λ r(e,t)T_ref` (`gh issue view 12`). These are different formulas/parameterisations. **R-05 does not select either formula.** Any P1 heuristic admissibility claim depends on the final R-07-approved risk-cost formula and bounds.

---

## 5. B0 definition (Uniform-Cost Search) (Issue #31 item 1)

**[Established algorithm result]** Uniform-cost search expands frontier nodes in non-decreasing accumulated path cost `g(n)`; with finite non-negative edge costs, first goal expansion yields an optimal path cost [Dijkstra][CLRS][AIMA].

### 5.1 B0-D (distance)
- Objective: minimize total metres.
- `g_D(s)=0`, `g_D(v)=min known distance from s to v`.
- Priority: smallest `g_D`.
- Heuristic: none (`h=0`).

### 5.2 B0-T (travel time)
- Objective: minimize total seconds.
- `g_T(s)=0`, `g_T(v)=min known travel time from s to v`.
- Priority: smallest `g_T`.
- Heuristic: none (`h=0`).

### 5.3 B0 common behaviour
- Graph: finite directed multigraph, outgoing edges only.
- Costs: finite, non-negative, validated for selected objective.
- Goal test: on expansion/pop of current best-cost entry (not on first discovery).
- No closure-report/risk inputs in B0/B1.
- Returns route, total cost, edge keys, and metrics (see §12.4/§14).

---

## 6. B1 definition (A*) (Issue #31 item 2)

**[Established algorithm result]** A* orders nodes by `f(n)=g(n)+h(n)`, where `g` is known start cost and `h` estimates remaining cost to goal; admissibility gives optimality under standard conditions [Hart][AIMA][CLRS].

### 6.1 B1-D (distance)
- Objective: minimize `length_m` (metres).
- `f_D(n)=g_D(n)+h_D(n)`.
- `h_D` must be in metres and admissible for distance objective.

### 6.2 B1-T (travel time)
- Objective: minimize `travel_time_s` (seconds).
- `f_T(n)=g_T(n)+h_T(n)`.
- `h_T` must be in seconds and admissible for travel-time objective.

### 6.3 B1 common behaviour
- Same graph/cost validation as corresponding B0 variant.
- Uses same objective as compared B0.
- Deterministic tie-breaking (§9).
- Reopening policy explicit (§11).
- No closure-report/risk inputs in B1.

**PROJECT-SELECTED B0/B1 OBJECTIVE: PENDING DR-05 GROUP DECISION.** Both variants above are unambiguous specifications; neither is approved by this report.

---

## 7. Pseudocode for both (Issue #31 item 3)

The pseudocode is conceptual. It uses a lazy duplicate-entry min-heap (no decrease-key). It supports reopening for correctness under admissible-but-inconsistent heuristics; under a proven consistent heuristic, reopening will not occur (see §11).

### 7.1 Shared validation and result contract

```text
VALIDATE_QUERY(G, start, goal, objective):
    require start in G and goal in G
    require objective in {DISTANCE, TRAVEL_TIME}
    require every traversable edge has valid (u,v,k), finite non-negative objective cost
    require units match objective
    require no NaN / +inf / -inf
    if objective == DISTANCE:
        require length_m > 0 for traversable edges
        require heuristic-metric provenance condition is documented (see §8.5/§13.1)
    if objective == TRAVEL_TIME:
        require speed_mps > 0 and length_m > 0
        require travel_time_s == length_m / speed_mps within documented numeric policy
        require v_max bound is documented/enforced if time heuristic used (see §8.7)
```

Result object (all searches):
```text
{status: SUCCESS|NO_PATH|INVALID_INPUT,
 path_nodes: [...],
 path_edge_keys: [(u,v,k), ...],
 total_cost: number|null,
 objective: DISTANCE|TRAVEL_TIME,
 nodes_expanded_total: int,      # total expansion events including reopenings
 nodes_expanded_unique: int,
 reopenings: int,
 queue_pops: int,
 stale_entries_skipped: int}
```

### 7.2 UCS / B0 pseudocode

```text
UNIFORM_COST_SEARCH(G, start, goal, w):
    VALIDATE_QUERY(G, start, goal, objective_of(w))

    if start == goal:
        return SUCCESS(path=[start], edges=[], total_cost=0, metrics=0)

    best_g = empty map (default +inf)
    parent = empty map (default NONE)   # parent[v] = (u,v,k)
    expanded_g = empty map (default +inf)
    pq = empty min-heap
    next_seq = 0

    best_g[start] = 0
    push pq (g=0, node_id=stable_node_id(start), seq=next_seq); next_seq += 1
    # node payload is carried by node_id lookup (no raw node object in comparison key)

    queue_pops = stale_skips = expansions_total = reopenings = 0
    expanded_unique = empty set

    while pq not empty:
        (g_u, node_id_u, _) = pop_min(pq); queue_pops += 1
        u = NODE_BY_ID(node_id_u)

        if g_u != best_g[u]: stale_skips += 1; continue
        if expanded_g[u] <= g_u: stale_skips += 1; continue   # closed for consistent/non-negative case

        if expanded_g[u] != +inf: reopenings += 1   # should not occur for valid non-negative UCS
        expanded_g[u] = g_u; expansions_total += 1; expanded_unique.add(u)

        if u == goal:
            return RECONSTRUCT(start, goal, parent, best_g[goal], metrics...)

        for each edge e=(u,v,k) in OUTGOING_EDGES_STABLE(G,u):
            cost = VALIDATED_EDGE_COST(e,w)      # finite, >=0
            cand = g_u + cost
            require is_finite(cand)              # accumulated-cost overflow/invalid => explicit error
            if cand < best_g[v]:                 # strict improvement only
                best_g[v] = cand
                parent[v] = (u,v,k)
                push pq (cand, stable_node_id(v), next_seq); next_seq += 1

    return NO_PATH(metrics...)
```

*Note:* For standard non-negative UCS, the `expanded_g` closed check is equivalent to not reopening; the reopen counter should remain 0. It is included for symmetry with A* and explicit metrics.

### 7.3 A* / B1 pseudocode

```text
A_STAR(G, start, goal, w, h):
    VALIDATE_QUERY(G, start, goal, objective_of(w))
    require h(goal) == 0
    require h(n) is finite and >= 0 for evaluated nodes
    # admissibility/consistency are mathematical preconditions proven/selected externally

    if start == goal:
        return SUCCESS(path=[start], edges=[], total_cost=0, metrics=0)

    best_g = empty map (default +inf)
    parent = empty map (default NONE)      # parent[v] = (u,v,k)
    expanded_g = empty map (default +inf)  # lowest g at which node was expanded
    pq = empty min-heap
    next_seq = 0

    best_g[start] = 0
    h0 = h(start)
    f0 = 0 + h0
    require is_finite(f0)
    push pq (f=f0, h=h0, node_id=stable_node_id(start), g=0, seq=next_seq); next_seq += 1
    # node payload is carried by node_id lookup (no raw node object in comparison key)

    queue_pops = stale_skips = expansions_total = reopenings = 0
    expanded_unique = empty set

    while pq not empty:
        (f_u, h_u, node_id_u, g_u, _) = pop_min(pq); queue_pops += 1
        u = NODE_BY_ID(node_id_u)

        if g_u != best_g[u]: stale_skips += 1; continue
        if g_u >= expanded_g[u]: stale_skips += 1; continue  # allows reopen only when better g

        if expanded_g[u] != +inf: reopenings += 1
        expanded_g[u] = g_u; expansions_total += 1; expanded_unique.add(u)

        if u == goal:
            return RECONSTRUCT(start, goal, parent, best_g[goal], metrics...)

        for each edge e=(u,v,k) in OUTGOING_EDGES_STABLE(G,u):
            cost = VALIDATED_EDGE_COST(e,w)
            cand = g_u + cost
            require is_finite(cand)              # accumulated-cost overflow/invalid => explicit error
            if cand < best_g[v]:                 # strict improvement only
                best_g[v] = cand
                parent[v] = (u,v,k)
                hv = h(v)
                require is_finite(hv) and hv >= 0
                fv = cand + hv
                require is_finite(fv)            # accumulated-cost/heuristic overflow => explicit error
                push pq (f=fv, h=hv, node_id=stable_node_id(v), g=cand, seq=next_seq); next_seq += 1

    return NO_PATH(metrics...)
```

### 7.4 Route reconstruction

```text
RECONSTRUCT(start, goal, parent, total_cost, metrics):
    if start == goal: return SUCCESS([start], [], 0, metrics)
    nodes_rev = [goal]
    edges_rev = []
    cur = goal
    seen = empty set
    while cur != start:
        if cur in seen: return INVALID_INPUT/INTERNAL_ERROR("cycle in parent chain")
        seen.add(cur)
        p = parent[cur]
        if p == NONE: return INTERNAL_ERROR("missing parent")
        (u,v,k) = p
        require v == cur
        require edge (u,v,k) exists and is traversable in G
        edges_rev.append((u,v,k))
        nodes_rev.append(u)
        cur = u
    reverse nodes_rev, edges_rev
    verify consecutive edges connect nodes_rev
    verify sum(cost(edges_rev)) matches total_cost by selected numeric policy
    return SUCCESS(nodes_rev, edges_rev, total_cost, metrics)
```

### 7.5 Numeric/floating-point and overflow policy (no invented tolerance)
- Queue stale-entry check uses exact equality against the stored `best_g`/queued `g` value that was inserted (same value object/value representation).
- Independent recomputation/checks (e.g., route-cost sum verification) must use a documented numeric policy selected before implementation (exact rational/decimal where feasible, or explicit epsilon documented in config/tests). This report does not invent epsilon/tolerance values.
- Cost inputs must be finite numbers; NaN/inf are invalid.
- **Accumulated-cost overflow:** individually finite edge costs do not guarantee that an accumulated sum remains finite/representable. If `g_u + edge_cost`, `cand + h(v)`, or any accumulated cost/heuristic sum becomes non-finite (overflow/inf/NaN), the search must not silently enqueue or accept that value. The run must return an explicit invalid/numeric-error result (or fail by a documented implementation contract) with the offending node/edge/context. No silent clamp, wrap, or fallback is permitted.
- Exact stale-entry comparison remains distinct from independent route-cost verification.

---

## 8. Heuristic derivation, admissibility, and consistency (Issue #31 items 5-7)

### 8.1 Distance heuristic (for B0-D/B1-D)
**[Research recommendation / derived from R-04 primary method]** Use projected Euclidean straight-line distance in the same metric CRS as edge lengths (EPSG:32630 per R-04 recommendation):

`h_D(n) = d_E(n,g) = sqrt((x_n-x_g)^2 + (y_n-y_g)^2)` metres.

This matches B1-D units (metres). It requires coordinates/edge lengths in the same projected metric frame.

### 8.2 Travel-time heuristic (for B0-T/B1-T)
`h_T(n) = d_E(n,g) / v_max` seconds,

where `v_max` is a genuine enforced upper bound on all modelled operating speeds used by traversable edges in the evaluated graph (`0 < speed_mps(e) <= v_max` for all traversable e). `v_max` must not be assumed from an unvalidated sample; it must be enforced by validation/policy.

### 8.3 Haversine / existing wording reconciliation (required correction)
**[Verified project evidence]** ALGORITHMS.md §2 and Proposal §14.4/13.4 use `haversine(n,goal)/v_max`; Issue #7 requires `h(n)=haversine(n,goal)/v_max` (`docs/ALGORITHMS.md:50-54`; `docs/DCIT313_Milestone_2_Proposal.md:656,765-775`; Issue #7 body).

**[Derived result]** Mathematical/dimensional implications:
- If objective is distance in metres using projected geometry lengths, heuristic must be a lower bound in metres. Projected Euclidean `d_E` is directly comparable. Haversine gives geodesic distance on a sphere/ellipsoid approximation; it is not automatically the same metric as projected EPSG:32630 edge lengths and would require an explicit lower-bound proof in that metric.
- If objective is travel time in seconds, heuristic must be in seconds. `haversine(...)/v_max` has seconds units if distance is metres and `v_max` is m/s, but admissibility still requires that haversine distance is a valid lower bound on the route distance representation used by `travel_time_s = length_m/speed_mps`.
- Proposal §13.4's “cost is distance and heuristic is straight-line distance divided by maximum assumed speed” is a unit mismatch (distance vs distance/speed).

**[Research recommendation]** Prefer projected Euclidean heuristic when edge lengths are computed in the same projected CRS (R-04 primary method). If haversine is retained, project/spec/issues must define the metric relationship and prove/lower-bound it against the edge-length representation.

**Required changes if projected-Euclidean recommendation is approved (no changes made now):** update `docs/ALGORITHMS.md` §2/§4/§9/§12 wording; Proposal §13.4/14.4/14.5/14.6; Issue #7 heuristic text; and any tests/docs that name haversine. Also state CRS/projection assumption and R-04 dependency.

### 8.4 Zero heuristic
`h(n)=0` is admissible and consistent for non-negative costs and reduces A* ordering to UCS; useful as safe fallback when metric proof is unavailable.

### 8.5 Distance admissibility proof (B1-D)
**Assumptions:** finite graph; non-negative finite edge lengths; `length_m(e)` is the complete projected merged-edge geometry length in the same CRS as heuristic coordinates (R-04 primary); geometry connects endpoints; no endpoint chord substitution; heuristic uses same projected coordinates.
For any edge `e=(u,v,k)`, polyline length >= Euclidean endpoint chord: `length_m(e) >= d_E(u,v)`. For any path `P` from `n` to `g`, `Σ length_m(e) >= Σ d_E(u_i,u_{i+1}) >= d_E(n,g)` by triangle inequality. Therefore `C*_D(n,g) >= d_E(n,g)=h_D(n)`. Also `h_D(g)=0`. Hence admissible. □

### 8.6 Distance consistency proof (B1-D)
For edge `(u,v)`: `h_D(u)=d_E(u,g) <= d_E(u,v)+d_E(v,g) <= length_m(u,v)+h_D(v)=w_D(u,v)+h_D(v)`. Also `h_D(g)=0`. Hence consistent. □

### 8.7 Travel-time admissibility proof (B1-T)
**Assumptions:** all B1-D length assumptions; `0 < speed_mps(e) <= v_max` for all traversable edges; `v_max` is a genuine enforced upper bound; `travel_time_s(e)=length_m(e)/speed_mps(e)`.
Then `travel_time_s(e) >= length_m(e)/v_max >= d_E(u,v)/v_max`. Summing over any path gives `C*_T(n,g) >= d_E(n,g)/v_max = h_T(n)`. `h_T(g)=0`. Hence admissible. □

### 8.8 Travel-time consistency proof (B1-T)
`h_T(u)=d_E(u,g)/v_max <= d_E(u,v)/v_max + d_E(v,g)/v_max <= length_m(u,v)/v_max + h_T(v) <= travel_time_s(u,v)+h_T(v)`. Hence consistent. □

### 8.9 Failure mode / counterexample (overestimated max speed)
**[Illustrative example]** Remaining straight-line distance = 1000 m. Actual remaining route travel time = 50 s (because actual speed is 20 m/s over a 1000 m equivalent). If someone incorrectly sets `v_max=10 m/s`, then `h_T=1000/10=100 s > 50 s` (inadmissible). If `v_max=30 m/s` (a true upper bound), `h_T=33.33 s <= 50 s`. This shows `v_max` must be a true enforced upper bound, not a guess.

---

## 9. Deterministic tie-breaking proposal (Issue #31 item 8)

**[Research recommendation]** Deterministic ordering must be specified before implementation/testing. The queue-key contract below is the single canonical contract for this report; §7 pseudocode uses the same fields.

1. **Stable node ID (`node_id`):** every node has a unique, canonical, mutually comparable stable ID (e.g., integer OSM node id, or a canonical string/tuple normalized before use). The same `node_id` value is used in queue keys, logs, and edge-ordering.
2. **Stable edge iteration:** outgoing edges from `u` are iterated in ascending lexicographic order of `(node_id(v), edge_key, source_edge_id_or_osmid)` where `edge_key` is the MultiDiGraph key and `source_edge_id_or_osmid` is a stable canonical tie-break only if needed. This total order must be fully specified before implementation.
3. **Insertion sequence (`seq`):** a monotonically increasing integer assigned once per heap push (`seq = next_seq; next_seq += 1`, starting at 0). `seq` is a deterministic anti-fallthrough guard only; it must not replace semantic ordering (`g`/`f`/`h`/`node_id`). For a single run with fixed push order, `seq` is deterministic. It is not compared as business logic.
4. **B0 queue key (exact):** `(g, node_id, seq)` — meaning `(accumulated_cost, stable_node_id, insertion_sequence)`. Payload carried separately: `node` (or node lookup by `node_id`). The heap must never compare raw node objects.
5. **B1 queue key (exact):** `(f, h, node_id, g, seq)` — meaning `(total_estimate, heuristic, stable_node_id, accumulated_cost, insertion_sequence)`. Payload carried separately: `node`. The heap must never compare raw node objects.
6. **No raw-object fallthrough:** Python heap tuples must never reach an arbitrary node object comparison. Implementations must either (a) push only comparable key fields plus a non-object payload looked up by `node_id`, or (b) push `(key..., seq, node_id)` where all fields are comparable and `seq`/`node_id` prevent any further comparison. No mutable/non-comparable object may occupy a comparison position.
7. **Strict improvement only:** update predecessor only when `cand < best_g[v]`. Equal-cost alternatives must not overwrite the existing predecessor unless an explicitly documented policy requires it (no such policy is approved).
8. **Parallel edges:** predecessor stores the actual selected edge identity `(u,v,k)`. Route reconstruction validates that edge `(u,v,k)` exists, is traversable, and connects the reconstructed path.
9. **Floating-point comparisons:** use documented numeric policy (§7.5); do not invent hidden epsilon.

This makes results reproducible for identical graph, costs, heuristic, IDs, and policy.

---

## 10. No-path behaviour and edge cases (Issue #31 item 9)

### 10.1 No path
If the frontier is exhausted before goal is expanded with current best cost, return:
`status=NO_PATH`, `path_nodes=null`, `path_edge_keys=null`, `total_cost=null`, reason `destination_unreachable`, plus metrics.

### 10.2 Start equals goal
Return `SUCCESS` with `path_nodes=[start]`, `path_edge_keys=[]`, `total_cost=0`.

### 10.3 Invalid input/cost/numeric overflow
Return/raise `INVALID_INPUT` or an explicit numeric-error result (per implementation contract) for missing node, NaN/inf/negative cost, missing required speed/length, incompatible units, missing metric provenance required by selected heuristic proof, or non-finite accumulated cost/heuristic sum (overflow). No silent coercion, clamping, wrapping, or fallback.

### 10.4 Unreachable after closures/risk (future P1/P2 context)
For B0/B1 on static traversable graph: unreachable means no traversable directed path. For future P1/P2, blocked/impassable edges must be represented by explicit availability/risk policy; this is outside B0/B1 but must not leak as “infinite cost edge” ambiguity.

### 10.5 Parallel edges
All outgoing edge instances are considered. Predecessor stores edge key.

### 10.6 Zero-cost/zero-length
**[Verified project evidence]** R-04 requires `length_m > 0` for valid FloodRoute edges (`R-04:76,293-301,521`). Therefore zero-length/zero-travel-time physical road edges are not valid under current R-04 contract. Zero-cost edges may be used only in generic algorithm-correctness fixtures and must be labeled non-R-04-compliant.

---

## 11. Reopening policy (correction)

**[Verified project evidence]** Issue #7 states: “With a consistent heuristic, do not reopen closed nodes; document why.” (`gh issue view 7`). It also states: “A* expands no more nodes than B0 on the fixture set.” (`gh issue view 7`). Issue #7 does **not** define whether “expands nodes” means total expansion events (including reopenings) or unique nodes expanded.

**[Established algorithm result / derived]** With a consistent heuristic and non-negative edge costs, the first expansion of a node occurs with optimal `g(n)`; therefore reopening is unnecessary [Hart][AIMA][CLRS]. Proof sketch: consistency gives nondecreasing `f` along paths and ensures any later dequeued entry for an expanded node cannot have lower `g`.

**When reopening is necessary:** if heuristic is admissible but inconsistent, a later path may reach an already-expanded node with lower `g`; without reopening, optimality can be lost (see Example C).

**Issue #7 expansion-count interpretation (unresolved; no project decision):**
- “Expansion” may be interpreted as a **total expansion event** (including a reopen) or as a **unique node expanded**. This report does not present either interpretation as already approved.
- **[Research recommendation / proposed primary metric for evaluation, subject to confirmation against Issue #7's intended meaning]:** report `nodes_expanded_total` as the primary comparison metric, and also report `nodes_expanded_unique`, `reopenings`, `queue_pops`, and `stale_entries_skipped`.
- For a certified consistent heuristic with no-reopen policy, `reopenings == 0` and `nodes_expanded_total == nodes_expanded_unique`.
- **[Derived result]** A* is not universally guaranteed to expand fewer nodes than UCS on every graph or under every tie-breaking rule. Theoretical properties (optimality under admissibility; no-reopen sufficiency under consistency) must be separated from the project’s empirical fixture acceptance criterion. This clarification does not weaken A* correctness requirements.

**Policy proposal (pending DR-05):**
- **Default for certified consistent heuristic:** no-reopen closed set (`if node in closed: continue`) for B1; equivalent to Issue #7 expectation.
- **Defensive mode (if inconsistency cannot be certified):** allow reopen when `cand_g < expanded_g[node]` (as in §7.3). This is safe but changes expansion metrics and must be explicitly selected/documented.
- **Project decision needed:** whether Issue #7 implementation must use strict no-reopen or may use reopen-capable form under certified-consistency assumption; and which expansion metric is the binding acceptance metric.

This report does not claim group approval of either mode or either metric interpretation.

---

## 12. Complexity and expansion metrics (Issue #31 item 10)

### 12.1 Definitions
Let `|V|` be number of nodes and `|E|` number of directed edge instances (including parallel edges). Let `b` be max out-degree.

### 12.2 Metrics (separately defined)
- **Queue pops (`queue_pops`):** number of heap pop operations.
- **Stale entries skipped (`stale_entries_skipped`):** popped entries discarded because `g_u != best_g[u]` or `g_u >= expanded_g[u]`.
- **Total expansion events (`nodes_expanded_total`):** count of nodes actually expanded (goal test/relaxation performed), including reopenings.
- **Unique nodes expanded (`nodes_expanded_unique`):** number of distinct nodes expanded at least once.
- **Reopenings (`reopenings`):** expansions where node was previously expanded (`expanded_g[u] != +inf`).

**[Verified project evidence]** Issue #7 states “A* expands no more nodes than B0 on the fixture set.” This wording does not itself define whether “expands nodes” means total expansion events (including reopenings) or unique nodes expanded. **[Unresolved decision]** The binding Issue #7 interpretation requires group/project confirmation.

**[Research recommendation / proposed primary metric for evaluation, subject to confirmation against Issue #7's intended meaning]:** report `nodes_expanded_total` as the primary comparison metric, and also report `nodes_expanded_unique`, `reopenings`, `queue_pops`, and `stale_entries_skipped`. Do not present this as an already approved project decision.

For a certified consistent heuristic with no-reopen policy, `reopenings == 0` and `nodes_expanded_total == nodes_expanded_unique`. For an inconsistent-heuristic/reopen-capable run, the two expansion metrics may differ and must be reported separately.

**[Derived result]** A* is not universally guaranteed to expand fewer nodes than UCS on every graph or under every tie-breaking rule. Separate theoretical algorithm properties (admissibility/optimality; consistency/no-reopen sufficiency) from the project’s empirical fixture acceptance criterion. This does not weaken A* correctness requirements (same-objective optimal cost under stated assumptions remains required).

### 12.3 Complexity by implementation

**Assumptions for bounds below:** finite directed graph, finite non-negative edge costs, binary-heap operations `O(log n)` where `n` is heap size. `|E|` counts directed edge instances (including parallel MultiDiGraph edges). Bounds are stated for the search/heap work unless separately noted.

| Case | Assumption | Time bound (representative) | Notes |
|---|---|---|---|
| UCS/B0, indexed binary heap with decrease-key | non-negative finite costs | `O((|V| + |E|) log |V|)` | Indexed decrease-key updates existing heap entry per node; standard Dijkstra/CLRS result. |
| UCS/B0, lazy duplicate-entry heap | non-negative finite costs | `O(|V| + |E| log(|E| + 1))` | No decrease-key; relaxations may push duplicate entries. Duplicates/stale entries are skipped on pop. |
| B1/A*, consistent heuristic, no-reopen/indexed heap | admissible+consistent, non-negative | `O((|V| + |E|) log |V|)` worst-case search bound | No reopenings under consistency; practical expansions may be fewer than UCS on the same objective but are not guaranteed. |
| B1/A*, consistent heuristic, lazy heap | admissible+consistent | `O(|V| + |E| log(|E| + 1))` worst-case search bound | Stale entries possible; no reopenings under consistency. |
| B1/A*, admissible but inconsistent with reopening | admissible only | can exceed no-reopen bound; node may be expanded multiple times | No simple `O((|V|+|E|) log |V|)` or lazy-heap bound is guaranteed without extra reopening assumptions. |

**Indexed decrease-key vs lazy duplicate-entry:** an indexed heap keeps one heap position per node and performs decrease-key when a better `g` is found (heap size <= `|V|`). A lazy heap pushes a new entry on every strict improvement and leaves old entries in the heap until popped as stale (heap size can grow to `O(|E| + 1)` over the run). The lazy bound uses `log(|E| + 1)` for heap operations because at most one entry is pushed per successful relaxation plus initial insert(s).

**Separate accounting (not implicitly included in the standard heap/search bound):**
- Graph/query validation: `O(|V| + |E|)` if performed as an upfront pass.
- Edge-order sorting (if not precomputed): `O(b log b)` per expanded node, or `O(|E| log b_max)` total in the simple case.
- Heap operations: included in the bounds above.
- Stale-entry processing: pops of stale entries are included in lazy-heap pop count/heap bound.

For directed multigraphs, `|E|` is the number of directed edge instances; parallel edges increase `|E|` and are included.

**[Derived result]** A* is not universally guaranteed to expand fewer nodes than UCS on every graph or under every tie-breaking rule. Correctness is optimal cost under the stated assumptions, not minimum expansion count.

---

## 13. R-04 compatibility and metric/provenance constraints

**[Verified project evidence]** R-04 (submitted, not approved) provides the graph/cost representation candidates used here: MultiDiGraph, EPSG:4326 storage/EPSG:32630 metric CRS recommendation, `length_m` primary projected merged geometry, fallback aggregated original unsimplified segment lengths only when merged geometry unavailable with provenance/`length_source`, no endpoint chord for curved/simplified edges, `travel_time_s=length_m/speed_mps`, modelled operating speed separated from legal maxspeed (`R-04:20,76-82,198,259-265,293-301,521-523,694`).

Compatibility rules for B0/B1:
- Use `length_m` for distance objective; `travel_time_s` for travel-time objective. Do not mix unnamed units.
- For projected-Euclidean heuristic certification, edge lengths must be lower-bound-compatible with Euclidean endpoint distance in same CRS. R-04 primary projected merged geometry satisfies the geometric condition when correctly computed.
- Fallback aggregated original unsimplified segment lengths: **cannot be assumed admissibility-safe** until provenance confirms same metric/compatibility; otherwise use `h=0` or reject heuristic certification for affected graph.
- Zero-length edges are invalid under R-04; test fixtures using zero-cost must be labeled non-R-04.
- Parallel edges require edge-key-preserving parent/reconstruction.

---

## 14. Correctness-test cases (Issue #31 item 11)

No tests were run. The following are required/proposed test cases.

| ID | Case | Setup | Expected result |
|---|---|---|---|
| T01 | Known optimal distance (B0-D) | Hand graph with known shortest distance | B0-D returns optimal path/cost. |
| T02 | Known optimal travel time (B0-T) | Hand graph with known shortest travel time | B0-T returns optimal path/cost. |
| T03 | B0/B1 parity (D) | Same graph/objective, admissible+consistent `h_D` | B1-D cost == B0-D cost. |
| T04 | B0/B1 parity (T) | Same graph/objective, admissible+consistent `h_T` | B1-T cost == B0-T cost. |
| T05 | Admissibility (D) | Valid projected fixtures; compute exact remaining distance | `0 <= h_D(n) <= C*_D(n,g)`. |
| T06 | Admissibility (T) | Valid fixtures with enforced `v_max` | `0 <= h_T(n) <= C*_T(n,g)`. |
| T07 | Consistency (D) | Every traversable edge | `h_D(u) <= w_D(u,v)+h_D(v)`. |
| T08 | Consistency (T) | Every traversable edge | `h_T(u) <= w_T(u,v)+h_T(v)`. |
| T09 | Overestimate fails | Scaled/constructed heuristic where `h(n)>C*(n,g)` | Test detects inadmissibility; B1 may return suboptimal route/cost (documented). |
| T10 | Inconsistent admissible heuristic reopens | Example C fixture | Reopening occurs; optimal path returned only with reopen-capable policy. |
| T11 | Equal-cost tie deterministic | Example A with explicit node IDs/order | Same path/metrics across repeated runs. |
| T12 | Parallel edge key preserved | Example D multigraph | Returned path includes selected `(u,v,k)`. |
| T13 | Directed edge only | Edge u->v exists, v->u absent | Reverse path not traversed. |
| T14 | Unreachable goal | Disconnected graph | `NO_PATH`, null path/cost. |
| T15 | Start==goal | same node | SUCCESS, `[start]`, `[]`, cost 0. |
| T16 | Zero-cost cycle (generic only) | cycle with zero costs + path to goal | Terminates; no infinite loop; optimal cost. Labeled non-R-04 if zero-length. |
| T17 | Invalid costs rejected | negative/NaN/inf/missing cost or speed | INVALID_INPUT/quarantine per policy; no silent coercion. |
| T18 | R-04 length validity | zero/negative length | Rejected under R-04 contract. |
| T19 | Reference shortest-path agreement | Same graph/objective/units/edge availability/directed semantics; reference preserves parallel-edge identity or uses an equivalent minimum-edge-per-(u,v) semantics that is explicitly documented as identical to the search semantics | B0 matches reference optimal cost/path policy; B1 matches B0 optimal cost. The test must distinguish a search-algorithm defect from a reference implementation that collapses parallel edges differently, changes edge availability, or uses different numeric comparison policy. |
| T20 | Deterministic reproducibility | identical inputs | identical path, cost, edge keys, metrics. |

Random-graph tests must generate geometry-consistent costs for admissibility/consistency claims (or label counterexample fixtures explicitly).

---

## 15. Worked examples (hand-checked) (supports items 1-9,11)

### Example A — equal-cost tie (distance objective, illustrative)
**Graph:** `S->A=3, A->G=4, S->B=3, B->G=5`. Goal G. All metres.\
**Stable IDs (assumption):** `S < A < B < G` (or equivalent total order). This assumption is required because `S->A` and `S->B` have equal cost.

**UCS trace (B0-D):**
1. Pop S (g=0). Relax A: best_g[A]=3, parent A=(S,A). Relax B: best_g[B]=3, parent B=(S,B).
2. Queue contains A(g=3,id=A), B(g=3,id=B). Pop A by node-id tie-break.
3. Expand A: relax G => best_g[G]=7, parent G=(A,G).
4. Pop B (g=3). Relax G => cand 8 < 7 no.
5. Pop G (g=7), goal. Path `S,A,G`, edges `(S,A),(A,G)`, cost 7.

**A* (B1-D) with admissible h:** `h(S)=5,h(A)=4,h(B)=4,h(G)=0` (all <= true remaining: 7,4,5,0). f-values from S: A gives 3+4=7, B gives 3+4=7. Tie break f then h then node ID: A and B have same f,h; A selected by node ID. Result same optimal path/cost 7.

**Check:** optimal alternatives cost 7 and 8; selected is 7.

### Example B — overestimated heuristic (inadmissible)
**Graph:** `S->A=1, A->G=3, S->G=4.5` (optimal `S->A->G=4`).
**Heuristic:** `h(S)=3.5,h(A)=4 (overestimate; true remaining 3), h(G)=0`.
**A* trace:**
1. Pop S (g=0,f=3.5). Relax A: f=1+4=5. Relax G: f=4.5+0=4.5.
2. Pop G (f=4.5) before A (f=5). Goal expanded, returns `S->G` cost 4.5 (suboptimal).

**Conclusion:** inadmissible heuristic can break optimality.

### Example C — admissible but inconsistent heuristic (reopening)
**Graph:** `S->A=3, S->B=1, B->A=1, A->G=1, B->G=100` (optimal `S->B->A->G=3`).
**Heuristic:** `h(S)=0,h(A)=0,h(B)=2,h(G)=0` (admissible: true remaining 3,1,2,0). Inconsistent on `B->A` because `h(B)=2 <= w(B,A)+h(A)=1+0` is false.

**Trace (A* with reopen-capable policy):**
1. Pop S(g0,f0): discover A(g3,f3), B(g1,f3).
2. Queue A(f3,h0,idA,g3), B(f3,h2,idB,g1). Tie f same, h(A)=0 < h(B)=2 => pop A.
3. Expand A(g3): discover G(g4,f4). expanded_g[A]=3.
4. Pop B(g1,f3): relax A => cand g=2 < best_g[A]=3, so update best_g[A]=2,parent=B,push A(f2,h0,g2). Relax G => cand 101 not better.
5. Queue has A(f2,g2) and G(f4,g4). Pop A(f2,g2). Since g2 < expanded_g[A]=3, **reopen A** (reopenings=1).
6. Expand A(g2): relax G => cand g=3 < 4, update G(g3,f3).
7. Pop G(g3). Goal. Return `S,B,A,G`, cost 3.

**No-reopen variant:** would have skipped step 5 and returned suboptimal `S,A,G` cost 4. This demonstrates why reopening is needed when admissibility holds but consistency does not.

### Example D — parallel directed edges (multigraph)
**Graph:** `S->A (k1)=7`, `S->A (k2)=2`, `A->G (k3)=3`.
Optimal cost 5 via `(S,A,k2),(A,G,k3)`. Parent must store edge key `k2`; storing only node predecessor loses edge identity.

### Example E — zero-cost cycle (generic, non-R-04) and unreachable
**Generic graph:** `S->A=0, A->S=0, A->G=2`, goal G.\
- best_g[S]=0. Expand S: A gets 0.
- Expand A: S candidate 0 < 0 is false (strict improvement), so no cycle churn; G gets 2.
- Expand G: cost 2. No infinite loop.
This is valid for generic non-negative-cost algorithm testing but **not valid R-04 physical edge data** because R-04 requires `length_m > 0`.

**Unreachable:** if G has no incoming path from S, frontier empties => `NO_PATH`.

---

## 16. Objective conflict and matched-controls recommendation (research-only)

### 16.1 Conflict summary (verified)
| Source | Verified statement | Conflict/effect |
|---|---|---|
| Proposal §13.1 | B0/B1 distance-based matrix (`DCIT313_Milestone_2_Proposal.md:606-612`) | Distance framing. |
| Proposal §13.3 | B0 cost “distance (or travel time derived from distance and an assumed speed)” (`624-629`) | Ambiguous objective. |
| Proposal §13.4 | B1 cost distance; heuristic “straight-line distance divided by maximum assumed speed” (`652-657`) | Distance objective + time-like heuristic expression = unit mismatch risk. |
| Proposal §14.1/14.4 | `c(e)=t(e)(1+λr(e))`; `h(n)=haversine(n,goal)/v_max` (`731-775`) | Travel-time/risk-time framing. |
| ALGORITHMS.md | Distance-or-travel-time in matrix; haversine/v_max heuristic; mixed wording (`15-18,42-97`) | Internal ambiguity. |
| Issue #6 | “Use travel time as the cost metric...” | Travel-time B0. |
| Issue #7 | same travel-time cost, haversine/max-speed heuristic | Travel-time B1; also heuristic naming differs from projected-Euclidean recommendation. |
| Issue #12 | additive `c(e,t)=t(e)+λr(e,t)T_ref` | Conflicts with proposal multiplicative formula. |

### 16.2 Matched travel-time controls (recommendation, not approved)
**[Research recommendation]** If P1/P2 are evaluated on travel-time-based risk cost, add matched travel-time controls:

| Method | Objective | Heuristic | Risk | Replanning |
|---|---|---|---|---|
| B0-D | distance | none | no | no |
| B1-D | distance | projected Euclidean (m) | no | no |
| B0-T | travel time | none | no | no |
| B1-T | travel time | distance/v_max (s) | no | no |
| P1-T | approved time+risk cost | compatible lower bound (pending R-07) | yes | no |
| P2-T | same as P1-T | same | yes | yes |

**Advantages:** isolates heuristic and risk/replanning under same base objective. **Disadvantages:** more runs/tests/scope; requires approved speeds/v_max/formula. **Classification:** requires separate group decision (scope/DR-05/DR-07/DR-10 alignment), not a mandatory approved requirement.

---

## 17. Limitations and unresolved decisions

- **Unresolved (DR-05):** project-selected B0/B1 objective (distance vs travel time), heuristic geometry (projected Euclidean vs haversine with proof), reopen policy, stable ID encoding, node-expansion comparison metric, and acceptance of extra T-controls.
- **Unresolved (R-04/DR-04):** R-04 not accepted/approved; no approved numeric speed defaults/caps, `D_max_m`, component policy, or fallback metric-compatibility certification procedure.
- **Unresolved (R-07/DR-07):** P1 formula (multiplicative vs additive), parameter/risk definitions, and resulting heuristic lower bound.
- **Unresolved (docs/issues):** Issue #6/#7/ALGORITHMS/proposal harmonization after decision.
- No implementation/tests run; no empirical Alajo/OSM performance claim; no handbook compliance claim.

---

## 18. References (Issue #31 item 12)

### Source-to-claim mapping (what each source is used for)
| Source | Used for in this report | Not used as authority for |
|---|---|---|
| [Dijkstra] | Primary historical/algorithmic reference for shortest-path problem with non-negative edge lengths and Dijkstra-style shortest-path foundation. | A* heuristic theory, NetworkX implementation details, CRS/projection properties. |
| [Hart] | Primary theoretical reference for A* (`f=g+h`), admissibility/optimality under stated conditions, and consistency/monotonicity discussion relevant to reopening. | Dijkstra priority-queue implementation bounds, NetworkX APIs, CRS/projection properties. |
| [CLRS] | Authoritative textbook reference for Dijkstra/shortest-path definitions, priority-queue/decrease-key vs heap usage, and applicable complexity discussion. | A* theorem proof text beyond general search context; no page/chapter numbers claimed. |
| [AIMA] | Authoritative textbook reference for A* admissibility/consistency/search-behaviour concepts (Chapter 3/4 TOC confirmed on official site). | Dijkstra original proof, NetworkX implementation details, CRS/projection properties. |
| [NX-MDG] | NetworkX `MultiDiGraph` directed multigraph/parallel-edge representation (edge keys). | Shortest-path optimality theorems, CRS/projection properties. |
| [NX-SP] | NetworkX shortest-path algorithm API/reference context (used only as implementation/reference check context). | Mathematical admissibility/consistency proofs; not used as a routing engine. |
| [PROJ] | PROJ projections/coordinate-operations reference context for projection/CRS claims. | Algorithmic optimality theorems; not used as evidence of Alajo-specific ground-distance accuracy. |

Mathematical proofs in this report are **derivations from stated assumptions** and are supported by cited algorithmic sources where indicated; they are not claimed as direct quotations from sources.

### Algorithmic/academic references
- [Dijkstra] Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik*, 1(1), 269–271. https://doi.org/10.1007/BF01386390 (accessed 2026-12-29).
- [Hart] Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A Formal Basis for the Heuristic Determination of Minimum Cost Paths. *IEEE Transactions on Systems Science and Cybernetics*, 4(2), 100–107. https://doi.org/10.1109/TSSC.1968.300136 (accessed 2026-12-29).
- [CLRS] Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press. ISBN 978-0-262-04630-5. Official publisher record: https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/ (access attempted 2026-12-29; direct page access returned HTTP 403 in this environment, but URL is the official MIT Press publisher record for this title/edition). Used for shortest-path/Dijkstra/priority-queue/complexity definitions; no page numbers or quotations invented.
- [AIMA] Russell, S. J., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th US ed.). Pearson. Official author site: https://aima.cs.berkeley.edu/ (accessed 2026-12-29; table of contents confirms Chapter 3 “Solving Problems by Searching” and Chapter 4 “Search in Complex Environments”). Used for A* admissibility/consistency/search behaviour concepts; no page numbers or quotations invented.

### Authoritative technical references
- [NX-MDG] NetworkX Developers. *MultiDiGraph — NetworkX 3.5 documentation*. https://networkx.org/documentation/stable/reference/classes/multidigraph.html (accessed 2026-12-29). Used for directed multigraph/parallel-edge key representation.
- [NX-SP] NetworkX Developers. *Shortest Paths — NetworkX 3.5 documentation*. https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html (accessed 2026-12-29). Used as reference-algorithm context only (not a runtime routing engine).
- [PROJ] PROJ contributors. *Coordinate operations / projections — PROJ documentation*. https://proj.org/en/stable/operations/projections/ (accessed 2026-12-29). Used for projection/coordinate-operation reference context; no Alajo-specific ground-truth distance claim.

### Project references (verified local/GitHub)
- `docs/ALGORITHMS.md`
- `docs/DCIT313_Milestone_2_Proposal.md`
- `FLOODROUTE_RESEARCH_DECISION_REGISTER.md`
- `research/submissions/R-04_Road_Network_Graph_Modelling_Travel_Time_and_Spatial_Data.md`
- GitHub Issue #31: https://github.com/NANAOBENG1234/FloodRoute/issues/31
- GitHub Issues #6, #7, #8, #9, #12 (live bodies inspected 2026-12-29 via `gh issue view`)

---

## 19. Research conclusion (not approval)

**[Derived result]** B0/B1 can be specified rigorously for either distance or travel-time objectives, provided costs/heuristics/units are consistent and the heuristic lower-bound assumptions are proven for the selected graph metric. The project must first resolve DR-05 objective/heuristic decisions and reconcile conflicting docs/issues; R-04 remains submitted/not approved; R-07 remains responsible for P1 cost-formula selection.

**Research acceptance is not technical approval.** No DR-05 decision is approved by this draft.