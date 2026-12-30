# R-10 — Evaluation Metrics, Experimental Design and Statistical Analysis

**GitHub issue:** [#36](https://github.com/NANAOBENG1234/FloodRoute/issues/36)  
**Proposed primary researcher:** Francis Akuamoah — Research/Reporting Lead  
**Research date:** 30 December 2026  
**Report status:** Accepted by group leader as completed research deliverable (30 December 2026)  
**Research status:** ACCEPTED — evaluation protocol only; no DR-10 or numerical sample-size decision is approved

> **Scope boundary:** No experiments, results, effect sizes, p-values, power calculations or test-set generation were performed for this report. Existing case counts in project documents are proposals, not verified power-based sample sizes.

## 1. Executive summary

FloodRoute should compare B0 and P2 on the **same pre-registered synthetic cases**, preserving case-level pairing. The primary outcome remains safe arrival, with B0 versus P2 as the headline comparison and B0 → B1 → P1 → P2 as the ablation chain. Each method must receive the same graph, incident, unit state and agent-visible report timeline for a given case.

For the primary binary outcome, use the paired risk difference and McNemar's test; report a confidence interval and discordant-pair counts. For paired continuous outcomes, use paired differences, confidence intervals and a paired t-test only when its assumptions are defensible; otherwise use a justified non-parametric/permutation approach. Use paired bootstrap intervals and a predeclared multiple-comparison policy for secondary outcomes.

The current proposal of 100 development cases and 200 test cases (40 locations × 5 scenarios) is not supported by a documented power or precision calculation. Retain it only as a provisional planning target until a pilot on development data supports a sample-size decision.

## 2. Research questions and hypotheses

**Primary research question:** Under the same simulated flood scenarios, does P2 achieve a higher safe-arrival rate than B0?

- \(H_1\): \(p_{P2}>p_{B0}\), where \(p\) is the safe-arrival probability over the defined test-case population.
- \(H_0\): \(p_{P2}=p_{B0}\).

Secondary questions:
1. Does B1 reduce search effort relative to B0 while preserving the same objective and optimal route cost?
2. Does P1 improve route safety under noisy closure reports relative to B1?
3. Does P2 improve safe arrival relative to P1 when closures appear after dispatch?
4. What trade-off occurs between safe arrival, detours, travel time and abstention?
5. How sensitive are outcomes to report delay, misses, false positives, risk parameters and speed assumptions?

Expected directions are hypotheses, not results. A negative or inconclusive result is valid.

## 3. Comparison design and ablation sequence

| Comparison | Change | Isolates | Role |
|---|---|---|---|
| B0 vs B1 | Add admissible heuristic with same objective | Search guidance/efficiency | Secondary |
| B1 vs P1 | Add report-based risk cost | Risk-aware cost | Ablation |
| P1 vs P2 | Add event-triggered replanning | Replanning | Ablation |
| B0 vs P2 | Baseline versus full method | Overall intervention | **Primary** |

A clean ablation requires the same underlying objective across the methods being compared. R-05 has identified a live conflict between distance-based and travel-time-based B0/B1 definitions, while P1 documents contain both additive and multiplicative risk-cost forms. These are unresolved group decisions. Until settled, R-10 must not claim that B1→P1 isolates risk alone or that total costs are directly comparable.

## 4. Unit of analysis, pairing and scenario plan

The recommended primary unit is one pre-registered incident scenario/case. Every method is run against the same case-level inputs and the same agent-visible information timeline. Pair the B0 and P2 safe-arrival outcomes by case ID.

If a scenario is repeated across multiple independent seeds, retain the seed as a repeated replicate nested within scenario/location. Do not treat repeated runs from the same location/scenario as independent without accounting for clustering. Use a cluster-aware bootstrap or a suitable mixed-effects model when repeated structure is material.

Existing project documents propose:
- development set: 100 cases;
- test set: 200 cases;
- test design: 40 incident locations × 5 scenarios.

These counts are not justified by a power/precision analysis in the repository. They are not an approved sample size. Use a development-only pilot to estimate paired discordance/variance and operational runtime; then determine the required case count from a predeclared minimum detectable effect or target confidence-interval width. Record the assumptions and calculation. Do not use test outcomes to resize or tune the study.

## 5. Metric definitions and edge cases

| Metric | Definition | Unit | Interpretation |
|---|---|---|---|
| Safe-arrival indicator | 1 if evaluated route reaches incident without entering an edge truly closed at traversal time; 0 otherwise | Binary | Outcome-evaluator truth check |
| Safe-arrival rate | Sum of safe-arrival indicators divided by all valid pre-registered operational cases | Proportion | Primary |
| Unsafe-route rate | Cases whose recommended route attempts a truly closed edge divided by valid operational cases | Proportion | Safety failure |
| Recommendation coverage | Cases with a route recommendation divided by valid operational cases | Proportion | Complements abstention |
| Abstention rate | Cases where agent abstains divided by valid operational cases | Proportion | Not inherently good or bad |
| Correct-abstention rate | Among cases where no feasible safe route exists under hidden truth, proportion where agent abstains | Proportion | Evaluator-only classification |
| Travel time | Modelled route traversal time for a defined route | Seconds/minutes | Report conditional on route recommendation and separately for safe arrivals |
| Detour ratio | Recommended route length divided by baseline shortest feasible length for same case, when denominator is defined and positive | Ratio | Route-efficiency trade-off |
| Closed-edge exposure | Count and/or length of attempted traversals on edges closed at traversal time | Count/metres | Failure severity |
| Replans per case | Number of valid route recalculations triggered by relevant report events | Count | P2 behaviour |
| Nodes expanded | Search expansions under one documented counting rule | Count | Search effort |
| Runtime | Wall-clock duration of defined operation on recorded hardware/software | Seconds | Computational cost |
| Human override rate | Overrides divided by recommendations presented in interactive demonstration | Proportion | Human-agent interaction, not algorithm accuracy |

**Denominator rules:**
- Malformed test inputs and infrastructure failures are reported separately and excluded only under a pre-registered exclusion rule.
- Valid operational cases with no route or agent abstention count as non-successes in the primary intention-to-evaluate safe-arrival rate; also report coverage and conditional safe-arrival among recommended routes.
- Do not impute infinite travel time for abstentions. Report travel time conditional on a route and show the denominator.
- Evaluate algorithm recommendations against hidden truth in the offline evaluator. Keep human confirmation/rejection/override outcomes separate so dispatcher choices do not silently change the algorithm comparison.
- Human interaction is required in the demonstration; the offline experiment may score recommendation outputs without generating an alert draft.

## 6. Statistical analysis plan

### 6.1 Primary binary outcome

For each case, record paired B0 and P2 safe-arrival indicators. Report B0 and P2 safe-arrival proportions; paired risk difference \( \hat p_{P2}-\hat p_{B0} \); 2×2 paired outcome table including discordant pairs; confidence interval for paired difference; and McNemar test, using exact binomial form when discordant counts are small and asymptotic form only when justified.

McNemar's test is designed for paired binary outcomes and uses discordant pairs. The test does not replace reporting effect size or confidence interval.

### 6.2 Continuous paired outcomes

For each case with both defined values, calculate paired difference \(d_i = X_{P2,i}-X_{B0,i}\) or the direction appropriate to the metric. Report paired mean/median difference and confidence interval.

- Paired t-test: use when the distribution of paired differences and sample conditions make the mean-based model defensible.
- Wilcoxon signed-rank: candidate when a paired location-shift analysis is appropriate and the difference distribution is reasonably symmetric.
- Sign test or paired permutation approach: consider when signed-rank assumptions are not defensible.
- Paired bootstrap: resample paired case units together, not each method independently.

For skewed runtime and travel-time data, report medians and quantiles as well as means where useful. State the analysis population for every metric.

### 6.3 Repeated scenarios and clustering

If cases share locations or scenario templates, observations may be correlated. Use cluster bootstrap resampling at the independent scenario/location unit, or a model that represents the repeated structure. Do not treat every seed/run as independent if it shares the same underlying scenario.

### 6.4 Multiple comparisons

Predeclare one primary hypothesis. Treat secondary metrics and ablations as a separate family. Recommend Holm's step-down family-wise error correction for confirmatory secondary tests; clearly label broad sensitivity exploration as exploratory. The existing project testing document proposes alpha = 0.05 and Holm–Bonferroni, but the final analysis plan must be approved before test runs.

### 6.5 Reporting

Report estimates, confidence intervals, effect sizes, exact denominators, missing/excluded cases, test statistic and p-value where used. Do not report “significant improvement” without estimate, uncertainty and method. Do not use p-values alone to claim practical benefit.

## 7. Frozen-test-set and leakage protocol

1. Finalise graph, generator, R-05 objective, R-07 risk policy and configuration using development data.
2. Generate disjoint development and test case IDs/seeds.
3. Record graph digest, code commit, generator version, configuration digest, case list and seed manifest.
4. Freeze the test manifest before final evaluation; record its hash and freeze date.
5. Run every method on the same test cases and information timeline.
6. Keep evaluator truth separate from planner inputs.
7. Do not tune thresholds, risk weights, speeds, generator settings or model choices on test outcomes.
8. If a bug requires changes, document it, create a new versioned test manifest if needed, and report both original and corrected runs with reasons.

## 8. Sensitivity and robustness analysis

Recommended first-stage one-factor-at-a-time analyses on development data: speed assumptions; closure/report delay; miss and false-positive rates; conflict frequency and stale-report handling; risk-weight and reference-time parameters once approved; event timing and replan trigger conditions.

A structured factorial design may be considered if interactions are central and the scenario budget supports it. Freeze the selected sensitivity design before confirmatory test evaluation. Existing ±20% speed sensitivity is a proposal in project documents, not a verified or approved range.

## 9. Failure-analysis framework

Classify failures as unsafe recommendation through truly closed edge; missed/delayed closure report; false-positive report causing unnecessary detour; stale/conflicting report mishandled; no feasible route but recommendation issued; unnecessary abstention; wrong unit eligibility/ranking; replanning omitted or triggered unnecessarily; current-position/reconstruction error; truth/future-report leakage; runtime or reproducibility failure.

Record case ID, method, inputs, expected/actual behaviour, severity, root cause, fix and whether the test set was affected. The project proposal's target of at least five logged failures is a planned evidence target, not a claim that failures already exist.

## 10. Reproducibility checklist

Every run should record repository commit and dirty/clean status; Python and dependency versions; graph ID/digest and CRS metadata; generator version and configuration digest; master and component seed identifiers; case ID and method version; risk/search/dispatch configuration; exact command and execution environment; output manifest and log hashes; exclusion and failure records; and analysis code/version and bootstrap seed.

## 11. Limitations and threats to validity

- Synthetic generator assumptions constrain external validity.
- A model may perform well against a generator that resembles its own assumptions.
- No real-world safe-arrival validation is available.
- Sample size and statistical power are not yet justified.
- A distance/time objective mismatch can invalidate ablation interpretation.
- The risk score is not a calibrated probability unless a separate calibration study supports that claim.
- Human override/confirmation affects interactive outcomes and must not be conflated with algorithm-only performance.

## 12. Recommended decision and unresolved questions

**Recommendation:** use paired same-case evaluation; retain safe arrival as the primary outcome; use McNemar for paired binary outcomes, paired confidence intervals and effect sizes; analyse continuous paired differences with assumptions checked; use cluster-aware methods for repeated cases; apply Holm correction to a predeclared secondary family; and freeze disjoint seeds/manifests before confirmatory runs.

**Unresolved:** final objective and cost formula; exact unit of analysis if multiple seeds share locations; minimum detectable effect/precision target; final sample size; alpha and sidedness; confidence level; bootstrap method/resample count; metric counting conventions; missing/exclusion rules; and sensitivity ranges. No test results are available.

## 13. References

1. National Institute of Standards and Technology. *7.3.1.1 Analysis of paired observations.* https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm
2. National Institute of Standards and Technology. *Signed Rank Test.* https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/signrank.htm
3. National Institute of Standards and Technology. *McNemar Test.* https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/mcnemar.htm
4. SciPy Developers. (2026). *scipy.stats.bootstrap.* https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
5. Statsmodels Developers. (2026). *statsmodels.stats.multitest.multipletests.* https://www.statsmodels.org/dev/generated/statsmodels.stats.multitest.multipletests.html
6. Statsmodels Developers. (2026). *statsmodels.stats.contingency_tables.mcnemar.* https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html
7. FloodRoute. (2026). *Testing and Evaluation.* https://github.com/NANAOBENG1234/FloodRoute/blob/chore/development-foundation/docs/TESTING_AND_EVALUATION.md

**Evidence note:** sources and repository documents checked on 30 December 2026. No statistical test or power calculation was run because no case-level data exist.
