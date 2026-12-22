from dataclasses import dataclass, field, replace
from math import fsum, isclose, isfinite

from comparisons import compare, entity_fields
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
    return review.groupings() + entity_fields(review)


def partition(values: dict[str, float | None], whole: float) -> tuple[dict[str, float], str]:
    defined = {k: v for k, v in values.items() if v is not None and isfinite(v) and v >= 0}
    if not defined or len(defined) != len(values):
        return {}, "Every item needs a defined, nonnegative contribution"
    if not isclose(fsum(defined.values()), whole, rel_tol=1e-12):
        return {}, "Items overlap or do not cover the whole"
    return defined, ""


def contributions(review: Review, grouping: str) -> Contributions:
    result = Contributions(grouping)
    base = compare(review)
    grouped = compare(review, grouping, by_entity=grouping in entity_fields(review))
    for status, reasons in ((result.failed, grouped.failed), (result.unresolved, grouped.unresolved)):
        status.update({name: reason for name, reason in reasons.items()
                       if name == "Grouping" or name.startswith(("Total ", "Distinct "))})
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
        if whole is None or not isfinite(whole) or whole <= 0:
            result.failed[name] = "Shares need a positive whole"
            continue
        values, reason = partition(calc.values, whole)
        if reason:
            result.failed[name] = reason
        else:
            result.available[name] = Contribution(name, calc.unit, calc.population, whole, values)
    attach_children(review, grouping, list(result.available.values()), result)
    return result


def attach_children(review: Review, grouping: str, parents: list[Contribution], result: Contributions) -> None:
    if not parents:
        return
    for (name, scope), fact in review.facts.items():
        if name != "Parent" or fact.value != grouping:
            continue
        child = scope[0]
        pairs = review.data[[grouping, child]].fillna("").drop_duplicates()
        if pairs[child].duplicated().any():
            result.failed[f"{grouping} → {child}"] = "Children belong to multiple parents"
            continue
        members = pairs.groupby(grouping)[child].agg(list).to_dict()
        detail = compare(review, child)
        descendants: list[Contribution] = []
        for parent in parents:
            calc = detail.available.get(parent.label)
            if not calc:
                status = result.failed if parent.label in detail.failed else result.unresolved
                status[f"{parent.label} by {child}"] = detail.failed.get(
                    parent.label, detail.unresolved.get(parent.label, "Child calculation unavailable"))
                continue
            branches = {}
            for key, amount in parent.values.items():
                values, reason = partition({k: calc.values[k] for k in members[key]}, amount)
                if reason:
                    result.failed[f"{parent.label} · {key} → {child}"] = reason
                else:
                    branches[key] = replace(parent, values=values, children={})
            if branches:
                parent.children[child] = branches
                descendants.extend(branches.values())
        attach_children(review, child, descendants, result)
