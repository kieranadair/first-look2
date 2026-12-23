from dataclasses import dataclass, field as attribute, replace
from math import isfinite

import pandas as pd

from comparisons import entity_fields, operation_scope
from metadata_review import Review
from time_series import FREQUENCIES, TimeSeries, calendar_clock, date_values, time_measures, time_series


MAX_SHIFT = 12


@dataclass(frozen=True)
class SeriesSpec:
    field: str | None
    item: str | None = None
    operation: str = "value"


def series_choices(review: Review, date: str, grouping: str | None) -> dict[str, SeriesSpec]:
    measures = time_measures(review, date)
    choices = {f"Value of {field}": SeriesSpec(field) for field in measures}
    choices["Row count"] = SeriesSpec(None)
    for field in entity_fields(review):
        if field != grouping:
            choices[f"Distinct count of {field}"] = SeriesSpec(field, operation="distinct")
    for field in measures:
        if review.get("Mean", *operation_scope(review, field, grouping)).value == "yes":
            choices[f"Mean of {field}"] = SeriesSpec(field, operation="mean")
    return choices


@dataclass
class TimeComparison:
    series: dict[str, TimeSeries] = attribute(default_factory=dict)
    grains: tuple[str, ...] = ()
    grain: str | None = None
    shared_scale: bool = False
    baselines: list[str] = attribute(default_factory=list)
    processes: dict[str, str | None] = attribute(default_factory=dict)

    def indexed(self, baseline: str) -> dict[str, TimeSeries]:
        if baseline not in self.baselines:
            return {}
        result = {}
        for name, view in self.series.items():
            base = next(point.value for point in view.points if point.date == baseline)
            assert base is not None and base > 0
            points = []
            for point in view.points:
                if point.value is None:
                    points.append(point)
                    continue
                value = point.value / base * 100
                points.append(replace(point, value=value) if isfinite(value)
                              else replace(point, value=None, status="Index outside numeric range"))
            result[name] = replace(view, unit="Index", points=points)
        return result

    def shifts(self, reference: str, moved: str) -> list[int]:
        if reference == moved or self.grain is None:
            return []
        if not self.processes.get(reference) or self.processes.get(reference) != self.processes.get(moved):
            return []
        first, second = self.series[reference], self.series[moved]
        if any(view.grain != self.grain or view.mode != "line" for view in (first, second)):
            return []
        left = {index for index, point in enumerate(first.points) if point.value is not None}
        right = {index for index, point in enumerate(second.points) if point.value is not None}
        limit = min(MAX_SHIFT, len(first.points) - 1)
        return [offset for offset in range(-limit, limit + 1) if offset
                and sum(index + offset in left for index in right) >= 3]

    def shifted(self, reference: str, moved: str, offset: int) -> dict[str, TimeSeries]:
        if offset not in self.shifts(reference, moved):
            return {}
        first, second = self.series[reference], self.series[moved]
        aligned = [replace(point, date=point.period or point.date, source_date=point.date) for point in first.points]
        shifted = [replace(point, date=aligned[index + offset].date,
                           period=aligned[index + offset].period, source_date=point.date)
                   for index, point in enumerate(second.points) if 0 <= index + offset < len(first.points)]
        return {reference: replace(first, points=aligned), moved: replace(second, points=shifted)}


def index_supported(review: Review, spec: SeriesSpec) -> bool:
    if spec.field is None or spec.operation == "distinct":
        return True
    meaning = review.get("Meaningful zero", spec.field).value
    if meaning:
        return meaning == "yes"
    return review.get("Quantity kind", spec.field).value in {
        "amount", "flow", "stock", "balance", "ratio", "percentage",
    }


def usable_dates(view: TimeSeries) -> set[str]:
    return {point.date for point in view.points if point.value is not None}


