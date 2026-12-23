# FloodRoute — Datasheet (DRAFT)

**Status:** DRAFT for development and testing. **Not the final datasheet.**
The final datasheet must be frozen before the 200-case final test run.

## 1. What this datasheet currently describes

This draft documents the **synthetic fixture** package, initial configuration
assumptions and generator rules that exist in the repository today. It does
**not** describe real Accra roads, real flood events, real responder stations or
real travel speeds.

| Item | Current state |
|---|---|
| Real OpenStreetMap extract | **Not present / outstanding.** No study area has been frozen. |
| Real OSM node/edge counts or download date | **Unknown / not recorded.** Do not cite fixture counts as OSM statistics. |
| Data-access evidence | **Outstanding.** No screenshot/output, query log or download record exists. |
| Ethics confirmation | **Outstanding.** No human-participant work is planned or approved for the prototype. |
| Study area | Not selected/frozen. Proposed area remains a small part of Alogboshie, Nima, Akweteman and Alajo, subject to road-completeness checks. |
| Graphs used in tests/demos | Synthetic fixture grid and a hand-built 3-node line graph. Clearly labelled synthetic. |
| Unit data | Synthetic fixture units; not real stations or hospitals. |
| Flood closures and reports | Synthetic generator (`floodgen-0.1.0`); not a hydrological model. |
| Model/generator parameters | Initial untuned assumptions; not tuned on any development set. |
| Final results | **None.** Fixture smoke outputs are smoke tests only. |

