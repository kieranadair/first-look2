from dataclasses import dataclass, field
from itertools import permutations
from statistics import quantiles

import pandas as pd

from metadata_review import Review


@dataclass
class Calculation:
    operation: str
    label: str
    unit: str
    inputs: tuple[str, ...]
    values: dict[str, float | None]
    denominator: str = ""
    population: str = "All source rows"
    divisors: dict[str, float | None] = field(default_factory=dict)

    @property
    def peers(self) -> tuple[float, ...]:
        plotted = [v for v in self.values.values() if v is not None]
        if len(set(plotted)) < 2:
            return ()
        return tuple(quantiles(plotted, n=4, method="inclusive"))


@dataclass
class Comparison:
    grouping: str | None
    grain: str
    order: tuple[str, ...]
    available: dict[str, Calculation] = field(default_factory=dict)

    failed: dict[str, str] = field(default_factory=dict)
    unresolved: dict[str, str] = field(default_factory=dict)

    @property
    def defaults(self) -> list[str]:
        calculations = list(self.available.values())
        for total in calculations:
            if total.operation != "total":
                continue
            averages = [c for c in calculations if c.operation == "per entity"
                        and c.inputs[0] == total.inputs[0]]
            if averages:
                averages.sort(key=lambda c: c.divisors == self.available["Rows"].values)
                return [total.label, averages[0].denominator, *(c.label for c in averages[:2])]
        for mean in calculations:
            if mean.operation == "mean":
                companions = [c.label for c in calculations if c.operation == "total" and c.inputs == mean.inputs]
                return [*companions, mean.denominator, mean.label]
        return ["Rows", *(c.label for c in calculations if c.operation in ("total", "distinct", "valid"))][:3]

    def rank(self, label: str) -> list[str]:
        values = self.available[label].values
        if self.order:
            return [*self.order, *(key for key in values if key not in self.order)]
        return sorted(values, key=lambda k: (values[k] is None, -(values[k] or 0)))

    def reject(self, label: str, reason: str) -> None:
        self.failed[label] = " · ".join(filter(None, (self.failed.get(label), reason)))

    def allowed(self, label: str, decision: str | None, requirement: str) -> bool:
        if decision == "yes":
            return True
        if decision == "no":
            self.reject(label, requirement + " is not supported")
        else:
            self.unresolved[label] = " · ".join(filter(None, (self.unresolved.get(label), requirement + " is unresolved")))
        return False

    def add(self, operation, label, unit, inputs, series, denominator="", population="All source rows", divisors=None):
        values = {key: float(value) if pd.notna(value) else None for key, value in series.items()}
        if not any(v is not None for v in values.values()):
            self.failed[label] = "No defined results"
            return
        divisor_values = {} if divisors is None else divisors.to_dict()
        if label in self.available:
            label = f"{label} ({operation})"
        self.available[label] = Calculation(operation, label, unit, inputs, values,
                                            denominator, population, divisor_values)


def operation_scope(review: Review, col: str, grouping: str | None) -> tuple[str, ...]:
    if grouping and review.get("Role", grouping).value == "category":
        return col, grouping
    return (col,)


def grouped_permission(result: Comparison, review: Review, col: str, label: str, dimensions: tuple[str, ...],
                       property_name: str, requirement: str) -> bool:
    checks = [result.allowed(label, review.get(property_name, *operation_scope(review, col, dimension)).value,
                             f"{requirement} within {dimension}" if len(dimensions) > 1 else requirement)
              for dimension in dimensions or (None,)]
    return all(checks)


def total_supported(result: Comparison, review: Review, col: str, groups: pd.Series,
                    dimensions: tuple[str, ...] = ()) -> bool:
    label = f"Total {col}"
    kind = review.get("Quantity kind", col).value
    if kind in ("rate", "ratio", "percentage", "average"):
        result.failed[label] = f"A supplied {kind} cannot be summed"
        return False
    rows_allowed = grouped_permission(result, review, col, label, dimensions, "Add across rows", "Row additivity")
    time_allowed = True
    valid = review.data[col].notna()
    for date in review.data:
        if review.get("Role", date).value != "time":
            continue
        periods = review.data[date][valid].groupby(groups).nunique(dropna=False)
        if (periods > 1).any():
            if kind in ("stock", "balance"):
                result.reject(label, f"Summing a {kind} across {date} repeats snapshots")
                time_allowed = False
            elif not result.allowed(label, review.get("Add across time", col).value, f"Addition across {date}"):
                time_allowed = False
    return rows_allowed and time_allowed


def entity_fields(review: Review) -> list[str]:
    return [col for col in review.data if review.get("Role", col).value == "identifier"
            and review.get("Entity", col).value and review.data[col].notna().all()
            and review.data[col].nunique() >= 2]


def source_row_measure(review: Review, col: str) -> bool:
    if review.get("Repeated aggregate", col).value == "yes":
        return False
    key = review.get("Measurement key", col).value
    if not key:
        return True
    return (key in review.data and review.get("Role", key).value == "identifier"
            and bool(review.get("Entity", key).value)
            and review.data[key].notna().all() and review.data[key].is_unique)


