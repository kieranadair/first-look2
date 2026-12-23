from dataclasses import dataclass
from functools import cached_property
from math import ceil, isfinite, log2, ulp
from statistics import quantiles
from typing import NamedTuple

import numpy as np

from metadata_review import Review


@dataclass(frozen=True)
class Observation:
    row: int
    value: float


class Box(NamedTuple):
    low: float
    q1: float
    median: float
    q3: float
    high: float

    def outside(self, value: float) -> bool:
        return not self.low <= value <= self.high


@dataclass
class Intervals:
    edges: list[float]
    counts: list[int]

    @property
    def midpoints(self) -> list[float]:
        return [left + (right - left) / 2 for left, right in zip(self.edges, self.edges[1:])]

    @property
    def polygon(self) -> list[tuple[float, int]]:
        return list(zip(self.midpoints, self.counts))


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
    def box(self) -> Box | None:
        q1, median, q3 = self.quartiles
        if len(self.values) < 4 or q1 == q3:
            return None
        margin = 1.5 * (q3 - q1)
        low = next(v for v in self.values if v >= q1 - margin)
        high = next(v for v in reversed(self.values) if v <= q3 + margin)
        return Box(low, q1, median, q3, high)

    @cached_property
    def max_bins(self) -> int:
        values = self.values
        span = values[-1] - values[0]
        if not isfinite(span) or span < 4 * max(ulp(values[0]), ulp(values[-1])):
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


def distribution(review: Review, field: str) -> Distribution | None:
    if review.get("Role", field).value != "number" or review.get("Repeated aggregate", field).value == "yes":
        return None
    observations = [Observation(index + 1, value) for index, token in review.data[field].dropna().items()
                    if isfinite(value := float(token))]
    if not observations:
        return None
    observations.sort(key=lambda item: item.value)
    return Distribution(field, review.get("Unit", field).value or "Source units",
                        review.get("Row meaning").value or "Source row", observations)


def distributions(review: Review) -> dict[str, Distribution]:
    return {field: view for field in review.data if (view := distribution(review, field)) is not None}


PERCENTILES = (0, 1, 5, *range(10, 95, 5), 95, 99, 100)


class PercentileMatch(NamedTuple):
    percentile: int
    first: float
    second: float

    @property
    def difference(self) -> float:
        return self.second - self.first


@dataclass
class GroupedDistribution:
    groups: dict[str, Distribution]

    @cached_property
    def pooled(self) -> Distribution:
        first = next(iter(self.groups.values()))
        observations = sorted(
            (obs for group in self.groups.values() for obs in group.observations),
            key=lambda obs: obs.value,
        )
        return Distribution(first.field, first.unit, first.grain, observations)

    def can_compare(self, first: str, second: str) -> bool:
        if first == second:
            return False
        left, right = self.groups[first].values, self.groups[second].values
        return (len(left) >= 2 and len(right) >= 2
                and isfinite(max(left[-1], right[-1]) - min(left[0], right[0])))

    @cached_property
    def pair_groups(self) -> list[str]:
        return [name for name in self.groups if any(self.can_compare(name, other) for other in self.groups)]

    def pair_partners(self, first: str) -> list[str]:
        return [name for name in self.pair_groups if self.can_compare(first, name)]

    def ranked_points(self, group: str) -> list[tuple[float, float, int]]:
        observations = self.groups[group].observations
        return [(100 * (rank + 0.5) / len(observations), obs.value, obs.row)
                for rank, obs in enumerate(observations)]

    def matched_percentiles(self, first: str, second: str) -> list[PercentileMatch]:
        positions = np.array(PERCENTILES) / 100
        left = np.quantile(self.groups[first].values, positions, method="linear")
        right = np.quantile(self.groups[second].values, positions, method="linear")
        return [PercentileMatch(p, a, b)
                for p, a, b in zip(PERCENTILES, left.tolist(), right.tolist())]

    def frequencies(self, count: int) -> tuple[Intervals, dict[str, list[float]]]:
        intervals = self.pooled.intervals(count)
        percentages = {}
        for name, group in self.groups.items():
            counts, _ = np.histogram(group.values, bins=intervals.edges)
            percentages[name] = (100 * counts / len(group.values)).tolist()
        return intervals, percentages


def grouped_distributions(review: Review, view: Distribution) -> dict[str, GroupedDistribution]:
    result = {}
    for field in review.groupings():
        labels = review.data[field].fillna("").tolist()
        groups: dict[str, Distribution] = {}
        for obs in view.observations:
            label = labels[obs.row - 1]
            if not label:
                continue
            if label not in groups:
                groups[label] = Distribution(view.field, view.unit, view.grain, [])
            groups[label].observations.append(obs)
        if len(groups) >= 2:
            order = review.order(field) or tuple(sorted(groups))
            result[field] = GroupedDistribution({label: groups[label] for label in order if label in groups})
    return result
