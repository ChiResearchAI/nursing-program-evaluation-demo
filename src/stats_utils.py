"""Small, dependency-light statistics helpers used across the demo."""
from __future__ import annotations

import math

Z95 = 1.959963984540054


def wilson_ci(passed: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score 95% interval for a proportion. Returns (low, high) as fractions."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = passed / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - half, centre + half)


def two_proportion_test(x1: int, n1: int, x2: int, n2: int) -> tuple[float, float, tuple[float, float]]:
    """Difference p1 - p2, two-sided pooled z-test p-value, and unpooled 95% CI of the difference."""
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se_pooled if se_pooled > 0 else 0.0
    pval = math.erfc(abs(z) / math.sqrt(2))
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    diff = p1 - p2
    return diff, pval, (diff - Z95 * se, diff + Z95 * se)


def suppress_small_cells(counts: dict[str, int], threshold: int = 10) -> dict[str, int | None]:
    """Primary and complementary suppression for one row of a disaggregated table.

    Any cell with 0 < n < threshold is suppressed. If exactly one cell is suppressed, the next
    smallest non-zero cell is also suppressed so the hidden value cannot be recovered from the total.
    Suppressed cells are returned as None.
    """
    out: dict[str, int | None] = dict(counts)
    hidden = [k for k, v in counts.items() if 0 < v < threshold]
    for k in hidden:
        out[k] = None
    if len(hidden) == 1:
        candidates = sorted((v, k) for k, v in counts.items() if k not in hidden and v > 0)
        if candidates:
            out[candidates[0][1]] = None
    return out
