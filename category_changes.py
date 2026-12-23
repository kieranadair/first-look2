from dataclasses import dataclass, field as attribute, replace
from math import fsum, isfinite

from comparisons import entity_fields, operation_scope
from metadata_review import Review
from time_series import FREQUENCIES, TimePoint, date_values, item_fields, time_measures, time_series


@dataclass
class CategoryChanges:
    periods: list[str] = attribute(default_factory=list)
    items: dict[str, dict[str, TimePoint]] = attribute(default_factory=dict)
    grains: tuple[str, ...] = ()
    grain: str | None = None
    unit: str = ""
    reason: str = ""
    wholes: dict[str, float] = attribute(default_factory=dict)
    share_reasons: dict[str, str] = attribute(default_factory=dict)
    excluded: int = 0

    def points(self, item: str, periods: list[str], *, shares: bool = False) -> list[TimePoint]:
        points = []
        for period in periods:
            point = self.items[item].get(period, TimePoint(period, None, "No usable dated records"))
            if shares:
                if period not in self.wholes:
                    point = replace(point, value=None, status=self.share_reasons[period])
                elif point.value is not None:
                    point = replace(point, value=point.value / self.wholes[period] * 100)
            points.append(point)
        return points

    def comparable_endpoints(self, items: list[str], periods: list[str], *, shares: bool = False) -> bool:
        pairs = [self.points(item, periods, shares=shares) for item in items]
        complete = [pair for pair in pairs if all(point.value is not None for point in pair)]
        return all(len({point.date for point in endpoint if point.status == "Observed"}) <= 1
                   for endpoint in zip(*complete))


def share_whole(points: list[TimePoint], unnamed: bool, eligible: bool) -> tuple[float | None, str]:
    if not eligible:
        return None, "Shares need counts or an additive total across items."
    if unnamed:
        return None, "Some dated rows have no item identity."
    if any(p.value is None and p.status not in ("Absent", "Absent from table") for p in points):
        return None, "A recorded item has an undefined contribution or incomplete period."
    values = [p.value for p in points if p.value is not None]
    if any(value < 0 for value in values):
        return None, "Ordinary shares require nonnegative contributions."
    try:
        whole = fsum(values)
    except OverflowError:
        return None, "The period whole is not finite."
    if not isfinite(whole) or whole <= 0:
        return None, "Shares need a positive finite whole."
    return whole, ""


def share_eligible(review: Review, date: str, grouping: str, field: str | None, operation: str) -> bool:
    if field is None or operation == "distinct":
        return True
    return (operation == "value" and review.get("Process", date, grouping, field).value in ("event", "flow")
            and review.get("Add across rows", field).value == "yes"
            and review.get("Add across rows", *operation_scope(review, field, grouping)).value == "yes")


def category_changes(review: Review, date: str, grouping: str,
                     field: str | None = None, grain: str | None = None, *,
                     operation: str = "value") -> CategoryChanges:
    if grouping not in item_fields(review):
        return CategoryChanges(reason="Select a reviewed category or identified entity.")
    if review.get("Role", date).value != "time":
        return CategoryChanges(reason="Select a reviewed time field.")
    try:
        dates = date_values(review, date)
    except (ValueError, TypeError, KeyError, AttributeError):
        return CategoryChanges(reason="The time zone or recorded date format is unsupported.")
    excluded = int(dates.isna().sum())
    groups = review.data[grouping]
    labels = set(groups[dates.notna()].dropna())
    ordered = [label for label in review.order(grouping) if label in labels]
    ordered.extend(sorted(labels.difference(ordered)))
    if len(ordered) < 2:
        return CategoryChanges(reason="Category changes need at least two identified items with usable dates.",
                               excluded=excluded)
    views = {item: time_series(review, date, grouping, item, field, grain,
                              source_dates=dates, keep_period_coverage=True, operation=operation)
             for item in ordered}
    reference = next((view for view in views.values() if view.grain), None)
    if reference is None or not reference.grain:
        reason = next((view.reason for view in views.values() if view.reason), "")
        return CategoryChanges(reason=reason or "Establish a reviewed period calculation before comparing endpoints.",
                               excluded=excluded)

    periods = [point.period or point.date for point in reference.points]
    result = CategoryChanges(periods, {
        item: {point.period or point.date: point for point in view.points} if view.grain else {}
        for item, view in views.items()
    }, reference.grains, reference.grain, reference.unit, excluded=excluded)
    if not any(point.value is not None for item in result.items.values() for point in item.values()):
        result.reason = "No usable values at this grain. Review period coverage or choose another period."
    distinct = operation == "distinct"
    eligible = share_eligible(review, date, grouping, field, operation)
    clock = dates.dt.tz_localize(None) if dates.dt.tz is not None else dates
    buckets = clock.dt.to_period(FREQUENCIES[reference.grain])
    unnamed = {period.start_time.isoformat() for period in buckets[groups.isna()].dropna()}
    overlap = set()
    if distinct and field is not None:
        memberships = groups.groupby([buckets, review.data[field]]).nunique()
        overlap = {period.start_time.isoformat() for period, _ in memberships[memberships > 1].index}
    mixed_dates = set()
    if eligible and operation == "value" and field is not None and review.get("Add across time", field).value != "yes":
        stamps = dates.groupby(buckets).nunique()
        mixed_dates = {period.start_time.isoformat() for period in stamps[stamps > 1].index}
    for period in periods:
        points = [result.points(item, [period])[0] for item in ordered]
        if period in overlap:
            whole, reason = None, "The same entity contributes to multiple items this period."
        elif period in mixed_dates:
            whole, reason = None, "Combining these contributions needs time additivity."
        else:
            whole, reason = share_whole(points, period in unnamed, eligible)
        if whole is not None:
            result.wholes[period] = whole
        else:
            result.share_reasons[period] = reason
    return result
