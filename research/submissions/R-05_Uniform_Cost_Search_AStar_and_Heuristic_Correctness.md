# R-05 — Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute

**Project:** DCIT313 FloodRoute — DCIT 313, University of Ghana\
**Related issue:** [#31 — Research Uniform-Cost Search, A* and Heuristic Correctness for FloodRoute](https://github.com/NANAOBENG1234/FloodRoute/issues/31)\
**Repository:** `NANAOBENG1234/FloodRoute`\
**Research branch examined:** `chore/development-foundation`\
**Report status:** Submitted and accepted by the group leader after final technical correction\
**Research status:** ACCEPTED — research specification only; no project-wide algorithm decision approved\
**Decision status:** NO project-wide algorithm decision approved by this report

> **Scope and non-approval notice:** This is a research specification and recommendation report. It does **not** implement B0/B1/P1/P2, modify source code/tests/configuration, modify implementation issues, acquire OSM/DEM/hydrological data, run external routing/geocoding/Overpass/runtime geographic APIs, or read hidden simulation ground truth. Issue #31 is the submission/review record for this report; its submission comment and closure do not approve any project-wide algorithm choice. R-04 research acceptance is acknowledged below, but it does **not** automatically approve every R-04 technical recommendation or DR-04 decision. No DR-05 decision is made or assumed. Only an explicit group decision recorded in `FLOODROUTE_RESEARCH_DECISION_REGISTER.md` can approve a project-wide decision.

**Evidence labels used:** **[Verified project evidence]** = directly stated in inspected FloodRoute files/issues on 2026-12-30 (unless an earlier source date is stated). **[Verified external evidence]** = directly supported by an accessed primary/authoritative source cited in this report. **[Established algorithm result]** = standard result supported by cited algorithm literature. **[Derived result]** = mathematical conclusion derived in this report from stated assumptions. **[Illustrative example]** = hand-built example, not Alajo/OSM measurement. **[Research recommendation]** = proposed direction for group review. **[Unresolved decision]** = requires explicit group approval.

---

## 0. Explicit cross-reference to Issue #31 required submission items

Issue #31 requires 12 submission items and additional acceptance criteria. This table maps each required item to the section(s) where it is addressed.

| Issue #31 required item | Report section(s) | Notes |
|---|---|---|
| 1. B0 definition | §5 (B0 definition); graph/cost assumptions §3; objective alternatives §4; no-path behaviour §10 | B0-D and B0-T are both fully defined; project selection pending DR-05. |
| 2. B1 definition | §6 (B1 definition); objective alternatives §4; heuristic derivation §8 | B1-D and B1-T are both fully defined; project selection pending DR-05. |
| 3. Pseudocode for both | §7 (shared validation, UCS/B0 pseudocode, A*/B1 baseline + defensive variant, reconstruction) | Includes validation, stale-entry handling, reopening policy distinction, reconstruction, no-path, start==goal. |
| 4. Cost-function definitions | §3.4 (path-cost definition), §4.1–§4.2 (distance/time edge and path costs), §4.4 (P1/R-07 boundary) | Units and comparability conditions stated. |
| 5. Heuristic derivation | §8.1-§8.4 (distance and travel-time heuristics) | Derivation tied to R-04 geometry assumptions and speed-bound assumptions. |
| 6. Admissibility explanation | §8.5, §8.7, §8.9 | Proofs + failure condition/counterexample. |
| 7. Consistency explanation | §8.6, §8.8, §8.9 | Proofs + distinction from admissibility + reopening implication. |
| 8. Deterministic tie-breaking proposal | §9 | Stable node/edge IDs, canonical normalization, queue keys, edge iteration order, equal-cost policy. |
| 9. No-path behaviour | §10 | Explicit `NO_PATH` result, start==goal, unreachable, invalid/numeric/internal error handling boundary. |
| 10. Complexity discussion | §12 | Indexed decrease-key heap, lazy duplicate-entry heap, consistent/inconsistent A*, validation pass, edge-instance counts. |
| 11. Correctness-test cases | §14 | Hand fixtures, reference checks, admissibility/consistency, reopening, ties, parallel edges, zero-cost cycle, invalid costs, unreachable, determinism. |
| 12. References | §18 | Dijkstra, Hart-Nilsson-Raphael, CLRS, AIMA, NetworkX, PROJ, project sources. |

**Issue #31 acceptance-criteria status at final submission:** criteria 1-9 and 11 are addressed as research content with explicit pending decisions where required. Criterion 10 is satisfied by the submission comment linking this report and summarising its findings, recommendation and remaining uncertainties.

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

**[Verified project evidence, updated 2026-12-30]** R-04 research was accepted through the group-leader acceptance comment on [Issue #30](https://github.com/NANAOBENG1234/FloodRoute/issues/30#issuecomment-8195904995) (29 December 2026). That acceptance closes the R-04 research review; it does **not** mean every technical recommendation was approved or that DR-04 decisions were all recorded. The decision register and R-04 report header were reconciled on 30 December 2026 to record R-04 research acceptance; the individual technical decisions in DR-04 remain pending. For this report, R-04 recommendations are accepted research inputs, while individual technical choices remain subject to explicit project decisions.

---

## 2. Scope, boundaries, and evidence rules

### 2.1 Scope
This report covers: B0 UCS definition; B1 A* definition; distance and travel-time cost alternatives; heuristic derivation/admissibility/consistency; reopening; deterministic tie-breaking; route reconstruction; no-path/invalid-input behaviour; complexity; worked examples; correctness tests; R-04 compatibility; and Issue #6/#7/#12 conflict documentation.

### 2.2 Boundaries (not done)
No algorithms/tests/source code/configuration were implemented and no datasets were acquired. Issue #31 is used only for this report's submission/review comment and closure; no implementation issue, other research issue, project document, or decision-register entry is changed by this report. No external routing/geocoding/Overpass/runtime geographic API calls were made. No hidden simulation ground truth was used. No DR-05 decision is made or assumed.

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

### 2.4 R-04 status (verified update)
**[Verified project evidence, 2026-12-30]** R-04 research was accepted by the group leader in the [acceptance comment on Issue #30](https://github.com/NANAOBENG1234/FloodRoute/issues/30#issuecomment-8195904995) on 29 December 2026. This means the R-04 research package is accepted; it does **not** automatically approve every technical recommendation or resolve every DR-04 choice. The decision register (`FLOODROUTE_RESEARCH_DECISION_REGISTER.md`) and R-04 report header were reconciled on 30 December 2026 to record research acceptance; R-04 technical choices remain separately pending. R-05 relies on R-04's accepted research findings while continuing to label unapproved technical choices as unresolved.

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
- for travel-time objective, `speed_mps > 0`, `length_m > 0`, and `travel_time_s` is finite, strictly positive, and consistent with `length_m / speed_mps` under the explicitly documented numeric comparison policy.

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
- Returns route, total cost, edge keys, and metrics (see §7.1, §12.2, §14).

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

### 7.1 Shared validation, heuristic validation, and result contract

**Shared graph/query validation (applies to UCS and A*)** — validates graph/query/objective inputs only; no heuristic-specific conditions.

```text
VALIDATE_QUERY(G, start, goal, objective, numeric_policy):
    if start not in G or goal not in G:
        return INVALID_INPUT(reason="start_or_goal_not_in_graph")
    if objective not in {DISTANCE, TRAVEL_TIME}:
        return INVALID_INPUT(reason="invalid_objective")
    for each traversable edge e=(u,v,k) in G:
        if edge identity invalid or endpoint missing:
            return INVALID_INPUT(reason="invalid_edge_identity")
        cost = objective_cost(e, objective)
        if cost is missing or not finite or cost < 0:
            return INVALID_INPUT(reason="invalid_edge_cost")
        if objective == DISTANCE:
            if length_m(e) is missing or not finite or length_m(e) <= 0:
                return INVALID_INPUT(reason="invalid_length_m")
        if objective == TRAVEL_TIME:
            if length_m(e) is missing or not finite or length_m(e) <= 0:
                return INVALID_INPUT(reason="invalid_length_m")
            if speed_mps(e) is missing or not finite or speed_mps(e) <= 0:
                return INVALID_INPUT(reason="invalid_speed_mps")
            if travel_time_s(e) is missing or not finite or travel_time_s(e) <= 0:
                return INVALID_INPUT(reason="invalid_travel_time_s")
            expected_time = length_m(e) / speed_mps(e)
            if not is_finite(expected_time) or expected_time <= 0:
                return INVALID_INPUT(reason="invalid_derived_travel_time_s")
            if not travel_times_match(travel_time_s(e), expected_time, numeric_policy):
                return INVALID_INPUT(reason="travel_time_length_speed_mismatch")
            # travel_times_match must use the documented numeric policy; this report selects no epsilon/tolerance.
    return OK
```

**B1-specific heuristic validation (only when running A*)** — validates selected heuristic preconditions; does **not** by itself prove admissibility/consistency.

```text
VALIDATE_ASTAR_HEURISTIC(h, start, goal, objective, mode, graph_metadata, numeric_policy):
    # mode in {CONSISTENT_BASELINE, DEFENSIVE_ADMISSIBLE_INCONSISTENT}
    if h is NONE: return INVALID_INPUT(reason="missing_heuristic")
    hs = h(start); hg = h(goal)
    if not is_finite(hs) or hs < 0: return INVALID_INPUT(reason="invalid_h_start")
    if not is_finite(hg) or hg < 0: return INVALID_INPUT(reason="invalid_h_goal")
    if hg != 0: return INVALID_INPUT(reason="heuristic_goal_not_zero")
    if objective == DISTANCE and heuristic_uses_projected_euclidean(h):
        require_metric_provenance_compatible_with_projected_euclidean(graph_metadata)  # see §8.5/§13
        # If provenance is incompatible/unknown: INVALID_INPUT or disable heuristic (do not certify admissibility)
    if objective == TRAVEL_TIME and heuristic_uses_distance_over_vmax(h):
        require_genuine_enforced_vmax(graph_metadata)  # see §8.7
        if v_max missing/not finite/not > 0: return INVALID_INPUT(reason="invalid_vmax")
    if heuristic_is_zero(h):
        # h=0 is admissible/consistent for non-negative costs; no metric-provenance/v_max requirement.
        pass
    # Mathematical admissibility/consistency remain preconditions established by proof/test evidence,
    # not by this runtime input-validation step.
    return OK
```

*Notes:* UCS does **not** call `VALIDATE_ASTAR_HEURISTIC` and does not require heuristic metric provenance or `v_max`. A* must check `h(start)` before computing `f(start)` and must check every subsequently evaluated `h(v)` before using it.

**Result/error contract (all searches):**
```text
Result = {
  status: SUCCESS | NO_PATH | INVALID_INPUT | NUMERIC_ERROR | INTERNAL_ERROR,
  reason: string|null,             # e.g. destination_unreachable, invalid_edge_cost, numeric_overflow, broken_parent_chain
  path_nodes: [...],
  path_edge_keys: [(u,v,k), ...],
  total_cost: number|null,
  objective: DISTANCE|TRAVEL_TIME,
  goal_pops: int,                  # goal-pop events (separately recorded)
  nodes_expanded_total: int,       # non-goal expansion events including reopenings; excludes goal pops
  nodes_expanded_unique: int,      # distinct non-goal nodes expanded at least once
  reopenings: int,                 # expansion events after a node's first expansion
  queue_pops: int,                 # all heap pops including stale entries and goal pop
  stale_entries_skipped: int
}
```

**Error-handling rule (explicit):** non-finite/malformed input => `INVALID_INPUT`. Finite inputs whose accumulated sum/heuristic sum becomes non-finite => `NUMERIC_ERROR`. Broken parent chain/impossible invariant/reconstruction mismatch => `INTERNAL_ERROR`. Unreachable goal after frontier exhaustion => `NO_PATH`. Pseudocode returns these results; it must not silently coerce, clamp, wrap, or fall back.

### 7.2 UCS / B0 pseudocode

```text
UNIFORM_COST_SEARCH(G, start, goal, objective, numeric_policy):
    vq = VALIDATE_QUERY(G, start, goal, objective, numeric_policy)
    if vq is not OK: return vq

    if start == goal:
        return SUCCESS(path=[start], edges=[], total_cost=0,
                       goal_pops=0, nodes_expanded_total=0, nodes_expanded_unique=0,
                       reopenings=0, queue_pops=0, stale_entries_skipped=0)

    best_g = empty map (default +inf)
    parent = empty map (default NONE)   # parent[v] = (u,v,k)
    expanded_g = empty map (default +inf)
    pq = empty min-heap
    next_seq = 0

    best_g[start] = 0
    push pq (g=0, node_id=stable_node_id(start), seq=next_seq); next_seq += 1
    # payload carried by node_id lookup (no raw node object in comparison key)

    queue_pops = stale_skips = goal_pops = expansions_total = reopenings = 0
    expanded_unique = empty set

    while pq not empty:
        (g_u, node_id_u, _) = pop_min(pq); queue_pops += 1
        u = NODE_BY_ID(node_id_u)

        if g_u != best_g[u]: stale_skips += 1; continue
        if expanded_g[u] <= g_u: stale_skips += 1; continue

        if u == goal:
            goal_pops += 1
            return RECONSTRUCT(G, start, goal, parent, best_g[goal], objective, metrics, numeric_policy)

        # non-goal expansion event
        if expanded_g[u] != +inf: reopenings += 1   # should not occur for valid non-negative UCS
        expanded_g[u] = g_u; expansions_total += 1; expanded_unique.add(u)

        for each edge e=(u,v,k) in OUTGOING_EDGES_STABLE(G,u):
            cost = objective_cost(e, objective)  # already validated finite, >=0
            if cost is missing or not is_finite(cost) or cost < 0:
                return INVALID_INPUT(reason="invalid_edge_cost")
            cand = g_u + cost
            if not is_finite(cand):
                return NUMERIC_ERROR(reason="accumulated_cost_overflow", edge=(u,v,k))
            if cand < best_g[v]:                 # strict improvement only
                best_g[v] = cand
                parent[v] = (u,v,k)
                push pq (cand, stable_node_id(v), next_seq); next_seq += 1

    return NO_PATH(reason="destination_unreachable", metrics...)
```

*Note:* For standard non-negative UCS, reopening should not occur (`reopenings == 0`). A goal pop is not counted as an expansion event.

### 7.3 A* / B1 pseudocode (baseline and defensive variant)

**A* baseline (B1, certified-consistent heuristic, no-reopen closed set) — aligns with Issue #7 expectation when consistency is certified.**

```text
A_STAR_CONSISTENT_BASELINE(G, start, goal, objective, h, numeric_policy):
    vq = VALIDATE_QUERY(G, start, goal, objective, numeric_policy)
    if vq is not OK: return vq
    vh = VALIDATE_ASTAR_HEURISTIC(h, start, goal, objective,
                                  CONSISTENT_BASELINE, graph_metadata(G), numeric_policy)
    if vh is not OK: return vh
    # admissibility/consistency are mathematical preconditions established by proof/test evidence,
    # not by runtime validation alone.

    if start == goal:
        return SUCCESS(path=[start], edges=[], total_cost=0,
                       goal_pops=0, nodes_expanded_total=0, nodes_expanded_unique=0,
                       reopenings=0, queue_pops=0, stale_entries_skipped=0)

    best_g = empty map (default +inf)
    parent = empty map (default NONE)      # parent[v] = (u,v,k)
    expanded_g = empty map (default +inf)
    pq = empty min-heap
    next_seq = 0

    best_g[start] = 0
    h0 = h(start)
    if not is_finite(h0) or h0 < 0: return INVALID_INPUT(reason="invalid_h_start")
    f0 = 0 + h0
    if not is_finite(f0): return NUMERIC_ERROR(reason="f_overflow_at_start")
    push pq (f=f0, h=h0, node_id=stable_node_id(start), g=0, seq=next_seq); next_seq += 1

    queue_pops = stale_skips = goal_pops = expansions_total = reopenings = 0
    expanded_unique = empty set

    while pq not empty:
        (f_u, h_u, node_id_u, g_u, _) = pop_min(pq); queue_pops += 1
        u = NODE_BY_ID(node_id_u)

        if g_u != best_g[u]: stale_skips += 1; continue
        if expanded_g[u] != +inf:
            # Closed node under certified-consistent baseline: do not reopen.
            # A strictly better g would indicate an invariant/diagnostic failure.
            if g_u < expanded_g[u]:
                return INTERNAL_ERROR(reason="closed_node_better_g_in_consistent_mode", node=u)
            stale_skips += 1; continue

        if u == goal:
            goal_pops += 1
            return RECONSTRUCT(G, start, goal, parent, best_g[goal], objective, metrics, numeric_policy)

        # non-goal expansion event
        expanded_g[u] = g_u; expansions_total += 1; expanded_unique.add(u)

        for each edge e=(u,v,k) in OUTGOING_EDGES_STABLE(G,u):
            cost = objective_cost(e, objective)
            if cost is missing or not is_finite(cost) or cost < 0:
                return INVALID_INPUT(reason="invalid_edge_cost")
            cand = g_u + cost
            if not is_finite(cand):
                return NUMERIC_ERROR(reason="accumulated_cost_overflow", edge=(u,v,k))
            if cand < best_g[v]:                 # strict improvement only
                hv = h(v)
                if not is_finite(hv) or hv < 0:
                    return INVALID_INPUT(reason="invalid_h_value", node=v)
                fv = cand + hv
                if not is_finite(fv):
                    return NUMERIC_ERROR(reason="f_overflow", node=v)
                # Commit the relaxation only after cand, h(v), and f(v) are valid.
                best_g[v] = cand
                parent[v] = (u,v,k)
                push pq (f=fv, h=hv, node_id=stable_node_id(v), g=cand, seq=next_seq); next_seq += 1

    return NO_PATH(reason="destination_unreachable", metrics...)
```

**Defensive A* variant (admissible but possibly inconsistent heuristic; requires separate approval) — not the Issue #7 baseline.**

```text
A_STAR_DEFENSIVE_REOPEN(G, start, goal, objective, h, numeric_policy):
    # Same explicit inputs as baseline: G, start, goal, objective, h, numeric_policy.
    # Same validation/start checks as baseline, except mode=DEFENSIVE_ADMISSIBLE_INCONSISTENT.
    # ... (same initial setup) ...

    while pq not empty:
        (f_u, h_u, node_id_u, g_u, _) = pop_min(pq); queue_pops += 1
        u = NODE_BY_ID(node_id_u)

        if g_u != best_g[u]: stale_skips += 1; continue
        if g_u >= expanded_g[u]: stale_skips += 1; continue  # allows reopen only when strictly better g

        if u == goal:
            goal_pops += 1
            return RECONSTRUCT(G, start, goal, parent, best_g[goal], objective, metrics, numeric_policy)

        # non-goal expansion event (may be a reopening)
        if expanded_g[u] != +inf: reopenings += 1
        expanded_g[u] = g_u; expansions_total += 1; expanded_unique.add(u)

        # For each outgoing edge, apply the exact baseline relaxation order: validate cost; compute finite cand; if strictly better, validate finite non-negative h(v) and finite f=cand+h(v); only then update best_g/parent and push. Never mutate state before all candidate values pass validation.

    return NO_PATH(reason="destination_unreachable", metrics...)
```

*Defensive-variant note:* this mode is only for an admissible-but-inconsistent heuristic and only if separately approved. It may change expansion metrics (`reopenings > 0`, `nodes_expanded_total` may exceed `nodes_expanded_unique`) and is not claimed as Issue #7-approved. Example C demonstrates why it is needed for admissible-but-inconsistent cases.

### 7.4 Route reconstruction

```text
RECONSTRUCT(G, start, goal, parent, total_cost, objective, metrics, numeric_policy):
    if start == goal:
        return SUCCESS(path=[start], edges=[], total_cost=0, metrics...)
    if parent[goal] == NONE:
        return INTERNAL_ERROR(reason="missing_parent_for_goal", metrics...)
    nodes_rev = [goal]
    edges_rev = []
    cur = goal
    seen = empty set
    while cur != start:
        if cur in seen:
            return INTERNAL_ERROR(reason="cycle_in_parent_chain", node=cur, metrics...)
        seen.add(cur)
        p = parent[cur]
        if p == NONE:
            return INTERNAL_ERROR(reason="broken_parent_chain", node=cur, metrics...)
        (u,v,k) = p
        if v != cur:
            return INTERNAL_ERROR(reason="parent_edge_target_mismatch", edge=(u,v,k), node=cur, metrics...)
        if u is not the recorded predecessor of v or edge (u,v,k) does not exist or is not traversable in G:
            return INTERNAL_ERROR(reason="reconstruction_edge_missing_or_source_mismatch", edge=(u,v,k), metrics...)
        edges_rev.append((u,v,k))
        nodes_rev.append(u)
        cur = u
    reverse nodes_rev, edges_rev
    if nodes_rev is empty or nodes_rev[0] != start or nodes_rev[last] != goal:
        return INTERNAL_ERROR(reason="reconstruction_endpoints_mismatch", metrics...)
    if not consecutive_edges_connect(nodes_rev, edges_rev):
        return INTERNAL_ERROR(reason="reconstruction_not_connected", metrics...)
    cost_sum = sum(objective_cost(e, objective) for e in edges_rev)
    if not is_finite(cost_sum):
        return INTERNAL_ERROR(reason="reconstruction_cost_non_finite", metrics...)
    if not costs_match(cost_sum, total_cost, numeric_policy):
        return INTERNAL_ERROR(reason="reconstruction_cost_mismatch", metrics...)
    return SUCCESS(path_nodes=nodes_rev, path_edge_keys=edges_rev, total_cost=total_cost, metrics...)
```

*Error classification:* reconstruction failures indicate broken internal invariants/data corruption and are returned as `INTERNAL_ERROR` (not `INVALID_INPUT`).

### 7.5 Numeric/floating-point and overflow policy (no invented tolerance)
- Queue stale-entry check uses exact equality against the stored `best_g`/queued `g` value that was inserted (same value object/value representation).
- Independent recomputation/checks (e.g., route-cost sum verification) must use a documented numeric policy selected before implementation (exact rational/decimal where feasible, or explicit epsilon documented in config/tests). This report does not invent epsilon/tolerance values.
- Cost inputs must be finite numbers; NaN/inf are invalid (`INVALID_INPUT`). The numeric policy must be supplied explicitly to query validation and reconstruction; its comparison rule must be documented and selected before implementation. This report specifies no epsilon/tolerance. `travel_times_match(actual, expected, numeric_policy)` and `costs_match(actual, expected, numeric_policy)` are policy-governed comparisons.
- **Accumulated-cost overflow:** individually finite edge costs do not guarantee that an accumulated sum remains finite/representable. If `g_u + edge_cost`, `cand + h(v)`, or any accumulated cost/heuristic sum becomes non-finite (overflow/inf/NaN), the search must not silently enqueue or accept that value. The run must return `NUMERIC_ERROR` with offending context (node/edge). No silent clamp, wrap, or fallback is permitted.
- Candidate/`f` validation occurs before mutating `best_g`, `parent`, or pushing to the priority queue.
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

1. **Stable node ID (`node_id`):** every node has a unique, canonical, mutually comparable stable ID. Before comparison, node IDs must be normalized into a canonical comparable form (e.g., integer, or canonical string/tuple with explicit type/tag). No raw node object may be used as a comparison key.
2. **Canonical edge-key normalization:** MultiDiGraph edge keys (`k`) and any optional source-edge identifiers must be normalized into a deterministic comparable representation before ordering (e.g., a tagged tuple such as `("int", 0)` / `("str", "a")`, or another fully specified canonical encoding). The original edge identity `(u,v,k)` is preserved separately for parent/reconstruction; normalized keys are for ordering only.
3. **Optional source-edge identifier fallback:** if `source_edge_id_or_osmid` is absent, use an explicit deterministic fallback value (e.g., `("missing", "")`) in the same normalized field position. Do not invent OSM IDs or graph values.
4. **Stable edge iteration:** outgoing edges from `u` are iterated in ascending lexicographic order of `(node_id(v), normalized_edge_key, normalized_source_edge_id_or_fallback)` where `normalized_edge_key` preserves the original key identity. This total order must be fully specified before implementation and must be deterministic across repeated graph construction from identical input data.
5. **Insertion sequence (`seq`):** a monotonically increasing integer assigned once per heap push (`seq = next_seq; next_seq += 1`, starting at 0). `seq` is a deterministic anti-fallthrough guard only; it must not replace semantic ordering (`g`/`f`/`h`/`node_id`). For a single run with fixed push order, `seq` is deterministic.
6. **B0 queue key (exact):** `(g, node_id, seq)` — meaning `(accumulated_cost, stable_node_id, insertion_sequence)`. Payload carried separately by node ID lookup. Heap must never compare raw node objects.
7. **B1 queue key (exact):** `(f, h, node_id, g, seq)` — meaning `(total_estimate, heuristic, stable_node_id, accumulated_cost, insertion_sequence)`. Payload carried separately by node ID lookup. Heap must never compare raw node objects.
8. **No raw-object fallthrough:** Python heap tuples must never reach an arbitrary node/edge object comparison. All comparison fields must be mutually comparable normalized values; `seq`/`node_id` prevent fallthrough.
9. **Strict improvement only:** update predecessor only when `cand < best_g[v]`. Equal-cost alternatives must not overwrite the existing predecessor unless an explicitly documented policy requires it (no such policy is approved).
10. **Parallel edges:** predecessor stores the actual selected edge identity `(u,v,k)`. Route reconstruction validates that edge `(u,v,k)` exists, is traversable, and connects the reconstructed path.
11. **Floating-point comparisons:** use documented numeric policy (§7.5); do not invent hidden epsilon.

This makes results reproducible for identical graph, costs, heuristic, IDs, and policy.

---

## 10. No-path behaviour and edge cases (Issue #31 item 9)

### 10.1 No path
If the frontier is exhausted before the goal is popped with current best cost, return:
`status=NO_PATH`, `reason="destination_unreachable"`, `path_nodes=null`, `path_edge_keys=null`, `total_cost=null`, plus metrics.

### 10.2 Start equals goal
Return `SUCCESS` with `path_nodes=[start]`, `path_edge_keys=[]`, `total_cost=0`, `goal_pops=0`, and zeroed expansion metrics.

### 10.3 Invalid input
Return `INVALID_INPUT` (with reason) for missing/malformed start/goal, missing node, invalid edge identity, NaN/inf/negative cost, missing required speed/length, incompatible units, invalid heuristic input (`h` missing, `h(start)`/`h(goal)`/`h(v)` non-finite or negative, `h(goal)!=0`), or missing metric provenance/`v_max` when the selected heuristic mode requires it. UCS does not require heuristic metric provenance or `v_max`. No silent coercion.

### 10.4 Numeric error
Return `NUMERIC_ERROR` (with reason/context) when finite inputs produce a non-finite accumulated sum or heuristic sum (`g_u + cost`, `cand + h(v)`, or `f0` overflow/NaN/inf). Do not enqueue/accept/mutate state with the invalid value.

### 10.5 Internal error
Return `INTERNAL_ERROR` (with reason/context) for broken parent chain, cycle in parent chain, missing reconstruction edge, endpoint/connectivity mismatch, reconstruction cost mismatch, or an impossible invariant violation (e.g., better `g` observed for a closed node in certified-consistent baseline mode). Reconstruction/invariant failures are not user-input errors.

### 10.6 Unreachable after closures/risk (future P1/P2 context)
For B0/B1 on static traversable graph: unreachable means no traversable directed path. For future P1/P2, blocked/impassable edges must be represented by explicit availability/risk policy; this is outside B0/B1 but must not leak as “infinite cost edge” ambiguity.

### 10.7 Parallel edges
All outgoing edge instances are considered. Predecessor stores edge key `(u,v,k)`.

### 10.8 Zero-cost/zero-length
**[Verified project evidence]** R-04 requires `length_m > 0` for valid FloodRoute edges (`R-04:76,293-301,521`). Therefore zero-length/zero-travel-time physical road edges are not valid under current R-04 contract. Zero-cost edges may be used only in generic algorithm-correctness fixtures and must be labeled non-R-04-compliant.

---

## 11. Reopening policy (correction)

**[Verified project evidence]** Issue #7 states: “With a consistent heuristic, do not reopen closed nodes; document why.” (`gh issue view 7`). It also states: “A* expands no more nodes than B0 on the fixture set.” (`gh issue view 7`). Issue #7 does **not** define whether “expands nodes” means total expansion events (including reopenings) or unique nodes expanded.

**[Established algorithm result / derived]** With a consistent heuristic and non-negative edge costs, the first expansion of a node occurs with optimal `g(n)`; therefore reopening is unnecessary [Hart][AIMA][CLRS]. Proof sketch: consistency gives nondecreasing `f` along paths and ensures any later dequeued entry for an expanded node cannot have lower `g`.

### 11.1 Baseline B1 mode (certified-consistent heuristic; Issue #7-aligned)

- Assumes a certified consistent heuristic (and admissibility, since consistency + `h(goal)=0` implies admissibility under non-negative costs) plus non-negative finite edge costs.
- Uses a closed-set/no-reopen policy: once a node is expanded (non-goal expansion event), it is closed and must not be reopened.
- A later stale/duplicate queue entry for a closed node is skipped.
- If a strictly better `g` for an already-closed node is observed despite the certified-consistency precondition, the run must return `INTERNAL_ERROR` (invariant/diagnostic failure). The baseline must not silently switch to reopen mode.
- Why this is safe: under consistency, the first expansion gives optimal `g`; no later better path exists.

### 11.2 Defensive alternative (admissible but possibly inconsistent heuristic; separate approval required)

- **Not the Issue #7 baseline.** This report does not claim Issue #7 has approved this mode.
- May be used only when the heuristic is admissible but consistency cannot be certified, and only if separately approved.
- Permits reopening only when a strictly lower `g` is found for a previously expanded node (`cand_g < expanded_g[node]`).
- Requires explicit metric reporting because it changes expansion counts (`reopenings` may be > 0; `nodes_expanded_total` may exceed `nodes_expanded_unique`).
- Example C demonstrates why reopening is necessary for an admissible but inconsistent heuristic.

### 11.3 Issue #7 expansion-count interpretation (unresolved; no project decision)

- “Expansion” may be interpreted as a **total non-goal expansion event** (including reopenings) or as a **unique non-goal node expanded**. This report does not present either interpretation as already approved.
- **[Research recommendation / proposed primary metric for evaluation, subject to confirmation against Issue #7's intended meaning]:** report `nodes_expanded_total` (non-goal expansion events, including reopenings; excludes goal pops) as the primary comparison metric, and also report `nodes_expanded_unique`, `reopenings`, `queue_pops`, `stale_entries_skipped`, and `goal_pops`.
- For certified-consistent no-reopen baseline, `reopenings == 0` and `nodes_expanded_total == nodes_expanded_unique`.
- **[Derived result]** A* is not universally guaranteed to expand fewer nodes than UCS on every graph or under every tie-breaking rule. Theoretical properties (optimality under admissibility; consistency/no-reopen sufficiency) must be separated from the project’s empirical fixture acceptance criterion. This clarification does not weaken A* correctness requirements.

---

## 12. Complexity and expansion metrics (Issue #31 item 10)

### 12.1 Definitions
Let `|V|` be number of nodes and `|E|` number of directed edge instances (including parallel edges). Let `b` be max out-degree.

### 12.2 Metrics (separately defined)

- **Queue pops (`queue_pops`):** number of heap pop operations, including stale entries and goal pops.
- **Goal pops (`goal_pops`):** number of times a goal node is popped as the current best-cost entry and accepted for solution return (normally 0 or 1 per query).
- **Stale entries skipped (`stale_entries_skipped`):** popped entries discarded because `g_u != best_g[u]` or because the node is already closed/not reopen-eligible under the active policy.
- **Total expansion events (`nodes_expanded_total`):** count of **non-goal** expansion events (a valid non-goal pop followed by outgoing-edge processing), including reopenings. This excludes goal pops.
- **Unique nodes expanded (`nodes_expanded_unique`):** number of distinct **non-goal** nodes expanded at least once.
- **Reopenings (`reopenings`):** non-goal expansion events after a node's first expansion.

**[Verified project evidence]** Issue #7 states “A* expands no more nodes than B0 on the fixture set.” This wording does not itself define whether “expands nodes” means total non-goal expansion events (including reopenings) or unique non-goal nodes expanded. **[Unresolved decision]** The binding Issue #7 interpretation requires group/project confirmation.

**[Research recommendation / proposed primary metric for evaluation, subject to confirmation against Issue #7's intended meaning]:** report `nodes_expanded_total` (non-goal expansion events, including reopenings; excludes goal pops) as the primary comparison metric, and also report `nodes_expanded_unique`, `reopenings`, `queue_pops`, `stale_entries_skipped`, and `goal_pops`. Do not present this as an already approved project decision.

For certified-consistent no-reopen baseline, `reopenings == 0` and `nodes_expanded_total == nodes_expanded_unique`. For an inconsistent-heuristic/reopen-capable run (only if separately approved), the two expansion metrics may differ and must be reported separately.

**[Derived result]** A* is not universally guaranteed to expand fewer nodes than UCS on every graph or under every tie-breaking rule. Separate theoretical algorithm properties (admissibility/optimality; consistency/no-reopen sufficiency) from the project’s empirical fixture acceptance criterion. This does not weaken A* correctness requirements (same-objective optimal cost under stated assumptions remains required).

### 12.3 Complexity by implementation

**Assumptions for bounds below:** finite directed graph, finite non-negative edge costs, binary-heap operations `O(log n)` where `n` is heap size. `|E|` counts directed edge instances (including parallel MultiDiGraph edges). Bounds are stated for the search/heap work unless separately noted.

| Case | Assumption | Time bound (representative) | Notes |
|---|---|---|---|
| UCS/B0, indexed binary heap with decrease-key | non-negative finite costs | `O((|V| + |E|) log |V|)` | Indexed decrease-key updates existing heap entry per node; standard Dijkstra/CLRS result. |
| UCS/B0, lazy duplicate-entry heap | non-negative finite costs | `O(|V| + |E| log(|E| + 1))` | No decrease-key; relaxations may push duplicate entries. Duplicates/stale entries are skipped on pop. |
| B1/A* baseline, consistent heuristic, no-reopen/indexed heap | admissible+consistent, non-negative, certified-consistency baseline | `O((|V| + |E|) log |V|)` worst-case search bound | No reopenings under consistency; practical expansions may be fewer than UCS on the same objective but are not guaranteed. |
| B1/A* baseline, consistent heuristic, lazy heap | admissible+consistent, non-negative, certified-consistency baseline | `O(|V| + |E| log(|E| + 1))` worst-case search bound | Stale entries possible; no reopenings under consistency. |
| B1/A* defensive variant, admissible but inconsistent with reopening | admissible only, separately approved | can exceed no-reopen bound; node may be expanded multiple times | No simple `O((|V|+|E|) log |V|)` or lazy-heap bound is guaranteed without extra reopening assumptions. Not Issue #7 baseline. |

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

**[Verified project evidence]** R-04's accepted research report provides the graph/cost representation recommendations used here; research acceptance does not itself approve each recommendation or DR-04 choice: MultiDiGraph, EPSG:4326 storage/EPSG:32630 metric CRS recommendation, `length_m` primary projected merged geometry, fallback aggregated original unsimplified segment lengths only when merged geometry unavailable with provenance/`length_source`, no endpoint chord for curved/simplified edges, `travel_time_s=length_m/speed_mps`, modelled operating speed separated from legal maxspeed (`R-04:20,76-82,198,259-265,293-301,521-523,694`).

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
| T03 | B0/B1 parity (D) | Same graph/objective, admissible+consistent `h_D` | B1-D baseline returns same optimal cost as B0-D. |
| T04 | B0/B1 parity (T) | Same graph/objective, admissible+consistent `h_T` | B1-T baseline returns same optimal cost as B0-T. |
| T05 | Admissibility (D) | Valid projected fixtures; compute exact remaining distance | `0 <= h_D(n) <= C*_D(n,g)`. |
| T06 | Admissibility (T) | Valid fixtures with enforced `v_max` | `0 <= h_T(n) <= C*_T(n,g)`. |
| T07 | Consistency (D) | Every traversable edge | `h_D(u) <= w_D(u,v)+h_D(v)`. |
| T08 | Consistency (T) | Every traversable edge | `h_T(u) <= w_T(u,v)+h_T(v)`. |
| T09 | Overestimate fails | Scaled/constructed heuristic where `h(n)>C*(n,g)` | Test detects inadmissibility; B1 may return suboptimal route/cost (documented). |
| T10 | Inconsistent admissible heuristic reopens | Example C fixture | Baseline consistent-mode is not used; defensive reopen-capable variant (separately approved) reopens and returns optimal path. Without reopen, inconsistent case may return suboptimal result (demonstrated). |
| T11 | Equal-cost tie deterministic | Example A with explicit node IDs/order | Same path/metrics across repeated runs. |
| T12 | Parallel edge key preserved | Example D multigraph | Returned path includes selected `(u,v,k)`. |
| T13 | Directed edge only | Edge u->v exists, v->u absent | Reverse path not traversed. |
| T14 | Unreachable goal | Disconnected graph | `NO_PATH` with `destination_unreachable`, null path/cost. |
| T15 | Start==goal | same node | `SUCCESS`, `[start]`, `[]`, cost 0, `goal_pops=0`, zero expansion metrics. |
| T16 | Zero-cost cycle (generic only) | cycle with zero costs + path to goal | Terminates; no infinite loop; optimal cost. Labeled non-R-04 if zero-length. |
| T17 | Invalid input rejected | negative/NaN/inf/missing cost/speed/length/node/heuristic input; missing required `v_max`/provenance for selected heuristic mode | `INVALID_INPUT` (or documented policy equivalent) with reason; no silent coercion. |
| T18 | R-04 length/speed validity | zero/negative length or invalid speed for R-04-compliant edges | Rejected under R-04 contract (`INVALID_INPUT`/quarantine per approved policy). |
| T18b | Numeric overflow | finite inputs produce non-finite accumulated/heuristic sum | `NUMERIC_ERROR` with context; no state mutation/enqueue of invalid value. |
| T19 | Reference shortest-path agreement | Same graph/objective/units/edge availability/directed semantics; reference preserves parallel-edge identity or uses an equivalent minimum-edge-per-(u,v) semantics that is explicitly documented as identical to the search semantics | B0 matches reference optimal cost/path policy; B1 matches B0 optimal cost. The test must distinguish a search-algorithm defect from a reference implementation that collapses parallel edges differently, changes edge availability, or uses different numeric comparison policy. |
| T20 | Deterministic reproducibility | identical inputs | identical path, cost, edge keys, and metrics (`goal_pops`, `nodes_expanded_total`, `nodes_expanded_unique`, `reopenings`, `queue_pops`, `stale_entries_skipped`). |
| T21 | Internal invariant failure | corrupted parent chain / reconstruction mismatch / inconsistent-mode closed-node better-g diagnostic | `INTERNAL_ERROR` (not `INVALID_INPUT`). |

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

**Trace (defensive reopen-capable variant, admissible-but-inconsistent; not Issue #7 baseline):**
1. Pop S(g0,f0): discover A(g3,f3), B(g1,f3).
2. Queue A(f3,h0,idA,g3), B(f3,h2,idB,g1). Tie f same, h(A)=0 < h(B)=2 => pop A.
3. Expand A (non-goal expansion event, g3): discover G(g4,f4). expanded_g[A]=3.
4. Pop B(g1,f3): relax A => cand g=2 < best_g[A]=3, so update best_g[A]=2,parent=B,push A(f2,h0,g2). Relax G => cand 101 not better.
5. Queue has A(f2,g2) and G(f4,g4). Pop A(f2,g2). Since g2 < expanded_g[A]=3, **reopen A** (reopenings=1).
6. Expand A (non-goal expansion event, g2): relax G => cand g=3 < 4, update G(g3,f3).
7. Pop G(g3): goal pop (`goal_pops=1`). Return `S,B,A,G`, cost 3.

**Certified-consistent baseline behavior on this inconsistent fixture:** the baseline would detect the strictly better `g` for closed node A at step 5 as an invariant/diagnostic failure (`INTERNAL_ERROR`) because the consistency precondition was violated; it must not silently reopen. A true no-reopen implementation without this diagnostic would incorrectly return suboptimal `S,A,G` cost 4. This demonstrates why reopening is needed for admissible-but-inconsistent cases and why the defensive variant requires separate approval.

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

### 16.3 Clearly labelled research recommendation (NOT an approved project decision)

**Status:** **[Research recommendation only — NOT an approved project decision, NOT a DR-05 record, NOT implementation authorization.]** This recommendation is for group review. Only an explicit group decision recorded in `FLOODROUTE_RESEARCH_DECISION_REGISTER.md` (and any required doc/issue harmonization) can approve a project-wide decision.

**Recommended position for group review (R-05):**

1. **Retain distance-based B0/B1 as the recommended primary baseline** because the Issue #31 research framing identifies the baseline progression as distance-based (distance Dijkstra/UCS baseline and distance A*). This is a research recommendation for baseline framing, not a claim that distance is already the approved project objective.
2. **Recommend projected-Euclidean distance as the B1 distance heuristic** when edge lengths and node coordinates are both computed in the same projected metric CRS and the stated geometric assumptions are satisfied (R-04 primary projected merged-edge geometry in EPSG:32630; no endpoint chord for curved/simplified edges; no incompatible fallback length provenance). Under those assumptions, `h_D(n)=d_E(n,goal)` is admissible and consistent (§8.5–§8.6).
3. **Treat travel-time B0/B1 as an alternative requiring explicit group approval and reconciliation with live Issues #6 and #7.** Travel-time can be specified rigorously (§4.2, §5.2, §6.2, §8.2, §8.7–§8.8) but requires approved speed semantics/bounds (`speed_mps`, enforced `v_max`), unit-consistent costs/heuristics, and doc/issue reconciliation before it becomes the project baseline.
4. **Explicitly acknowledge existing issue wording (not changed by this report):** Issue #6 currently specifies travel-time cost for B0; Issue #7 currently specifies the same travel-time cost for B1 and `h(n)=haversine(n,goal)/v_max`. This report does not change either issue and does not claim the proposed recommendation has been approved.
5. **Keep the P1 additive-versus-multiplicative formula unresolved for R-07.** R-05 does not select `c(e)=t(e)(1+λr(e))` (proposal §14) or `c(e,t)=t(e)+λ r(e,t)T_ref` (Issue #12). Any P1 heuristic admissibility claim depends on the final R-07-approved formula and bounds.

**Why (reasons):**
- Distance B0/B1 gives a directly comparable geometric baseline aligned with Issue #31 framing and with R-04’s primary projected metric-length representation.
- Projected-Euclidean distance uses the same metric frame as R-04 primary edge lengths, making the lower-bound proof explicit and auditable.
- Travel-time remains valuable but introduces additional approved dependencies (speed model, `v_max` enforcement, time-unit heuristic proof, and reconciliation of conflicting issue/doc wording).

**Trade-offs:**
- Distance baseline is simpler and geometrically auditable, but does not by itself capture operating-speed differences.
- Travel-time baseline is operationally meaningful for routing, but is currently under-specified/conflicted across docs/issues and needs approved speed/`v_max` policy.
- Matched T-controls (B0-T/B1-T) are useful if P1/P2 use time-based risk cost, but add scope and require a separate decision.

**Required group decision (unresolved):** confirm primary baseline objective (distance vs travel-time), confirm heuristic form/CRS assumption for that objective, reconcile Issues #6/#7 and ALGORITHMS/proposal wording accordingly, and record the decision in the decision register before implementation claims compliance.

**Consequences for implementation (if recommendation is later approved):** B0/B1 implementations and tests must use the same approved objective/units; B1 heuristic must be validated only for the selected heuristic mode; docs/issues must be harmonized; travel-time mode (if selected later) must enforce `speed_mps`/`v_max` preconditions; P1 remains blocked on R-07.

**Distinction (required):**
1. **Existing project wording:** proposal/ALGORITHMS/Issues #6/#7/#12 contain conflicting distance/travel-time/heuristic/risk-formula wording (see §16.1).
2. **Report's research recommendation:** distance-based primary baseline + projected-Euclidean B1 distance heuristic under stated CRS/geometry assumptions; travel-time as explicit alternative; P1 formula unresolved (this section).
3. **Unresolved group decision:** no objective/heuristic/reopen-metric/issue-harmonization choice is approved.
4. **Implementation prerequisites:** approved DR-05 decision, harmonized docs/issues, validated graph/cost inputs per selected objective, heuristic precondition checks for selected B1 mode, and R-07 resolution before P1 heuristic claims.

---

## 17. Limitations and unresolved decisions

- **Unresolved (DR-05):** project-selected B0/B1 objective (distance vs travel time), heuristic geometry (projected Euclidean vs haversine with proof), reopen policy, stable ID encoding, node-expansion comparison metric, and acceptance of extra T-controls.
- **Unresolved (R-04/DR-04):** R-04 research is accepted, but no approved numeric speed defaults/caps, `D_max_m`, component policy, or fallback metric-compatibility certification procedure is established by that acceptance.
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

**[Derived result]** B0/B1 can be specified rigorously for either distance or travel-time objectives, provided costs/heuristics/units are consistent and the heuristic lower-bound assumptions are proven for the selected graph metric. The report includes a clearly labelled research recommendation in §16.3 (distance-based primary baseline + projected-Euclidean B1 distance heuristic under stated assumptions; travel-time as explicit alternative requiring approval/reconciliation; P1 formula unresolved), but this is **not** an approved project decision.

The project must still resolve DR-05 objective/heuristic/reopening/metric decisions and reconcile conflicting docs/issues; R-04 research is accepted but its individual technical recommendations are not automatically approved; R-07 remains responsible for P1 cost-formula selection.

**Research acceptance is not technical approval.** No DR-05 decision is approved by this draft.