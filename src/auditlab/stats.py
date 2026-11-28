"""Uncertainty helpers: Wilson intervals, bootstrap CIs, paired comparisons, McNemar."""
from typing import Callable

import numpy as np
from statsmodels.stats.contingency_tables import mcnemar as _mcnemar


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (float(max(0.0, centre - half)), float(min(1.0, centre + half)))


def _resample_idx(rng, n, strata):
    if strata is None:
        return rng.integers(0, n, n)
    idx = []
    for s in np.unique(strata):
        members = np.flatnonzero(strata == s)
        idx.append(rng.choice(members, size=len(members), replace=True))
    return np.concatenate(idx)


def bootstrap_ci(values: np.ndarray, stat: Callable = np.mean, n_boot: int = 2000, seed: int = 0,
                 strata: np.ndarray | None = None) -> tuple[float, float]:
    values = np.asarray(values)
    rng = np.random.default_rng(seed)
    boots = [stat(values[_resample_idx(rng, len(values), strata)]) for _ in range(n_boot)]
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return (float(lo), float(hi))


def paired_bootstrap_diff(a: np.ndarray, b: np.ndarray, metric: Callable, labels: np.ndarray, n_boot: int = 2000,
                          seed: int = 0) -> tuple[float, float, float]:
    """metric(pred, labels) for detector a minus detector b, resampling the same items for both (stratified by label)."""
    a, b, labels = map(np.asarray, (a, b, labels))
    diff = float(metric(a, labels) - metric(b, labels))
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        i = _resample_idx(rng, len(labels), labels)
        boots.append(metric(a[i], labels[i]) - metric(b[i], labels[i]))
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return (diff, float(lo), float(hi))


def mcnemar(a_correct: np.ndarray, b_correct: np.ndarray) -> dict:
    a, b = np.asarray(a_correct, bool), np.asarray(b_correct, bool)
    b01, b10 = int((~a & b).sum()), int((a & ~b).sum())
    table = [[int((a & b).sum()), b10], [b01, int((~a & ~b).sum())]]
    exact = (b01 + b10) < 25
    r = _mcnemar(table, exact=exact, correction=not exact)
    return {"b01": b01, "b10": b10, "statistic": float(r.statistic), "p_value": float(r.pvalue), "exact": exact}
