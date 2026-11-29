"""Small statistics helpers: Wilson intervals, bootstrap intervals, Cohen's kappa."""
import math

import numpy as np


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float, float]:
    """Proportion k/n with its Wilson 95% interval. Returns (p, lo, hi); n == 0 gives NaNs."""
    if n == 0:
        return (math.nan, math.nan, math.nan)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def bootstrap_ci(y_true, y_pred, metric, n_boot: int = 2000, seed: int = 7) -> tuple[float, float, float]:
    """Point value and 95% percentile bootstrap interval of metric(y_true, y_pred)."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    rng = np.random.default_rng(seed)
    n = len(y_true)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        v = metric(y_true[idx], y_pred[idx])
        if not math.isnan(v):
            vals.append(v)
    return (metric(y_true, y_pred), float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)))


def recall(y_true, y_pred) -> float:
    pos = y_true == 1
    return float(y_pred[pos].mean()) if pos.any() else math.nan


def fpr(y_true, y_pred) -> float:
    neg = y_true == 0
    return float(y_pred[neg].mean()) if neg.any() else math.nan


def cohen_kappa(a, b) -> float:
    a, b = list(a), list(b)
    n = len(a)
    labels = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)
