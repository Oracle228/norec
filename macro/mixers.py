from __future__ import annotations

from typing import List, Tuple
import statistics


def mix_mean(values: List[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def mix_median(values: List[float]) -> float:
    return statistics.median(values) if values else 0.0


def mix_weighted(values: List[float], weights: List[float]) -> float:
    if not values:
        return 0.0
    if not weights:
        return mix_mean(values)
    s = sum(w * v for v, w in zip(values, weights))
    ws = sum(weights)
    return s / ws if ws else mix_mean(values)


def mix_min_abs(values: List[float]) -> float:
    if not values:
        return 0.0
    return min(values, key=lambda v: abs(v))

