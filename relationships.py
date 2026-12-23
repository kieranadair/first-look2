from dataclasses import dataclass, field, replace
from math import ceil, isfinite, log10, sqrt

import numpy as np
import pandas as pd

from comparisons import Calculation, compare
from metadata_review import Review


@dataclass(frozen=True)
class PairedPoint:
    identity: int | str
    x: float
    y: float


@dataclass
class Relationship:
    points: list[PairedPoint] = field(default_factory=list)
    population: int = 0
    key: str | None = None
    reason: str = ""


def quantitative_fields(review: Review) -> list[str]:
    return [name for name in review.data if review.get("Role", name).value == "number"]


def relationship_keys(review: Review) -> list[str]:
    return [name for name in review.data if review.get("Role", name).value == "identifier"
            and review.get("Entity", name).value and review.data[name].notna().all()]


def relationship(review: Review, x: str, y: str) -> Relationship:
    if x == y or any(review.get("Role", name).value != "number" for name in (x, y)):
        return Relationship(reason="Choose two different quantitative fields.")
    left, right = (review.get("Measurement key", name).value for name in (x, y))
    if left != right:
        return Relationship(reason="Both measurements need the same observation grain.")
    if not left and any(review.get("Repeated aggregate", name).value == "yes" for name in (x, y)):
        return Relationship(reason="A repeated aggregate needs a reviewed entity key to establish its observation grain.")
    values = review.data[[x, y]].apply(pd.to_numeric, errors="coerce", dtype_backend="numpy_nullable")
    values = values.replace([np.inf, -np.inf], np.nan)
    if left:
        if left not in relationship_keys(review):
            return Relationship(reason="Entity grain requires a reviewed identifier with complete keys.")
        grouped = values.groupby(review.data[left], sort=False)
        if grouped.nunique().gt(1).any().any():
            return Relationship(reason=f"Some {left} values have conflicting measurements at this grain.")
        values = grouped.first()
    else:
        values.index = values.index + 1
    points = [PairedPoint(identity, float(a), float(b)) for identity, a, b in values.dropna().itertuples(name=None)]
    reason = "" if points else "No observations have usable values for both measures."
    return Relationship(points, len(values), left, reason)


def entity_calculations(review: Review, key: str) -> dict[str, Calculation]:
    calculations = {}
    groups = review.data[key]
    source = compare(review, key, by_entity=True)
    for label, calc in source.available.items():
        if calc.operation in ("valid", "coverage"):
            continue
        if any(review.get("Role", name).value == "number" and (
            review.get("Repeated aggregate", name).value == "yes" or review.get("Measurement key", name).value
        ) for name in calc.inputs):
            continue
        complete = review.data[list(calc.inputs)].notna().all(axis=1).groupby(groups).all()
        values: dict[str, float | None] = {entity: value for entity, value in calc.values.items()
                                          if value is not None and isfinite(value) and complete.get(entity, False)}
        if values:
            calculations[label] = replace(calc, values=values)
    for name in quantitative_fields(review):
        if review.get("Measurement key", name).value != key:
            continue
        groups_of_values = pd.to_numeric(review.data[name], errors="coerce").groupby(groups)
        if groups_of_values.nunique().gt(1).any():
            continue
        values = {entity: float(value) for entity, value in groups_of_values.first().dropna().items() if isfinite(value)}
        if values:
            label = f"Value of {name}"
            calculations[label] = Calculation("supplied", label, review.get("Unit", name).value or "Source units",
                                              (name,), values, population="Reviewed entity measurements")
    return calculations


def entity_relationship(review: Review, key: str, x: Calculation, y: Calculation) -> Relationship:
    points = [PairedPoint(entity, value, other) for entity, value in x.values.items()
              if value is not None and (other := y.values.get(entity)) is not None]
    return Relationship(points, int(review.data[key].nunique()), key,
                        "" if points else "No entities have complete inputs for both calculations.")


def group_points(review: Review, view: Relationship, grouping: str) -> tuple[dict[str, list[PairedPoint]], str]:
    labels = review.data[grouping].fillna("")
    if view.key:
        matched = review.data[view.key].isin({point.identity for point in view.points})
        membership = labels[matched].groupby(review.data[view.key][matched])
        if membership.nunique().gt(1).any():
            return {}, f"Some plotted entities have multiple or uncertain {grouping} assignments."
        labels = membership.first()
    else:
        labels.index = labels.index + 1
    panels: dict[str, list[PairedPoint]] = {}
    for point in view.points:
        panels.setdefault(labels[point.identity], []).append(point)
    ordered = [label for label in review.order(grouping) if label in panels]
    ordered.extend(sorted(panels.keys() - set(ordered)))
    return {label: panels[label] for label in ordered}, ""


