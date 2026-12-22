from dataclasses import dataclass, field
from itertools import permutations
from statistics import quantiles

import pandas as pd

from metadata_review import Review


@dataclass
class Calculation:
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

    def rank(self, label: str) -> list[str]:
        values = self.available[label].values
        if self.order:
            return [*self.order, *(key for key in values if key not in self.order)]
        return sorted(values, key=lambda k: (values[k] is None, -(values[k] or 0)))

    def allowed(self, label: str, decision: str | None, requirement: str) -> bool:
        if decision == "yes":
            return True
        if decision == "no":
            self.failed[label] = requirement + " is not supported"
        else:
            self.unresolved[label] = requirement + " is unresolved"
        return False

    def add(self, label, unit, inputs, series, denominator="", population="All source rows", divisors=None):
        values = {key: float(value) if pd.notna(value) else None for key, value in series.items()}
        if not any(v is not None for v in values.values()):
            self.failed[label] = "No defined results"
            return
        divisor_values = {} if divisors is None else divisors.to_dict()
        self.available[label] = Calculation(label, unit, inputs, values, denominator, population, divisor_values)


def total_supported(result: Comparison, review: Review, col: str, groups: pd.Series) -> bool:
    label = f"Total {col}"
    kind = review.get("Quantity kind", col).value
    if kind in ("rate", "ratio", "percentage", "average"):
        result.failed[label] = f"A supplied {kind} cannot be summed"
        return False
    scope = (col, result.grouping) if result.grouping else (col,)
    rows_allowed = result.allowed(label, review.get("Add across rows", *scope).value, "Row additivity")
    valid = review.data[col].notna()
    for date in review.data:
        if review.get("Role", date).value != "time":
            continue
        periods = review.data[date][valid].groupby(groups).nunique(dropna=False)
        if (periods > 1).any():
            if kind in ("stock", "balance"):
                result.failed[label] = f"Summing a {kind} across {date} repeats snapshots"
                return False
            if not result.allowed(label, review.get("Add across time", col).value, f"Addition across {date}"):
                return False
    return rows_allowed


def compare(review: Review, grouping: str | None = None) -> Comparison:
    frame = review.data
    groups = frame[grouping].fillna("") if grouping else pd.Series("All rows", index=frame.index)
    result = Comparison(grouping, review.get("Row meaning").value or "Source row",
                        review.order(grouping) if grouping else ())
    rows = frame.groupby(groups, sort=False).size()
    result.add("Rows", "rows", (), rows)
    counts = {"Rows": rows}
    entities: dict[str, str] = {}
    for col in frame:
        if review.get("Role", col).value != "identifier":
            continue
        entity = review.get("Entity", col).value
        if not entity:
            result.unresolved[f"Distinct {col}"] = "Entity meaning is unknown"
            continue
        if entity in entities.values():
            entity = f"{entity} ({col})"
        distinct = frame[col].groupby(groups).nunique()
        label = f"Distinct {entity}"
        result.add(label, entity, (col,), distinct, population=f"Rows with {col}")
        counts[label] = distinct
        entities[col] = entity

    for a, b in permutations(counts, 2):
        left, right = result.available[a], result.available[b]
        if any(frame[key].isna().any() for key in left.inputs + right.inputs):
            result.unresolved[f"{a} / {b}"] = "Incomplete keys prevent a common count population"
            continue
        result.add(f"{a} / {b}", f"{left.unit} / {right.unit}", left.inputs + right.inputs,
                   counts[a] / counts[b], b, divisors=counts[b])

    for col in frame:
        if review.get("Role", col).value != "number":
            continue
        values = pd.to_numeric(frame[col])
        unit = review.get("Unit", col).value or "Source units"
        total = values.groupby(groups).sum(min_count=1)
        valid = values.groupby(groups).count()
        result.add(f"Valid {col}", "observations", (col,), valid, population=f"Valid {col}")
        scope = (col, grouping) if grouping else (col,)
        if result.allowed(f"Mean {col}", review.get("Mean", *scope).value, "Observation mean"):
            result.add(f"Mean {col}", unit, (col,), total / valid.where(valid > 0),
                       f"Valid {col}", f"Valid {col}", valid)
        if total_supported(result, review, col, groups):
            result.add(f"Total {col}", unit, (col,), total, population=f"Valid {col}")
            for key, entity in entities.items():
                if frame[key][values.notna()].isna().any():
                    result.unresolved[f"{col} per {entity}"] = f"Some valid {col} have no {key}"
                    continue
                n = frame[key].where(values.notna()).groupby(groups).nunique()
                result.add(f"{col} per {entity}", f"{unit} / {entity}", (col, key),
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
        result.add(label, f"{left.unit} / {right.unit}", (a, b),
                   sums[a] / sums[b].where(sums[b] != 0), inputs[1],
                   f"Rows with both {a} and {b}", sums[b])
