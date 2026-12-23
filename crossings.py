from collections import Counter
from dataclasses import dataclass, field
from math import isfinite

import pandas as pd

from comparisons import Calculation, Comparison, calculate_groups
from investigation import group_labels
from metadata_review import Review
from relationships import PairedPoint, Relationship


Cell = tuple[str, ...]


def ancestors(review: Review, name: str) -> set[str]:
    parents = set()
    current = name
    while (fact := review.facts.get(("Parent", (current,)))) and fact.value and fact.value not in parents:
        current = fact.value
        parents.add(current)
    return parents


def compatible_dimensions(review: Review, first: str, second: str) -> bool:
    return first != second and first not in ancestors(review, second) and second not in ancestors(review, first)


def levels(review: Review, dimension: str) -> list[str]:
    observed = set(review.data[dimension].dropna())
    ordered = [label for label in review.order(dimension) if label in observed]
    ordered.extend(sorted(observed - set(ordered)))
    if review.data[dimension].isna().any():
        ordered.append("")
    return ordered


@dataclass
class Crossing:
    dimensions: tuple[str, ...]
    calculations: Comparison
    row_cells: list[Cell] = field(default_factory=list)
    cells: dict[Cell, str] = field(default_factory=dict)
    categories: list[str] = field(default_factory=list)
    panels: list[Cell] = field(default_factory=list)
    labels: dict[str, dict[str, str]] = field(default_factory=dict)
    hierarchy: dict[tuple[int, int], dict[str, str]] = field(default_factory=dict)
    reason: str = ""

    def value(self, cell: Cell, calc: Calculation) -> float | None:
        key = self.cells.get(cell)
        value = calc.values.get(key) if key is not None else None
        return value if value is not None and isfinite(value) else None

    def status(self, cell: Cell) -> str:
        if cell in self.cells:
            return "Observed"
        for (child, parent), mapping in self.hierarchy.items():
            if cell[child] in mapping and cell[parent] and mapping[cell[child]] != cell[parent]:
                return "Outside reviewed hierarchy"
        return "Absent"


def crossing(review: Review, category: str, panel: str, context: str | None = None) -> Crossing:
    dimensions = (category, panel, context) if context else (category, panel)
    view = Crossing(dimensions, Comparison(category, review.get("Row meaning").value or "Source row", ()))
    if len(set(dimensions)) != len(dimensions) or not set(dimensions).issubset(review.groupings()):
        view.reason = "Choose different reviewed categories with at least two observed levels each."
        return view
    if not compatible_dimensions(review, category, panel):
        view.reason = "These two dimensions belong to the same reviewed hierarchy."
        return view
    values = review.data[list(dimensions)].fillna("")
    view.row_cells = list(values.itertuples(index=False, name=None))
    view.cells = {cell: str(index) for index, cell in enumerate(dict.fromkeys(view.row_cells))}
    for name in dimensions:
        ordered = levels(review, name)
        view.labels[name] = dict(zip(ordered, group_labels(ordered)))
    view.categories = list(view.labels[category])
    order = [{label: index for index, label in enumerate(view.labels[name])} for name in dimensions[1:]]
    view.panels = sorted({cell[1:] for cell in view.cells}, key=lambda key: tuple(
        ordering[label] for ordering, label in zip(order, key)
    ))
    for child, name in enumerate(dimensions):
        parents = ancestors(review, name)
        for parent, candidate in enumerate(dimensions):
            if candidate in parents and child != parent:
                memberships = values.loc[values[name].ne(""), [name, candidate]].groupby(name)[candidate]
                established = memberships.nunique().eq(1)
                view.hierarchy[child, parent] = {
                    label: value for label, value in memberships.first().items() if value and established[label]
                }
    groups = pd.Series([view.cells[cell] for cell in view.row_cells], index=review.data.index)
    calculate_groups(review, groups, view.calculations, dimensions)
    return view


@dataclass
class Facets:
    points: dict[Cell, list[PairedPoint]] = field(default_factory=dict)
    population: dict[Cell, int] = field(default_factory=dict)
    reason: str = ""


def facet_points(review: Review, view: Crossing, pair: Relationship) -> Facets:
    if pair.reason:
        return Facets(reason=pair.reason)
    if pair.key:
        entities = review.data[pair.key]
        keys = pd.Series(view.row_cells, index=entities.index)
        membership = keys.groupby(entities)
        single = membership.nunique().eq(1)
        if any(not single.get(point.identity, False) for point in pair.points):
            return Facets(reason="Some paired entities belong to multiple combinations. "
                                 "Choose a source-row pair for these facets.")
        lookup = membership.first()[single]
    else:
        lookup = pd.Series(view.row_cells, index=review.data.index + 1)
    result: dict[Cell, list[PairedPoint]] = {}
    for point in pair.points:
        result.setdefault(lookup.at[point.identity], []).append(point)
    return Facets(result, dict(Counter(lookup)))
