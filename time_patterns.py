from calendar import day_name, month_abbr, monthrange
from dataclasses import dataclass, field as attribute
from datetime import datetime
from math import isfinite
from statistics import mean
from typing import Callable

from metadata_review import Review
from time_series import TimePoint, TimeSeries, time_series


PATTERN_PERIOD_LIMIT = 50_000
HEATMAP_MIN_OBSERVATIONS = 14
HORIZON_MIN_OBSERVATIONS = 24
HORIZON_BANDS = 3
DENSE_COVERAGE_DIVISOR = 4

CYCLE_POSITIONS: dict[str, dict[str, tuple[tuple[str, ...], Callable[[datetime], int]]]] = {
    "hour": {"Hour of day": (tuple(f"{hour:02d}:00" for hour in range(24)), lambda stamp: stamp.hour)},
    "day": {
        "Day of week": (tuple(day_name), lambda stamp: stamp.weekday()),
        "Day of month": (tuple(str(day) for day in range(1, 32)), lambda stamp: stamp.day - 1),
    },
    "week": {"ISO week of year": (tuple(str(week) for week in range(1, 54)),
                                 lambda stamp: stamp.isocalendar().week - 1)},
    "month": {"Month of year": (tuple(month_abbr)[1:], lambda stamp: stamp.month - 1)},
    "quarter": {"Quarter of year": (("Q1", "Q2", "Q3", "Q4"), lambda stamp: (stamp.month - 1) // 3)},
}


def pattern_series(review: Review, date: str, grouping: str | None = None, item: str | None = None,
                   field: str | None = None, grain: str | None = None, *, operation: str = "value") -> TimeSeries:
    return time_series(review, date, grouping, item, field, grain, keep_period_coverage=True,
                       period_limit=PATTERN_PERIOD_LIMIT, operation=operation)


def has_dense_coverage(view: TimeSeries, minimum: int) -> bool:
    observed = sum(point.status == "Observed" for point in view.points)
    usable = sum(point.value is not None for point in view.points)
    return observed >= minimum and usable * DENSE_COVERAGE_DIVISOR >= len(view.points)


@dataclass
class CalendarHeatmap:
    grain: str = ""
    columns: list[str] = attribute(default_factory=list)
    rows: tuple[int, ...] = ()
    points: dict[tuple[str, int], TimePoint] = attribute(default_factory=dict)

    def cell(self, column: str, row: int) -> TimePoint:
        point = self.points.get((column, row))
        if point is not None:
            return point
        if self.grain == "day":
            month = datetime.fromisoformat(column + "-01")
            if row > monthrange(month.year, month.month)[1]:
                return TimePoint(column, None, "No such calendar day")
        return TimePoint(column, None, "Outside observed span")


def calendar_heatmap(view: TimeSeries) -> CalendarHeatmap:
    if view.grain not in ("hour", "day") or not has_dense_coverage(view, HEATMAP_MIN_OBSERVATIONS):
        return CalendarHeatmap()
    hourly = view.grain == "hour"
    cells = {}
    for point in view.points:
        stamp = datetime.fromisoformat(point.period or point.date)
        column, row = ((stamp.date().isoformat(), stamp.hour) if hourly else (stamp.strftime("%Y-%m"), stamp.day))
        cells[column, row] = point
    observed = [(column, row) for (column, row), point in cells.items() if point.status == "Observed"]
    if len({column for column, _ in observed}) < 2 or len({row for _, row in observed}) < 2:
        return CalendarHeatmap()
    return CalendarHeatmap(view.grain, list(dict.fromkeys(column for column, _ in cells)),
                           tuple(range(24) if hourly else range(1, 32)), cells)


@dataclass
class CyclePosition:
    label: str
    points: list[TimePoint] = attribute(default_factory=list)
    count: int = 0
    average: float | None = None


def recurring_cycles(view: TimeSeries) -> dict[str, list[CyclePosition]]:
    positions = CYCLE_POSITIONS.get(view.grain or "", {})
    if not positions:
        return {}
    stamps = [datetime.fromisoformat(point.period or point.date) for point in view.points]
    result = {}
    for name, (labels, position_of) in positions.items():
        groups = [CyclePosition(label) for label in labels]
        for stamp, point in zip(stamps, view.points):
            groups[position_of(stamp)].points.append(point)
        for group in groups:
            values = [point.value for point in group.points if point.value is not None]
            group.count = len(values)
            group.average = mean(values) if values else None
        if sum(group.count > 0 for group in groups) >= 2 and any(group.count > 1 for group in groups):
            result[name] = groups
    return result


@dataclass
class Horizon:
    baseline: float
    width: float
    view: TimeSeries

    def band(self, point: TimePoint, sign: int, index: int) -> float | None:
        if point.value is None:
            return None
        deviation = (point.value - self.baseline) * sign
        return max(0.0, min(self.width, deviation - index * self.width))


def horizon_profile(view: TimeSeries) -> Horizon | None:
    if not view.grain or view.mode != "line":
        return None
    if not has_dense_coverage(view, HORIZON_MIN_OBSERVATIONS):
        return None
    values = [point.value for point in view.points if point.value is not None]
    baseline = mean(values)
    width = max(abs(min(values) - baseline), abs(max(values) - baseline)) / HORIZON_BANDS
    return Horizon(baseline, width, view) if isfinite(width) and width > 0 else None
