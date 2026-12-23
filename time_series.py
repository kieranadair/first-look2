import re
from dataclasses import dataclass, field as attribute
from math import isfinite

import pandas as pd

from comparisons import entity_fields, operation_scope
from metadata_review import Review


FREQUENCIES = {"hour": "h", "day": "D", "week": "W-SUN", "month": "M", "quarter": "Q", "year": "Y"}
PRECISION = {"second": 0, "minute": 0, "hour": 0, "day": 1, "month": 3, "year": 5}
COARSER = {
    "hour": ("day", "week", "month", "quarter", "year"),
    "day": ("week", "month", "quarter", "year"),
    "week": (),
    "month": ("quarter", "year"),
    "quarter": ("year",),
    "year": (),
}
NON_ADDITIVE = {"rate", "ratio", "percentage", "average", "balance", "stock"}


@dataclass
class TimePoint:
    date: str
    value: float | None
    status: str
    period: str | None = None
    source_date: str | None = None


@dataclass
class TimeSeries:
    mode: str
    reason: str
    points: list[TimePoint] = attribute(default_factory=list)
    grains: tuple[str, ...] = ()
    grain: str | None = None
    unit: str = ""
    excluded: int = 0


def item_fields(review: Review) -> list[str]:
    return [name for name in review.data
            if review.get("Role", name).value == "category"
            or (review.get("Role", name).value == "identifier"
                and review.get("Entity", name).value)]


def item_labels(review: Review, grouping: str) -> list[str]:
    labels = set(review.data[grouping].dropna())
    ordered = [label for label in review.order(grouping) if label in labels]
    return [*ordered, *sorted(labels.difference(ordered))]


def time_measures(review: Review, date: str) -> list[str]:
    return [name for name in review.data if name != date and review.get("Role", name).value == "number"
            and review.get("Repeated aggregate", name).value != "yes"]


def date_values(review: Review, date: str) -> pd.Series:
    zone = review.get("Time zone", date).value
    tokens = review.data[date]
    has_offsets = tokens.dropna().str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$", case=False)
    if has_offsets.any():
        if not has_offsets.all():
            raise ValueError("Mixed zoned and unzoned timestamps")
        parsed = pd.to_datetime(tokens, format="mixed", errors="coerce", utc=True)
        return parsed.dt.tz_convert(zone or "UTC")
    parsed = pd.to_datetime(tokens, format="mixed", errors="coerce")
    if zone:
        parsed = parsed.dt.tz_localize(zone, ambiguous="NaT", nonexistent="NaT")
    return parsed


def chart_date(date: str) -> str:
    return date if re.search(r"[+-]\d{2}:\d{2}$", date) else date + "Z"


def calendar_problem(review: Review, date: str) -> str:
    if review.get("Date role", date).value == "reference":
        return "This field is a reference date rather than an observation date."
    if ("Mixed recorded precision", (date,)) in review.facts:
        return "This field has mixed recorded date precision. Use dates at a consistent precision."
    if (review.get("Calendar", date).value or "").casefold() != "gregorian":
        return "Establish a Gregorian calendar for this date field."
    return ""


def cadence_problem(review: Review, date: str, dates: pd.Series) -> str:
    if not review.get("Date role", date).value:
        return "Date role is unresolved. Confirm observation, event or reporting period."
    cadence = review.get("Expected cadence", date).value
    if cadence not in FREQUENCIES:
        return "Cadence is irregular or unresolved."
    precisions = [review.get(name, date).value for name in ("Precision", "Recorded precision")]
    if any(precision not in PRECISION or list(FREQUENCIES).index(cadence) < PRECISION[precision]
           for precision in precisions):
        return "The cadence is finer than the recorded date precision."
    if cadence == "hour" and dates.dt.tz is not None and str(dates.dt.tz) not in ("UTC", "Etc/UTC"):
        return "Hourly period coverage uses UTC or an unzoned recorded clock."
    return ""


