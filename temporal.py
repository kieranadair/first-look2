from dataclasses import dataclass, field as attribute
from itertools import groupby
from math import isfinite
from statistics import mean

import pandas as pd

from distributions import Distribution, distribution
from metadata_review import Review
from time_series import (
    COARSER, FREQUENCIES, PRECISION, TimeSeries, calendar_clock, calendar_problem, date_values, period_grains,
)


def moving_window_limit(view: TimeSeries) -> int:
    if not view.grain or view.mode != "line":
        return 0
    return max((sum(1 for _ in run) for valid, run in
                groupby(view.points, key=lambda point: point.value is not None) if valid), default=0)


def moving_average(view: TimeSeries, window: int) -> list[float | None]:
    if not 2 <= window <= moving_window_limit(view):
        return []
    values = pd.Series([point.value for point in view.points], dtype=float)
    return [value if isfinite(value) else None for value in values.rolling(window).mean()]


def variability_references(view: TimeSeries) -> dict[str, float]:
    if not view.grain or view.mode != "line":
        return {}
    values = [point.value for point in view.points if point.value is not None]
    return {"Low": min(values), "Mean": mean(values), "High": max(values)} if len(values) >= 2 else {}


@dataclass
class PeriodDistributions:
    periods: list[str] = attribute(default_factory=list)
    groups: dict[str, dict[str, Distribution]] = attribute(default_factory=dict)
    grains: tuple[str, ...] = ()
    grain: str | None = None
    reason: str = ""
    partial: set[str] = attribute(default_factory=set)


def period_distributions(review: Review, date: str, field: str, *,
                         grouping: str | None = None, item: str | None = None,
                         grain: str | None = None) -> PeriodDistributions:
    if review.get("Role", date).value != "time":
        return PeriodDistributions(reason="Select a reviewed time field.")
    problem = calendar_problem(review, date)
    if problem:
        return PeriodDistributions(reason=problem)
    try:
        dates = date_values(review, date)
    except (ValueError, TypeError, KeyError, AttributeError):
        return PeriodDistributions(reason="The time zone or recorded date format is unsupported.")
    if dates.nunique() < 2:
        return PeriodDistributions(reason="Comparing period distributions needs more than one observed date.")
    if not review.get("Date role", date).value:
        return PeriodDistributions(reason="Confirm whether the date identifies an observation, event or reporting period.")
    precision = review.get("Precision", date).value
    if precision not in PRECISION:
        return PeriodDistributions(reason="Establish the recorded date precision.")
    source = distribution(review, field)
    if source is None:
        return PeriodDistributions(reason="Select a reviewed row-level measurement.")
    if grouping and review.get("Role", grouping).value not in ("category", "identifier"):
        return PeriodDistributions(reason="Select a reviewed item field.")
    clock = calendar_clock(dates)
    labels = review.data[grouping].fillna("").tolist() if grouping else ["Whole table"] * len(dates)
    observations = [(obs.row - 1, obs) for obs in source.observations]
    selected = [(position, obs) for position, obs in observations
                if labels[position] and (item is None or labels[position] == item) and pd.notna(clock.iat[position])]
    if not selected:
        return PeriodDistributions(reason="No valid dated values for this selection.")
    cadence = review.get("Expected cadence", date).value
    positions = [position for position, _ in selected]
    observed_dates = clock.iloc[positions]
    observed_groups = [labels[position] for position in positions]
    candidates = tuple(FREQUENCIES)[PRECISION[precision]:]
    if cadence in FREQUENCIES:
        candidates = candidates[candidates.index(cadence):] if cadence in candidates else candidates
    if dates.dt.tz is not None and str(dates.dt.tz) not in ("UTC", "Etc/UTC"):
        candidates = tuple(candidate for candidate in candidates if candidate != "hour")
    supported = []
    for candidate in period_grains(clock, candidates):
        by_period = observed_dates.dt.to_period(FREQUENCIES[candidate])
        if by_period.nunique() >= 2 and observed_dates.groupby([by_period, observed_groups]).size().max() >= 2:
            supported.append(candidate)
    grains = tuple(supported)
    if not grains or (grain is not None and grain not in grains):
        return PeriodDistributions(grains=grains, reason="Comparing distributions needs at least two periods "
                                   "and multiple observations within a period.")
    grain = grain or grains[0]
    buckets = clock.dt.to_period(FREQUENCIES[grain])
    periods = [str(period) for period in pd.period_range(buckets.min(), buckets.max(), freq=FREQUENCIES[grain])]
    partial = set()
    if cadence in COARSER and grain in COARSER[cadence]:
        base = FREQUENCIES[cadence]
        first, last = buckets.min(), buckets.max()
        if first.asfreq(base, "start") < clock.min().to_period(base):
            partial.add(str(first))
        if last.asfreq(base, "end") > clock.max().to_period(base):
            partial.add(str(last))
    groups: dict[str, dict[str, Distribution]] = {}
    for position, obs in selected:
        period = str(buckets.iat[position])
        group = groups.setdefault(labels[position], {})
        if period not in group:
            group[period] = Distribution(source.field, source.unit, source.grain, [])
        group[period].observations.append(obs)
    order = review.order(grouping) if grouping else ()
    names = [label for label in order if label in groups]
    names.extend(sorted(groups.keys() - set(names)))
    return PeriodDistributions(periods, {name: groups[name] for name in names}, grains, grain, partial=partial)
