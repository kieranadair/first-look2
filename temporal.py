from dataclasses import dataclass, field as attribute
from itertools import groupby
from math import isfinite
from statistics import mean

import pandas as pd

from distributions import Distribution, distribution
from metadata_review import Review
from time_series import (
    FREQUENCIES, TimeSeries, cadence_problem, calendar_clock, calendar_problem, date_values, period_grains,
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
    problem = cadence_problem(review, date, dates)
    if problem:
        return PeriodDistributions(reason=problem)
    source = distribution(review, field)
    if source is None:
        return PeriodDistributions(reason="Select a reviewed row-level measurement.")
    if grouping and review.get("Role", grouping).value not in ("category", "identifier"):
        return PeriodDistributions(reason="Select a reviewed item field.")
    clock = calendar_clock(dates)
    labels = review.data[grouping].fillna("").tolist() if grouping else ["Whole table"] * len(dates)
    observations = [obs for obs in source.observations if labels[obs.row - 1]
                    and (item is None or labels[obs.row - 1] == item) and pd.notna(clock.iat[obs.row - 1])]
    if not observations:
        return PeriodDistributions(reason="No valid dated values for this selection.")
    cadence = review.get("Expected cadence", date).value
    assert cadence is not None
    positions = [obs.row - 1 for obs in observations]
    observed_dates = clock.iloc[positions]
    observed_groups = [labels[position] for position in positions]
    supported = []
    for candidate in period_grains(clock, cadence, True):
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
    groups: dict[str, dict[str, Distribution]] = {}
    for obs in observations:
        index = obs.row - 1
        period = str(buckets.iat[index])
        group = groups.setdefault(labels[index], {})
        if period not in group:
            group[period] = Distribution(source.field, source.unit, source.grain, [])
        group[period].observations.append(obs)
    order = review.order(grouping) if grouping else ()
    names = [label for label in order if label in groups]
    names.extend(sorted(groups.keys() - set(names)))
    return PeriodDistributions(periods, {name: groups[name] for name in names}, grains, grain)