OpenStreetMap attribution, when real OSM data are added: **© OpenStreetMap
contributors**, available under the Open Database License (ODbL) 1.0
(https://www.openstreetmap.org/copyright). The current synthetic fixture files
are **not** OSM data and must not be labelled as such.

## 2. Synthetic fixture package (`data/fixtures/`)

Produced by `scripts/make_fixture_graph.py`.

| File | Contents | Labels/notes |
|---|---|---|
| `fixture_graph.json` | 5 × 6 synthetic grid, nodes `A0`..`E5` | 30 nodes, 98 directed edges, 49 physical road segments; WGS84 for local geometry only; arbitrary grid coordinates near 5.60 N, -0.22 E. **Not Accra roads.** |
| `fixture_units.json` | 4 synthetic responder units (`U1`, `U2`, `U3`, `U4`) | `U1` at `A0`, `U2` at `E5`, `U3` at `C3` available; `U4` at `E0` intentionally unavailable. **Not real stations/hospitals.** |
| `fixture_susceptibility.json` | Susceptibility score per physical segment | Computed from a **synthetic drain polyline** on the grid using `exp(-distance / 250 m)` and rounded to 4 decimals. Not real drain or waterway geometry. |
| `fixture_manifest.json` | 11 smoke cases across S1–S5 plus one off-map failure | `frozen: false`, split `fixture_smoke`, manifest id `fixture-smoke-0.1.0`. **Never the final 200-case test set.** |

### 2.1 Fixture road classes (directed edges)

| Road class | Directed edges | Share of directed edges | Assumed speed (m/s) |
|---|---:|---:|---:|
| primary | 10 | 0.1020 | 13.9 |
| secondary | 20 | 0.2041 | 11.1 |
| tertiary | 16 | 0.1633 | 8.3 |
| residential | 36 | 0.3673 | 5.6 |
| service | 16 | 0.1633 | 4.2 |
| unclassified | 0 | 0.0 | 6.9 (configured, unused by fixture) |

These class counts describe the synthetic grid only. They are not evidence
about Accra's road network.

### 2.2 Fixture incident locations and smoke manifest

| Location | Lat, lon | Near fixture node | Used in smoke manifest |
|---|---|---|---|
| `L1` | 5.6104, -0.2097 | `E4` | S1, S2, S3, S4, S5 |
| `L2` | 5.6053, -0.2096 | `C4` | S1, S2, S3, S5 |
| `L3` | 5.6008, -0.2077 | `A5` | S4 (farther trip) |
| `L_offmap` | 5.72, -0.05 | nearest fixture node is far away (> 300 m snap threshold) | S2 failure case |

The 11 smoke cases use seeds 1001–1010 plus 1099 (off-map). They exist only to
exercise the pipeline. They are not a random or representative sample.

## 3. Travel speeds (assumption, not measurement)

Source: `configs/speeds.json`, version `speeds-0.1.0`.

| Road class | Assumed speed (m/s) | Approx. km/h | Basis |
|---|---:|---:|---|
| primary | 13.9 | 50 | Assumed average under urban flood-response conditions; not a speed limit or measured traffic speed. |
| secondary | 11.1 | 40 | Assumed average. |
| tertiary | 8.3 | 30 | Assumed average. |
| residential | 5.6 | 20 | Assumed average with congestion/informal obstructions. |
| service | 4.2 | 15 | Assumed average for service roads/alleys. |
| unclassified | 6.9 | 25 | Assumed average. |

Driveable highway filter in the prototype: `primary`, `secondary`, `tertiary`,
`residential`, `service`, `unclassified`. Other OSM classes are outside the
filter and must be excluded or reported as validation errors during any future
preprocessing. A ±20% speed sensitivity check is planned but not yet run.

## 4. Generator (`configs/generator.json`, version `floodgen-0.1.0`)

The generator is a deterministic **stress-testing tool**, not a flood model.
It samples per **physical segment**, with closures affecting both travel
directions.

### 4.1 Algorithm

1. Validate the seed (non-negative integer) and profile; sort all physical
   segments; require a susceptibility score in `[0, 1]` for each.
2. Create `random.Random(seed)`. For each segment in sorted order, sample a
   closure with probability
   `p_close(e) = min(max_closure_prob, base_closure_prob[intensity] * (floor + weight * susceptibility(e)))`.
3. For a closed segment:
   - **S1–S3, S5** (`onset_after_dispatch = false`): closure start is
     `Uniform(0, decision_time_s)`.
   - **S4** (`onset_after_dispatch = true`): closure start is
     `decision_time_s + Uniform(onset_min_s, onset_max_s)` (i.e. after dispatch).
   - Duration is `Uniform(300, 1500)` seconds. With probability
     `reopen_probability = 0.45` the closure reopens after that duration;
     otherwise it remains closed to the end of the horizon.
4. Reports (all synthetic, with channels from `configs/generator.json`):
   - **True closure report:** emitted with probability `1 - miss_rate`; report
     time = closure start + `Uniform(0, delay_max_s)`; reliability from
     `reliability.closed = [0.6, 0.95]`.
   - **Conflict pair:** if a closure report was generated, with probability
     `conflict_rate` add an opposing `reopened` report at
     `closure_report_time + Uniform(-60, +60)` seconds (clipped to >= 0);
     reliability from `[0.3, 0.6]`.
   - **Reopening report:** for true reopenings, with probability
     `reopen_report_probability = 0.6`, add a `reopened` report at
     `true_end + Uniform(0, delay_max_s)`; reliability from `[0.55, 0.9]`.
     This can occur even if the original closure was missed.
   - **False-positive closure:** for each segment not truly closed, with
     probability `false_positive_rate`, add a `closed` report at
     `Uniform(0, decision_time_s)` with reliability from `[0.25, 0.55]`.
   - **Stale closure:** with probability `stale_report_rate`, add a `closed`
     report at `decision_time_s - age` where
     `age ~ Uniform(960, 1200)` seconds and reliability from `[0.4, 0.75]`.
     With default `decision_time_s = 1200`, report times remain >= 0.
5. Ground truth and reports are returned in separate tuple fields of
   `GeneratorOutput` and exposed through separate functions
   (`ground_truth_for_evaluation`, `reports_for_agent`, `all_reports`).

The default event window is 2400 s and default decision time is 1200 s. A
closure interval is closed at time `t` when `start_s <= t < end_s` (or
`end_s is None`).

### 4.2 Scenario profiles

| Profile | Intensity | Miss rate | False positive | Conflict | Stale | Max delay (s) | Onset after dispatch? | Purpose |
|---|---|---:|---:|---:|---:|---:|---|---|
| S1 | low (base 0.10) | 0.05 | 0.01 | 0.00 | 0.00 | 60 | No | Clear-route / low-noise baseline |
| S2 | medium (base 0.28) | 0.10 | 0.03 | 0.00 | 0.00 | 180 | No | Typical stressed conditions |
| S3 | high (base 0.55) | 0.10 | 0.03 | 0.00 | 0.03 | 240 | No | High-risk conditions |
| S4 | high (base 0.55) | 0.08 | 0.02 | 0.00 | 0.00 | 120 | Yes (30–300 s after dispatch) | Replanning stress test |
| S5 | high (base 0.55) | 0.20 | 0.08 | 0.20 | 0.10 | 300 | No | Conflict / false / stale report stress test |

Other generator constants: susceptibility floor 0.35, weight 1.3, maximum
closure probability 0.95, closure duration 300–1500 s, reopen probability 0.45,
reopen report probability 0.6, report delay minimum 0 s, conflict time offset
60 s, stale report age 960–1200 s.

All values above are **untuned starting values** for development and testing.
They are not empirically calibrated to Accra rainfall, drainage or flooding.

## 5. Risk estimator and model configuration

Source: `configs/model.json`, version `model-config-0.1.0`. **All values are
initial untuned defaults.** The proposal requires tuning `lambda` and thresholds
on the development set only; no tuning has been done yet and the frozen test
set must never be used for tuning.

| Parameter | Value | Role |
|---|---:|---|
| `lambda` | 4.0 | Risk-aversion weight in `c(e) = t(e) * (1 + lambda * r(e))` |
| `cost_threshold_s` | 1800.0 | Abstain if selected route cost exceeds this (seconds-equivalent cost) |
| `snap_distance_m` | 300.0 | Refer if incident is farther than this from the nearest graph node |
| `risk_tau_s` | 300.0 | Recency decay constant in `w_i = reliability_i * exp(-age / tau)` |
| `hard_closure_max_age_s` | 420.0 | Latest closure no older than this makes segment impassable |
| `report_stale_after_s` | 900.0 | Reports strictly older than this are ignored |
| `conflict_window_s` | 180.0 | Opposing closed/reopened reports within this distance in time conflict |
| `max_replans` | 3 | Maximum replans before the agent abstains/refers |

Risk semantics:

- Future reports (`report_time_s > decision_time_s`) are ignored and logged.
- Reports older than `report_stale_after_s` are stale and ignored.
- Any opposing `closed` / `reopened` pair on the same physical segment within
  `conflict_window_s` is an unresolved conflict. The prototype conservatively
  abstains if **any** active conflict exists in the available report set.
- A fresh closure (latest report `closed`, age <= `hard_closure_max_age_s`)
  means infinite cost (impassable).
- A closure older than the hard window but still fresh is residual finite risk.
- A reopening discounts prior closure evidence by `(1 - reliability_reopen)`.
- Risk is a recency-weighted noisy-OR in `[0, 1]`. It is a cost penalty, not a
  calibrated probability of flooding.

## 6. Fixture smoke artifacts and their status

`scripts/run_fixture_smoke.py` regenerates `results/fixture_smoke/` and
`results/demo/`. They are labelled as synthetic fixture smoke/demo artifacts in
their banners, metadata and reports. The tiny smoke manifest yields **no
meaningful comparison** between methods and must not be presented as an
experimental finding, evidence for H1 or final results.

## 7. What the final datasheet must add

Before final evaluation and reporting, the team must:

1. Select and freeze the Accra study area; obtain a local OSM extract without
   runtime download helpers, record the source URL/query, download/extract date
   and snapshot/receipt, and record actual node/edge/segment counts and
   validation outcomes as **data-access evidence**.
2. Document the preprocessing rules: driveable highway filter, geometry/CRS
   handling, largest-component pruning counts, length handling and OSM ODbL
   attribution.
3. Record unit starting locations (real station/hospital list if used, or a
   clearly documented synthetic placement), availability assumptions and
   capability assumptions.
4. Document how the susceptibility proxy is derived for real segments (e.g.
   proximity to mapped drains/waterways, with source/licence), or label it as a
   synthetic/assumed exposure layer.
5. Freeze model, speed and generator parameters after tuning on the 100-case
   development set only; record the tuning grid/runs and selected values.
6. Freeze the 200-case test manifest and seeds, verify no overlap with dev
   seeds, and record its hash/commit.
7. Run and record the frozen test evaluation, speed sensitivity (±20%) and any
   risk-weight sensitivity, plus error analysis.
8. Record limitations, threats to validity, ethics status and AI-use updates.