def compare_time(review: Review, date: str, specs: dict[str, SeriesSpec], *,
                 grouping: str | None = None, grain: str | None = None) -> TimeComparison:
    if review.get("Role", date).value != "time":
        return TimeComparison()
    try:
        dates = date_values(review, date)
    except (ValueError, TypeError, KeyError, AttributeError):
        return TimeComparison({name: TimeSeries("none", "The time zone or recorded date format is unsupported.")
                               for name in specs})

    def load(period: str | None) -> dict[str, TimeSeries]:
        return {name: time_series(review, date, grouping, spec.item, spec.field, period,
                                  source_dates=dates, keep_period_coverage=True, operation=spec.operation)
                for name, spec in specs.items()}

    native = load(None)
    regular = [view for view in native.values() if view.grains]
    grains = tuple(candidate for candidate in regular[0].grains
                   if all(candidate in view.grains for view in regular)) if regular else ()
    grain = grain if grain in grains else grains[0] if grains else None
    views = load(grain) if grain and any(view.grain != grain for view in regular) else native
    comparison = TimeComparison(views, grains, grain)
    for name, spec in specs.items():
        scope: tuple[str, ...] = (date, grouping) if grouping else (date,)
        if spec.field is not None and spec.operation != "distinct":
            scope += (spec.field,)
        fact = review.facts.get(("Process", scope))
        process = fact.value if fact else None
        comparison.processes[name] = "activity" if process in ("event", "flow") else process
    if len(views) < 2 or any(view.mode == "none" for view in views.values()):
        return comparison
    common = set.intersection(*(usable_dates(view) for view in views.values()))
    if len(common) < 2:
        return comparison
    same_measure = len({(spec.field, spec.operation) for spec in specs.values()}) == 1
    units = {review.get("Unit", spec.field).value if spec.field and spec.operation != "distinct" else None
             for spec in specs.values()}
    kinds = {review.get("Quantity kind", spec.field).value if spec.field and spec.operation != "distinct" else None
             for spec in specs.values()}
    price_bases = [basis for spec in specs.values() if spec.field is not None
                   and (basis := review.facts.get(("Price basis", (spec.field,)))) is not None]
    compatible_prices = not price_bases or (
        len(price_bases) == len(specs) and all(basis.value == "nominal" for basis in price_bases)
    )
    comparison.shared_scale = len(set(comparison.processes.values())) == 1 and (
        same_measure or (len(units) == 1 and None not in units and len(kinds) == 1 and None not in kinds
                         and compatible_prices and len({spec.operation for spec in specs.values()}) == 1)
    )
    if grain and all(view.grain == grain for view in views.values()) and all(
        index_supported(review, spec) for spec in specs.values()
    ):
        positive = [{point.date for point in view.points if point.value is not None and point.value > 0}
                    for view in views.values()]
        comparison.baselines = sorted(common.intersection(*positive))
    return comparison


@dataclass
class InflationAdjustment:
    nominal: TimeSeries
    source: str = ""
    index_field: str = ""
    prices: dict[str, float] = attribute(default_factory=dict)
    baselines: list[str] = attribute(default_factory=list)
    reason: str = ""

    def adjusted(self, baseline: str) -> TimeSeries:
        if baseline not in self.baselines:
            return TimeSeries("none", "A supported reference period is required for constant prices.")
        points = []
        for point in self.nominal.points:
            if point.value is None:
                points.append(point)
                continue
            price = self.prices.get(point.period or point.date)
            if price is None:
                points.append(replace(point, value=None, status="Price index unavailable"))
                continue
            value = point.value * (self.prices[baseline] / price)
            points.append(replace(point, value=value) if isfinite(value)
                          else replace(point, value=None, status="Adjusted value outside numeric range"))
        return replace(self.nominal, points=points)


def inflation_adjustment(review: Review, date: str, spec: SeriesSpec, view: TimeSeries, *,
                         grouping: str | None = None) -> InflationAdjustment:
    result = InflationAdjustment(view)
    if spec.field is None or spec.operation == "distinct":
        return result
    basis = review.facts.get(("Price basis", (spec.field,)))
    if basis is None:
        return result
    if basis.value != "nominal":
        result.reason = ("This series already uses constant prices." if basis.value == "constant"
                         else "Confirm a nominal price basis in metadata review.")
        return result
    if not view.grain or view.mode != "line" or view.grain != review.get("Expected cadence", date).value:
        result.reason = "Constant-price adjustment requires a supported series at its native cadence."
        return result
    index = review.facts.get(("Price index", (date, spec.field)))
    source = review.facts.get(("Price index source and geography", (date, spec.field)))
    if (not index or not index.value or not source or not source.value
            or any(fact.origin != "Analyst" for fact in (basis, index, source))):
        result.reason = "Confirm the price basis, applicable index column, source and geography in metadata review."
        return result
    try:
        dates = calendar_clock(date_values(review, date))
    except (ValueError, TypeError, KeyError, AttributeError):
        return result
    periods = dates.dt.to_period(FREQUENCIES[view.grain])
    prices = pd.to_numeric(review.data[index.value], errors="coerce")
    if grouping is not None and spec.item is not None:
        prices = prices[review.data[grouping].eq(spec.item).fillna(False)]
    for period, values in prices.groupby(periods):
        observed = values.dropna().unique()
        if len(observed) == 1 and isfinite(observed[0]) and observed[0] > 0:
            result.prices[period.start_time.isoformat()] = float(observed[0])
    baselines = [point.period or point.date for point in view.points
                 if point.value is not None and (point.period or point.date) in result.prices]
    if len(baselines) >= 2:
        result.source, result.index_field, result.baselines = source.value, index.value, baselines
    else:
        result.reason = "At least two plotted periods need positive and unambiguous price index values."
    return result
