"""Small, dependency-free statistics helpers for the evaluation plan.

Implements only what the proposal's analysis plan needs, using the standard
library:

* percentile bootstrap 95% confidence intervals (deterministic seed),
* exact two-sided McNemar test (binomial on discordant pairs),
* Wilcoxon signed-rank test (exact enumeration for small n, normal
  approximation with tie-corrected ranks for larger n),
* rank-biserial effect size,
* Holm-Bonferroni correction for a family of secondary tests.

These are transparent textbook implementations; they are not a replacement for
a dedicated statistical package and should be cross-checked before the final
report if the team uses different software.
"""

from __future__ import annotations

import math
import random
from typing import Any, Callable, Mapping, Sequence

DEFAULT_BOOTSTRAP_RESAMPLES = 2000


def mean(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("mean of an empty sequence is undefined")
    return sum(values) / len(values)


def percentile(sorted_values: Sequence[float], q: float) -> float:
    """Linear-interpolation percentile (same convention as numpy's default)."""
    if not sorted_values:
        raise ValueError("percentile of an empty sequence is undefined")
    if not 0.0 <= q <= 1.0:
        raise ValueError("q must be in [0, 1]")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    position = q * (len(sorted_values) - 1)
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return float(sorted_values[lower])
    fraction = position - lower
    return float(sorted_values[lower] + fraction * (sorted_values[upper] - sorted_values[lower]))


def bootstrap_ci(
    values: Sequence[float],
    *,
    statistic: Callable[[Sequence[float]], float] = mean,
    n_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
    confidence: float = 0.95,
    seed: int = 20260101,
) -> tuple[float, float] | None:
    """Percentile bootstrap confidence interval for ``statistic(values)``."""
    data = [float(v) for v in values]
    if not data:
        return None
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be in (0, 1)")
    if n_resamples <= 0:
        raise ValueError("n_resamples must be > 0")
    rng = random.Random(seed)
    n = len(data)
    estimates: list[float] = []
    for _ in range(n_resamples):
        sample = [data[rng.randrange(n)] for _ in range(n)]
        estimates.append(float(statistic(sample)))
    estimates.sort()
    alpha = (1.0 - confidence) / 2.0
    return percentile(estimates, alpha), percentile(estimates, 1.0 - alpha)


def mcnemar_exact(outcomes_a: Sequence[bool], outcomes_b: Sequence[bool]) -> dict[str, Any]:
    """Exact two-sided McNemar test on paired binary outcomes."""
    if len(outcomes_a) != len(outcomes_b):
        raise ValueError("paired outcomes must have equal length")
    b = sum(1 for a, b_val in zip(outcomes_a, outcomes_b) if a and not b_val)
    c = sum(1 for a, b_val in zip(outcomes_a, outcomes_b) if (not a) and b_val)
    n = b + c
    if n == 0:
        p_value = 1.0
    else:
        tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2**n)
        p_value = min(1.0, 2.0 * tail)
    return {
        "test": "mcnemar_exact_two_sided",
        "discordant_a_only": b,
        "discordant_b_only": c,
        "n_discordant": n,
        "p_value": p_value,
    }


def _average_ranks(values: Sequence[float]) -> list[float]:
    """Ranks with ties averaged (1-based)."""
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        average_rank = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = average_rank
        i = j + 1
    return ranks


def _normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def wilcoxon_signed_rank(diffs: Sequence[float]) -> dict[str, Any]:
    """Two-sided Wilcoxon signed-rank test for paired differences.

    Zero differences are discarded (Wilcoxon's convention).  Ties in absolute
    differences receive average ranks.  For at most 16 non-zero differences
    the null distribution is enumerated exactly; otherwise a normal
    approximation with continuity and tie correction is used.
    """
    nonzero = [float(d) for d in diffs if float(d) != 0.0]
    n = len(nonzero)
    if n == 0:
        return {
            "test": "wilcoxon_signed_rank_two_sided",
            "n_nonzero": 0,
            "w_plus": 0.0,
            "w_minus": 0.0,
            "p_value": 1.0,
            "rank_biserial": 0.0,
            "method": "degenerate_all_zero_differences",
        }
    abs_values = [abs(d) for d in nonzero]
    ranks = _average_ranks(abs_values)
    w_plus = sum(rank for rank, d in zip(ranks, nonzero) if d > 0)
    w_minus = sum(rank for rank, d in zip(ranks, nonzero) if d < 0)
    total = w_plus + w_minus
    rank_biserial = (w_plus - w_minus) / total if total > 0 else 0.0

    if n <= 16:
        # Scale ranks by 2 so average (half-integer) ranks become integers.
        int_ranks = [int(round(rank * 2)) for rank in ranks]
        distribution: dict[int, int] = {0: 1}
        for rank in int_ranks:
            next_dist: dict[int, int] = {}
            for current_sum, count in distribution.items():
                next_dist[current_sum] = next_dist.get(current_sum, 0) + count
                shifted = current_sum + rank
                next_dist[shifted] = next_dist.get(shifted, 0) + count
            distribution = next_dist
        observed = int(round(w_plus * 2))
        total_scaled = int(round(total * 2))
        centre = total_scaled / 2.0
        distance = abs(observed - centre)
        tail = sum(
            count
            for value, count in distribution.items()
            if abs(value - centre) >= distance - 1e-9
        )
        p_value = min(1.0, tail / (2**n))
        method = "exact_enumeration"
    else:
        mean_w = total / 2.0
        variance = sum(rank * rank for rank in ranks) / 4.0
        if variance <= 0.0:
            p_value = 1.0
        else:
            z = (abs(w_plus - mean_w) - 0.5) / math.sqrt(variance)
            z = max(0.0, z)
            p_value = min(1.0, 2.0 * (1.0 - _normal_cdf(z)))
        method = "normal_approximation_tie_corrected"
    return {
        "test": "wilcoxon_signed_rank_two_sided",
        "n_nonzero": n,
        "w_plus": w_plus,
        "w_minus": w_minus,
        "p_value": p_value,
        "rank_biserial": rank_biserial,
        "method": method,
    }


def holm_bonferroni(p_values: Mapping[str, float]) -> dict[str, float]:
    """Holm-Bonferroni adjusted p-values (family-wise error control)."""
    items = sorted(p_values.items(), key=lambda item: (item[1], item[0]))
    m = len(items)
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for index, (name, p_value) in enumerate(items):
        factor = m - index
        value = min(1.0, max(0.0, float(p_value)) * factor)
        running_max = max(running_max, value)
        adjusted[name] = running_max
    return adjusted
