from dataclasses import dataclass, field, replace
from math import fsum, isclose, isfinite

import pandas as pd

from comparisons import Comparison, compare
from metadata_review import Review


@dataclass
class Contribution:
    label: str
    unit: str
    population: str
    whole: float
    values: dict[str, float]
    children: dict[str, dict[str, "Contribution"]] = field(default_factory=dict)

    @property
    def shares(self) -> dict[str, float]:
        return {item: value / self.whole * 100 for item, value in self.values.items()}

    def pareto(self) -> list[tuple[str, float, float]]:
        cumulative = 0.0
        points = []
        for item, share in sorted(self.shares.items(), key=lambda pair: (-pair[1], pair[0])):
            cumulative += share
            points.append((item, share, cumulative))
        return points


@dataclass
class Contributions:
    grouping: str
    available: dict[str, Contribution] = field(default_factory=dict)
    failed: dict[str, str] = field(default_factory=dict)
    unresolved: dict[str, str] = field(default_factory=dict)


def item_fields(review: Review) -> list[str]:
    return review.groupings() + [
        col for col in review.data if review.get("Role", col).value == "identifier"
        and review.get("Entity", col).value and review.data[col].notna().all()
        and review.data[col].nunique() >= 2
    ]


def by_entity(review: Review, grouping: str, base: Comparison) -> Comparison:
    keys = review.data[grouping]
    result = Comparison(grouping, base.grain, ())
    for name, calc in base.available.items():
        if calc.operation == "rows":
            values = keys.value_counts()
        elif calc.operation == "valid":
            values = review.data[calc.inputs[0]].groupby(keys).count()
        elif calc.operation == "distinct" and grouping not in calc.inputs:
            values = review.data[calc.inputs[0]].groupby(keys).nunique()
        elif calc.operation == "total":
            values = pd.to_numeric(review.data[calc.inputs[0]]).groupby(keys).sum(min_count=1)
        else:
            continue
        result.add(calc.operation, name, calc.unit, calc.inputs, values, population=calc.population)
    return result


def contributions(review: Review, grouping: str, base: Comparison | None = None) -> Contributions:
    result = Contributions(grouping)
    base = base or compare(review)
    if grouping not in item_fields(review):
        result.failed["Grouping"] = "Requires a category or identified entities with complete keys"
        return result
    grouped = (by_entity(review, grouping, base) if review.get("Role", grouping).value == "identifier"
               else compare(review, grouping))
    for name, calc in grouped.available.items():
        if calc.operation not in ("rows", "valid", "total", "distinct"):
            continue
        if name not in base.available:
            if name in base.failed:
                result.failed[name] = base.failed[name]
            else:
                result.unresolved[name] = base.unresolved.get(name, "Whole is not established")
            continue
        whole = base.available[name].values["All rows"]
        values = {key: value for key, value in calc.values.items() if value is not None and isfinite(value)}
        if whole is None or not isfinite(whole) or whole <= 0:
            result.failed[name] = "Shares need a positive whole"
        elif len(values) != len(calc.values) or min(values.values()) < 0:
            result.failed[name] = "Every group must have a defined, nonnegative contribution"
        elif not isclose(fsum(values.values()), whole, rel_tol=1e-12):
            result.failed[name] = "Groups overlap or do not cover the whole"
        else:
            result.available[name] = Contribution(name, calc.unit, calc.population, whole, values)
    attach_children(review, grouping, list(result.available.values()))
    return result


def attach_children(review: Review, grouping: str, parents: list[Contribution]) -> None:
    if not parents:
        return
    for (name, scope), fact in review.facts.items():
        if name != "Parent" or fact.value != grouping:
            continue
        child = scope[0]
        pairs = review.data[[grouping, child]].fillna("").drop_duplicates()
        if pairs[child].duplicated().any():
            continue
        members = pairs.groupby(grouping)[child].agg(list).to_dict()
        detail = compare(review, child)
        descendants: list[Contribution] = []
        for parent in parents:
            calc = detail.available.get(parent.label)
            if not calc:
                continue
            branches = {}
            for key, amount in parent.values.items():
                values = {}
                for item in members[key]:
                    value = calc.values[item]
                    if value is None or not isfinite(value) or value < 0:
                        break
                    values[item] = value
                else:
                    if isclose(fsum(values.values()), amount):
                        branches[key] = replace(parent, values=values, children={})
            if branches:
                parent.children[child] = branches
                descendants.extend(branches.values())
        attach_children(review, child, descendants)