def calendar_clock(dates: pd.Series) -> pd.Series:
    return dates.dt.tz_localize(None) if dates.dt.tz is not None else dates


def period_grains(clock: pd.Series, candidates: tuple[str, ...], limit: int = 10_000) -> tuple[str, ...]:
    first, last = clock.min(), clock.max()
    return tuple(grain for grain in candidates
                 if last.to_period(FREQUENCIES[grain]).ordinal - first.to_period(FREQUENCIES[grain]).ordinal < limit)


def time_series(review: Review, date: str, grouping: str | None = None, item: str | None = None,
                field: str | None = None, grain: str | None = None, *,
                source_dates: pd.Series | None = None, keep_period_coverage: bool = False,
                operation: str = "value", period_limit: int = 10_000) -> TimeSeries:
    if review.get("Role", date).value != "time":
        return TimeSeries("none", "Select a reviewed time field.")
    if grouping is not None and (grouping not in item_fields(review) or not item):
        return TimeSeries("none", "Select an identified item.")
    distinct = operation == "distinct"
    mean = operation == "mean"
    count = distinct or field is None
    if distinct and (field == grouping or field not in entity_fields(review)):
        return TimeSeries("none", "Distinct counts require a reviewed entity with complete identifiers.")
    if not distinct and field is not None and field not in time_measures(review, date):
        return TimeSeries("none", "Select a numeric measure at the source observation grain.")
    if mean and (field is None or review.get("Mean", *operation_scope(review, field, grouping)).value != "yes"):
        return TimeSeries("none", "Establish that averaging these observations is meaningful.")
    date_role = review.get("Date role", date).value
    problem = calendar_problem(review, date)
    if problem:
        return TimeSeries("none", problem)
    try:
        dates = date_values(review, date) if source_dates is None else source_dates
    except (ValueError, TypeError, KeyError, AttributeError):
        return TimeSeries("none", "The time zone or recorded date format is unsupported.")

    mask = review.data[grouping].eq(item).fillna(False) if grouping else pd.Series(True, index=dates.index)
    selected_dates = dates[mask]
    if distinct and field:
        values = review.data.loc[mask, field]
    elif field:
        values = pd.to_numeric(review.data.loc[mask, field], errors="coerce")
    else:
        values = pd.Series(1.0, index=selected_dates.index)
    rows = pd.DataFrame({"date": selected_dates, "value": values}).dropna(subset=["date"])
    rows = rows.sort_values("date", kind="stable")
    excluded = int(mask.sum()) - len(rows)
    scope: tuple[str, ...] = (date, grouping) if grouping else (date,)
    if distinct and field:
        unit = review.get("Entity", field).value or field
    elif field:
        unit = review.get("Unit", field).value or "Source units"
        scope += (field,)
    else:
        unit = "Rows"
    process = review.get("Process", *scope).value

    def dots(reason: str) -> TimeSeries:
        if distinct or mean or (count and process not in ("event", "flow")):
            return TimeSeries("none", reason, excluded=excluded)
        points = [TimePoint(stamp.isoformat(), float(value), "Observed")
                  if pd.notna(value) and isfinite(value)
                  else TimePoint(stamp.isoformat(), None, "Explicit null")
                  for stamp, value in rows.itertuples(index=False, name=None)]
        if not any(point.value is not None for point in points):
            return TimeSeries("none", reason, points, unit=unit, excluded=excluded)
        return TimeSeries("dots", reason, points, unit=unit, excluded=excluded)

    if rows.empty:
        return TimeSeries("none", "No observations have a usable date for this item.", excluded=excluded)
    if dates.nunique() < 2:
        return dots("Only one observed date. A trend needs more than one date.")
    if not process:
        return dots("Observation process is unresolved. Confirm the Process in metadata review.")
    if count and process not in ("event", "flow"):
        return TimeSeries("none", "Period counts require a confirmed event or flow process.")

    problem = cadence_problem(review, date, dates)
    if problem:
        return dots(f"{problem} Showing recorded times without connecting them.")
    cadence = review.get("Expected cadence", date).value
    assert cadence is not None
    additive = False
    can_coarsen = count
    if field and not distinct and not mean and process in ("event", "flow"):
        kind = review.get("Quantity kind", field).value
        if kind in NON_ADDITIVE:
            return dots("This quantity does not support totals. Check the observation process.")
        additive = review.get("Add across rows", *operation_scope(review, field, grouping)).value == "yes"
        can_coarsen = additive and review.get("Add across time", field).value == "yes"
    calendar_dates = calendar_clock(dates)
    candidates = (cadence, *COARSER[cadence]) if can_coarsen else (cadence,)
    grains = period_grains(calendar_dates, candidates, period_limit)
    if not grains:
        return dots("The observed span is too large for the supported period grains. Showing recorded times.")
    grain = grain if grain is not None and grain in grains else grains[0]
    freq = FREQUENCIES[grain]
    periods = calendar_dates.dt.to_period(freq)
    table_periods = set(periods.dropna())
    start, end = periods.min(), periods.max()
    buckets = rows.groupby(periods)
    observed = buckets.size()
    if not keep_period_coverage and len(observed) > 0 and observed.max() > 1 and not (count or mean):
        if not additive:
            return dots("Multiple observations share a period. No aggregation is supported at this grain.")
        if not can_coarsen and buckets["date"].nunique().max() > 1:
            return dots("Combining different dates needs time additivity.")
    domain = pd.period_range(start, end, freq=freq)
    zero_fill = review.time_absence(scope, item) == "zero_activity" and (count or additive)
    base = FREQUENCIES[cadence]
    base_periods = calendar_dates.dt.to_period(base)
    base_start, base_end = base_periods.min(), base_periods.max()
    counts = base_periods.loc[rows.index].groupby(periods).nunique()
    points = []
    for period in domain:
        label = period.start_time.isoformat()
        has_rows = period in observed
        gap = "Absent" if period in table_periods else "Absent from table"
        if has_rows and (field is not None or distinct):
            bucket = buckets.get_group(period)
            if not (count or mean) and not all(pd.notna(value) and isfinite(value) for value in bucket["value"]):
                points.append(TimePoint(label, None, "Explicit null"))
                continue
            if not (count or mean) and len(bucket) > 1 and (not additive or (
                not can_coarsen and bucket["date"].nunique() > 1
            )):
                points.append(TimePoint(label, None, "Unsupported aggregation"))
                continue
        if grain != cadence:
            first, last = period.asfreq(base, "start"), period.asfreq(base, "end")
            if first < base_start or last > base_end:
                points.append(TimePoint(label, None, "Partial period"))
                continue
            if not zero_fill and counts.get(period, 0) < last.ordinal - first.ordinal + 1:
                points.append(TimePoint(label, None, "Contains absent periods" if has_rows else gap))
                continue
        if not has_rows:
            points.append(TimePoint(label, 0 if zero_fill else None, "Zero activity" if zero_fill else gap))
        else:
            if distinct:
                value = float(bucket["value"].nunique())
            elif count:
                value = float(observed[period])
            elif mean:
                value = float(bucket["value"].dropna().mean())
            else:
                value = float(bucket["value"].astype(float).sum())
            status = "Observed" if isfinite(value) else "Explicit null" if mean else "Unavailable total"
            recorded_stamp = not mean and process in ("snapshot", "rate") and date_role != "period"
            stamp = bucket["date"].iloc[0].isoformat() if recorded_stamp else label
            points.append(TimePoint(stamp, value if isfinite(value) else None, status, label))
    if not any(point.status == "Observed" for point in points):
        return TimeSeries("none", "No complete periods have an observed value at this grain.", points, grains, grain,
                          unit, excluded)
    if sum(point.status == "Observed" for point in points) == 1:
        return TimeSeries("dots", "Only one period has a supported observed value.", points, grains, grain, unit, excluded)
    return TimeSeries("line", "", points, grains, grain, unit, excluded)
