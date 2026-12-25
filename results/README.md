# FloodRoute results directory

**Everything in this directory is a synthetic-fixture demonstration / smoke
artifact. It is NOT a final experimental result.**

No real OpenStreetMap extract, real Accra study area, development-set tuning or
frozen 200-case test set exists yet. The numbers here exercise the pipeline on an
arbitrary 5 × 6 synthetic grid and must never be cited as findings or as
evidence for/against the project hypothesis.

| Path | Produced by | What it is |
|---|---|---|
| `fixture_smoke/graph_validation.json` | `scripts/run_fixture_smoke.py` | Validation summary of the synthetic fixture graph (30 nodes, 98 directed edges, 49 segments). These are **not** OSM counts. |
| `fixture_smoke/report.txt` | same | Console metrics table and paired comparisons for the 11-case synthetic smoke manifest. Smoke only. |
| `fixture_smoke/evaluation.json` | same | Structured fixture smoke results (summaries, comparisons, per-run summaries). Contains evaluation-only truth fields; must not be fed to the agent. |
| `fixture_smoke/decision_log.jsonl` | same | 44 append-only JSONL records (11 smoke cases × 4 methods) at schema `floodroute-decision-log/1.0`. Evaluation-only truth fields are excluded. |
| `demo/traces.txt` | same | Five visible agent-loop traces: normal, replan, ambiguous, failure (unsnappable), blocked (no route). |
| `demo/decision_log.jsonl` | same | 5 append-only demo records with simulated/non-authoritative labels. |

Regenerate from the repository root:

```powershell
python scripts/run_fixture_smoke.py
```

Or run individual commands (see the main README):

```powershell
$env:PYTHONPATH = "src"
python -m floodroute validate-graph
python -m floodroute demo all --no-log
python -m floodroute evaluate --no-write --bootstrap-resamples 200
```

The runtime values in these artifacts depend on the machine and vary between
runs; all deterministic fields are fixed by the seeds in the fixture manifest.