def compare(review: Review, grouping: str | None = None, *, by_entity: bool = False) -> Comparison:
    frame = review.data
    groups = frame[grouping].fillna("") if grouping else pd.Series("All rows", index=frame.index)
    result = Comparison(grouping, review.get("Row meaning").value or "Source row",
                        review.order(grouping) if grouping else ())
    if by_entity and grouping not in entity_fields(review):
        result.failed["Grouping"] = "Requires two or more identified entities with complete keys"
        return result
    if not by_entity and grouping and (review.get("Role", grouping).value != "category" or frame[grouping].nunique() < 2):
        result.failed["Grouping"] = "Requires a category with two or more observed levels"
        return result
    return calculate_groups(review, groups, result, (grouping,) if grouping else ())


def calculate_groups(review: Review, groups: pd.Series, result: Comparison, dimensions: tuple[str, ...]) -> Comparison:
    frame = review.data
    rows = frame.groupby(groups, sort=False).size()
    result.add("rows", "Rows", "rows", (), rows)
    counts = {"Rows": rows}
    entities: dict[str, str] = {}
    for col in frame:
        if col in dimensions or review.get("Role", col).value != "identifier":
            continue
        entity = review.get("Entity", col).value
        if not entity:
            result.unresolved[f"Distinct {col}"] = "Entity meaning is unknown"
            continue
        if entity in entities.values():
            entity = f"{entity} ({col})"
        distinct = frame[col].groupby(groups).nunique()
        label = f"Distinct {entity}"
        result.add("distinct", label, entity, (col,), distinct, population=f"Rows with {col}")
        counts[label] = distinct
        entities[col] = entity

    for a, b in permutations(counts, 2):
        left, right = result.available[a], result.available[b]
        if any(frame[key].isna().any() for key in left.inputs + right.inputs):
            result.unresolved[f"{a} / {b}"] = "Incomplete keys prevent a common count population"
            continue
        if left.inputs and right.inputs:
            x, y = left.inputs[0], right.inputs[0]
            if (frame.groupby([groups, x])[y].nunique().max() > 1
                    and frame.groupby([groups, y])[x].nunique().max() > 1):
                result.unresolved[f"{a} / {b}"] = "Many-to-many keys need a defined count relationship"
                continue
        result.add("count ratio", f"{a} / {b}", f"{left.unit} / {right.unit}", left.inputs + right.inputs,
                   counts[a] / counts[b], b, divisors=counts[b])

    for col in frame:
        if review.get("Role", col).value != "number":
            continue
        values = pd.to_numeric(frame[col])
        unit = review.get("Unit", col).value or "Source units"
        total = values.groupby(groups).sum(min_count=1)
        valid = values.groupby(groups).count()
        result.add("valid", f"Valid {col}", "observations", (col,), valid, population=f"Valid {col}")
        result.add("coverage", f"Valid {col} / Rows", "fraction", (col,), valid / rows,
                   "Rows", divisors=rows)
        if len(dimensions) > 1 and not source_row_measure(review, col):
            reason = "This measurement needs a source-row grain or a complete unique measurement key"
            result.reject(f"Mean {col}", reason)
            result.reject(f"Total {col}", reason)
            continue
        if grouped_permission(result, review, col, f"Mean {col}", dimensions, "Mean", "Observation mean"):
            result.add("mean", f"Mean {col}", unit, (col,), total / valid.where(valid > 0),
                       f"Valid {col}", f"Valid {col}", valid)
        if total_supported(result, review, col, groups, dimensions):
            result.add("total", f"Total {col}", unit, (col,), total, population=f"Valid {col}")
            for key, entity in entities.items():
                if frame[key][values.notna()].isna().any():
                    result.unresolved[f"{col} per {entity}"] = f"Some valid {col} have no {key}"
                    continue
                n = frame[key].where(values.notna()).groupby(groups).nunique()
                result.add("per entity", f"{col} per {entity}", f"{unit} / {entity}", (col, key),
                           total / n.where(n > 0), f"Distinct {entity}", f"Valid {col}", n)
    component_ratios(review, groups, result)
    return result


def component_ratios(review: Review, groups: pd.Series, result: Comparison) -> None:
    for (name, scope), fact in review.facts.items():
        if name != "Ratio components" or not fact.value:
            continue
        a, sep, b = (part.strip() for part in fact.value.partition("/"))
        if not sep or a == b or not {a, b}.issubset(review.data.columns):
            result.unresolved[f"Components of {scope[0]}"] = "Specify two columns as numerator / denominator"
            continue
        label = f"Total {a} / Total {b}"
        inputs = (f"Total {a}", f"Total {b}")
        if not all(k in result.available for k in inputs):
            status = result.failed if any(k in result.failed for k in inputs) else result.unresolved
            status[label] = "Both component totals must be supported"
            continue
        paired = review.data[[a, b]].apply(pd.to_numeric).dropna()
        sums = paired.groupby(groups).sum().reindex(result.available["Rows"].values)
        left, right = (result.available[k] for k in inputs)
        result.add("component ratio", label, f"{left.unit} / {right.unit}", (a, b),
                   sums[a] / sums[b].where(sums[b] != 0), inputs[1],
                   f"Rows with both {a} and {b}", sums[b])