def transformation_options(values: list[float]) -> tuple[list[str], list[str]]:
    options, reasons = ["Original"], []
    if min(values) > 0:
        options.append("Log10")
    else:
        reasons.append("Log10 requires positive values.")
    if min(values) >= 0:
        options.append("Square root")
    else:
        reasons.append("Square root requires nonnegative values.")
    return options, reasons


def transform(points: list[PairedPoint], x: str, y: str) -> list[PairedPoint]:
    if not points or x not in transformation_options([point.x for point in points])[0] or (
        y not in transformation_options([point.y for point in points])[0]
    ):
        return []
    functions = {"Original": float, "Log10": log10, "Square root": sqrt}
    return [replace(point, x=functions[x](point.x), y=functions[y](point.y)) for point in points]


@dataclass
class LinearFit:
    line: list[tuple[float, float]] = field(default_factory=list)
    influence: dict[int | str, float] = field(default_factory=dict)
    reason: str = ""


def linear_fit(points: list[PairedPoint]) -> LinearFit:
    if len(points) < 3:
        return LinearFit(reason="A linear fit needs at least three paired observations.")
    x = np.array([point.x for point in points])
    y = np.array([point.y for point in points])
    x_min, y_min = float(x.min()), float(y.min())
    x_span, y_span = float(x.max()) - x_min, float(y.max()) - y_min
    if not (0 < x_span < float("inf") and 0 < y_span < float("inf")):
        return LinearFit(reason="A linear fit needs finite variation on both axes.")
    sx, sy = (x - x_min) / x_span, (y - y_min) / y_span
    centered_x = sx - sx.mean()
    sum_squares = float(centered_x @ centered_x)
    slope = float(centered_x @ (sy - sy.mean())) / sum_squares
    intercept = float(sy.mean() - slope * sx.mean())
    line = [(x_min, y_min + y_span * intercept), (float(x.max()), y_min + y_span * (intercept + slope))]
    if not all(isfinite(value) for _, value in line):
        return LinearFit(reason="The fitted line exceeds the numeric range.")
    influence = {}
    if len(points) >= 4:
        residual = sy - (intercept + slope * sx)
        mse = float(residual @ residual) / (len(points) - 2)
        leverage = 1 / len(points) + centered_x**2 / sum_squares
        if mse > np.finfo(float).eps**2:
            for point, error, weight in zip(points, residual, leverage):
                if weight < 1 - np.finfo(float).eps:
                    score = float(error**2 / (2 * mse) * weight / (1 - weight)**2)
                    if isfinite(score):
                        influence[point.identity] = score
    return LinearFit(line, influence)


def smooth_reason(points: list[PairedPoint]) -> str:
    locations = {point.x for point in points}
    if len(points) < 8 or len(locations) < 5:
        return "The smooth needs at least eight pairs and five distinct horizontal values."
    if not isfinite(max(locations) - min(locations)):
        return "The smooth needs a finite horizontal range."
    return ""


def local_smooth(points: list[PairedPoint], span: float) -> list[tuple[float, float]]:
    if smooth_reason(points):
        return []
    x = np.array([point.x for point in points])
    y = np.array([point.y for point in points])
    distinct, index, counts = np.unique(x, return_inverse=True, return_counts=True)
    start, end = float(distinct[0]), float(distinct[-1])
    scale = end - start
    if not isfinite(scale):
        return []
    y_scale = float(np.max(np.abs(y))) or 1.0
    mean_y = np.bincount(index, weights=y / y_scale) / counts
    x_grid = (distinct - start) / scale
    neighbours = min(len(distinct), max(3, ceil(span * len(distinct))))
    fitted = []
    for location in np.linspace(0, 1, min(81, len(distinct) * 2)):
        dx = x_grid - location
        distances = np.abs(dx)
        radius = np.partition(distances, neighbours - 1)[neighbours - 1] * 1.01
        if radius == 0:
            return []
        weights = (1 - np.minimum(distances / radius, 1)**3)**3 * counts
        mean_dx = float(np.average(dx, weights=weights))
        center = float(np.average(mean_y, weights=weights))
        centered = dx - mean_dx
        variance = float(np.average(centered**2, weights=weights))
        slope = float(np.average(centered * (mean_y - center), weights=weights)) / variance if variance else 0
        value = (center - slope * mean_dx) * y_scale
        if not isfinite(value):
            return []
        fitted.append((start + float(location) * scale, value))
    return fitted
