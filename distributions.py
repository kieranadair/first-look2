from dataclasses import dataclass
from functools import cached_property
from math import ceil, isfinite, log2
from statistics import quantiles

import numpy as np

from metadata_review import Review


@dataclass(frozen=True)
class Observation:
    row: int
    value: float


@dataclass
class Intervals:
    edges: list[float]
    counts: list[int]

    @property
    def polygon(self) -> list[tuple[float, int]]:
        return [((left + right) / 2, count)
                for left, right, count in zip(self.edges, self.edges[1:], self.counts)]


@dataclass
class Distribution:
    field: str
    unit: str
    grain: str
    observations: list[Observation]

    @cached_property
    def values(self) -> list[float]:
        return [item.value for item in self.observations]

    @cached_property
    def quartiles(self) -> tuple[float, float, float]:
        if len(self.values) == 1:
            value = self.values[0]
            return value, value, value
        q1, median, q3 = quantiles(self.values, n=4, method="inclusive")
        return float(q1), float(median), float(q3)

    @cached_property
    def box(self) -> tuple[float, float, float, float, float] | None:
        q1, median, q3 = self.quartiles
        if len(self.values) < 4 or q1 == q3:
            return None
        margin = 1.5 * (q3 - q1)
        low = next(v for v in self.values if v >= q1 - margin)
        high = next(v for v in reversed(self.values) if v <= q3 + margin)
        return low, q1, median, q3, high

    @cached_property
    def max_bins(self) -> int:
        values = self.values
        span = values[-1] - values[0]
        if not span:
            return 0
        increment = min(b - a for a, b in zip(values, values[1:]) if b > a)
        return max(2, int(min(30, len(values), span / increment + 1e-9)))

    @property
    def default_bins(self) -> int:
        return min(self.max_bins, 1 + ceil(log2(len(self.observations))))

    def intervals(self, bins: int) -> Intervals:
        if not 2 <= bins <= self.max_bins:
            raise ValueError("Unsupported interval count")
        counts, edges = np.histogram(self.values, bins=bins)
        return Intervals(edges.tolist(), counts.tolist())


def distributions(review: Review) -> dict[str, Distribution]:
    result = {}
    grain = review.get("Row meaning").value or "Source row"
    for field, series in review.data.items():
        if review.get("Role", field).value != "number":
            continue
        observations = [Observation(index + 1, value) for index, token in series.dropna().items()
                        if isfinite(value := float(token))]
        if observations:
            unit = review.get("Unit", field).value or "Source units"
            observations.sort(key=lambda item: item.value)
            result[field] = Distribution(field, unit, grain, observations)
    return result
