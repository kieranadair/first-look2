import json
import re
from collections import Counter
from dataclasses import dataclass, replace
from itertools import product
from typing import Callable, cast

import pandas as pd
from requests import RequestException
from skrub import column_associations

from investigation import Field, Role, RowCounts, infer_field, read_table, row_counts

OBS = "Observations and entities"
VALUES = "Values and operations"
CATEGORIES = "Categories and hierarchies"
TIME = "Time"
SPACE = "Space"
SHAPE = "Value shape"
JOINT = "Joint structure"
CONTEXT = "Context and evidence"
LATITUDE = {"lat", "latitude"}
LONGITUDE = {"lon", "lng", "longitude"}
WGS84 = "EPSG:4326"
COUNTRY_CODES = "ISO 3166-1 alpha-3"
GEOGRAPHIC_HEADERS = LATITUDE | LONGITUDE | {"city", "state", "region", "country", "postal code"}
GEOGRAPHIC_HEADER = re.compile(r"\b(?:" + "|".join(sorted(GEOGRAPHIC_HEADERS, key=lambda word: (-len(word), word))) + r")\b")
FAMILIES = (OBS, VALUES, CATEGORIES, TIME, SPACE, SHAPE, JOINT, CONTEXT)
Scope = tuple[str, ...]
Key = tuple[str, Scope]


@dataclass(frozen=True)
class Fact:
    family: str
    value: str | None
    origin: str
    evidence: str = ""
    editable: bool = False
    choices: tuple[str, ...] = ()
    inherited: bool = False

    @property
    def status(self) -> str:
        if self.value is None:
            return "Unresolved"
        if self.origin in ("Inference", "Model"):
            return "Proposed"
        return "Supplied" if self.editable else "Observed"


class Review:
    def __init__(self, table: list[list[str]]):
        headers, *rows = table
        if not headers or not rows or len(set(headers)) != len(headers) or "" in headers:
            raise ValueError("Expected distinct headers and data rows")
        self.table = table
        if any(len(row) != len(headers) for row in rows):
            raise ValueError("Expected a rectangular table")
        self.data = pd.DataFrame(rows, columns=headers).replace("", pd.NA)
        self.facts: dict[Key, Fact] = {}
        self.measured: dict[Key, Fact] = {}
        self.amendments: dict[Key, Fact] = {}
        self.notice = ""

    def get(self, name: str, *scope: str) -> Fact:
        return self.facts[name, scope]

    def record(self, family: str, name: str, scope: Scope, value: object,
               origin: str = "Python", evidence: str = "") -> None:
        self.facts[name, scope] = Fact(family, str(value), origin, evidence)

    def propose(self, family: str, name: str, scope: Scope = (), value: str | None = None,
                choices: tuple[str, ...] = (), evidence: str = "", inherited: bool = False) -> None:
        key = (name, scope)
        fact = Fact(family, value, "Inference", evidence, True, choices, inherited)
        amendment = self.amendments.get(key)
        if amendment and (not choices or not amendment.value or amendment.value in choices):
            fact = replace(amendment, choices=choices)
        self.facts[key] = fact

    def amend(self, name: str, scope: Scope, value: str | None, origin: str, reason: str) -> None:
        fact = self.get(name, *scope)
        if not fact.editable or (value and fact.choices and value not in fact.choices):
            raise ValueError("Choose a supported interpretation.")
        if name == "Order" and value:
            levels = json.loads(value)
            if (not isinstance(levels, list) or not all(isinstance(x, str) for x in levels)
                    or len(levels) != len(set(levels))
                    or set(levels) != set(self.data[scope[0]].dropna())):
                raise ValueError("Order must include all observed levels.")
        self.amendments[name, scope] = replace(
            fact, value=value, origin=origin, evidence=reason
        )

    def correct(self, name: str, scope: Scope, value: str | None) -> None:
        previous = self.get(name, *scope)
        self.amend(name, scope, value, "Analyst", f"Previously {previous.value} ({previous.origin})")
        self.refresh()

    def order(self, col: str) -> tuple[str, ...]:
        fact = self.facts.get(("Order", (col,)))
        return tuple(json.loads(fact.value)) if fact and fact.value else ()

    def correct_order(self, col: str, levels: list[str]) -> None:
        self.correct("Order", (col,), json.dumps(levels) if levels else None)

    def groupings(self) -> list[str]:
        return [col for col in self.data if self.get("Role", col).value == "category"
                and self.data[col].nunique() >= 2]

    def charts(self) -> list[RowCounts]:
        fields = {}
        for col in self.data:
            role = self.get("Role", col).value
            fields[col] = Field(cast(Role, role or "possible identifier"), self.order(col))
        return row_counts(self.table, fields)

    def refresh(self) -> None:
        self.facts = self.measured.copy()
        description = self.get("Description").value or ""
        grain = re.search(r"\b(?:each row (?:is|represents)|one row per)\s+([^.;\n]+)", description, re.I)
        self.propose(OBS, "Row meaning", value=grain[1].strip() if grain else None,
                     evidence="Analyst description" if grain else "")
        for prop in ("Observation process", "Population", "Sampling and weights", "Source aggregation"):
            self.propose(OBS, prop)
        self.propose(CONTEXT, "Coverage limits")
        categories, times, entities, measures = [], [], [], []
        for col, series in self.data.items():
            scope = (col,)
            counts = Counter(series.dropna())
            inferred = infer_field(col, counts, set(counts)) if counts else Field("possible identifier")
            choices = ["category", "identifier", "possible identifier"]
            if ("Minimum", scope) in self.facts:
                choices.append("number")
            if ("Recorded precision", scope) in self.facts:
                choices.append("time")
                if inferred.role != "identifier":
                    inferred = Field("time")
            role: str | None = inferred.role if inferred.role in choices and counts else None
            if role == "possible identifier":
                role = None
            self.propose(OBS, "Role", scope, role, tuple(choices),
                         f"Header and {len(counts)} distinct values")
            self.propose(CONTEXT, "Meaning", scope)
            role = self.get("Role", col).value
            if role == "category":
                categories.append(col)
                self.propose(CATEGORIES, "Order", scope,
                             json.dumps(inferred.order) if inferred.order else None)
            elif role in ("identifier", "possible identifier") or (role is None and counts):
                entities.append(col)
                named_id = re.fullmatch(r"(.+?)[ _-]+id", col, re.I) if role == "identifier" else None
                self.propose(OBS, "Entity", scope, named_id[1] if named_id else None,
                             evidence="Identifier header" if named_id else "")
            elif role == "number":
                measures.append(col)
                currency = re.search(rf"(?i:\b{re.escape(col)}\b[^.;\n]*?\bin) ([A-Z]{{3}})\b", description)
                self.propose(VALUES, "Unit", scope, currency[1] if currency else None,
                             evidence="Analyst description" if currency else "")
                domain = ["signed"]
                minimum = float(self.get("Minimum", col).value or 0)
                if minimum >= 0:
                    domain.append("nonnegative")
                if minimum > 0:
                    domain.append("positive only")
                self.propose(VALUES, "Valid domain", scope, choices=tuple(domain))
                self.propose(VALUES, "Quantity kind", scope, choices=(
                    "amount", "flow", "balance", "stock", "rate", "percentage", "ratio",
                    "average", "score", "measurement",
                ))
                self.propose(VALUES, "Ratio components", scope, evidence="Numerator / Denominator")
                self.propose(VALUES, "Measurement key", scope,
                             evidence="Identifier column for a measure recorded once per entity. Leave open for source rows.")
                self.propose(VALUES, "Meaningful zero", scope, choices=("yes", "no"),
                             evidence="Whether ratios to a baseline are meaningful in the supplied units")
                for prop in ("Repeated aggregate", "Add across rows", "Add across time", "Mean"):
                    self.propose(VALUES, prop, scope, choices=("yes", "no"))
            elif role == "time":
                times.append(col)
                precision = self.get("Recorded precision", col).value
                self.propose(TIME, "Precision", scope, precision,
                             ("year", "month", "day", "hour", "minute", "second"), "Recorded date tokens")
                self.propose(TIME, "Date role", scope, choices=("observation", "event", "period", "reference"))
                self.propose(TIME, "Calendar", scope, "Gregorian", evidence="Parsed date field")
                self.propose(TIME, "Expected cadence", scope, choices=(
                    "irregular", "hour", "day", "week", "month", "quarter", "year",
                ))
                for prop in ("Time zone", "Exposure"):
                    self.propose(TIME, prop, scope)
            place = GEOGRAPHIC_HEADER.search(col.lower().replace("_", " "))
            self.propose(SPACE, "Geography", scope, place[0] if place else None)
            geo_role = self.geographic_role(col)
            if geo_role and geo_role not in LATITUDE | LONGITUDE:
                for prop in ("Place context", "Boundary source and match"):
                    self.propose(SPACE, prop, scope)
        for measure in measures:
            unit = self.get("Unit", measure).value or ""
            kind = self.get("Quantity kind", measure).value
            if re.fullmatch(r"[A-Z]{3}", unit) and kind in ("amount", "flow", "balance", "stock"):
                self.propose(VALUES, "Price basis", (measure,), choices=("nominal", "constant"))
                for time in times:
                    indexes = tuple(field for field in measures if field != measure)
                    if indexes:
                        self.propose(TIME, "Price index", (time, measure), choices=indexes,
                                     evidence="Column supplying the applicable price index for each period")
                        self.propose(TIME, "Price index source and geography", (time, measure),
                                     evidence="Name the index source and the geography it represents")
            for category in categories:
                for prop in ("Add across rows", "Mean"):
                    base = self.get(prop, measure)
                    self.propose(VALUES, prop, (measure, category), base.value, base.choices,
                                 "From field policy", inherited=True)
        for pair in self.coordinate_pairs():
            self.propose(SPACE, "CRS", pair,
                         evidence="Confirm WGS 84 geographic longitude and latitude in degrees")
        self.relationships(categories, entities)
        self.time_scopes(times, categories + entities, measures, description)

    def geographic_role(self, col: str) -> str:
        return (self.get("Geography", col).value or "").strip().casefold()

    def coordinate_pairs(self) -> list[tuple[str, str]]:
        latitudes, longitudes = [], []
        for col in self.data:
            if ("Minimum", (col,)) not in self.facts:
                continue
            role = self.geographic_role(col)
            if role in LATITUDE:
                latitudes.append(col)
            if role in LONGITUDE:
                longitudes.append(col)
        return list(product(latitudes, longitudes))

    def relationships(self, categories: list[str], entities: list[str]) -> None:
        for col in categories + entities:
            parents = []
            for group in categories:
                if col == group:
                    continue
                memberships = self.data.groupby(col)[group].nunique(dropna=False)
                overlaps = int((memberships > 1).sum())
                self.record(JOINT, "Membership", (col, group), f"{overlaps} overlapping keys")
                if (not overlaps and not self.data[group].isna().any()
                        and 1 < self.data[group].nunique() < len(memberships)):
                    parents.append(group)
            if col in categories:
                self.record(CATEGORIES, "Parent candidates", (col,), ", ".join(parents) or "None")
                if parents:
                    self.propose(CATEGORIES, "Parent", (col,), choices=tuple(parents))

    def time_scopes(self, times: list[str], groups: list[str], measures: list[str], description: str) -> None:
        meaning = re.search(r"missing records mean (unknown|null|zero)\b", description, re.I)
        default = None
        if meaning:
            default = "zero_activity" if meaning[1].lower() == "zero" else "null"
        for time in times:
            for series in [None, *groups]:
                scope = (time, series) if series else (time,)
                if series:
                    periods = self.data.groupby(series)[time].nunique()
                    total = self.data[time].nunique()
                    self.record(TIME, "Coverage", scope,
                                f"{(periods < total).sum()} of {len(periods)} groups lack observed dates")
                for target in [scope, *(scope + (m,) for m in measures)]:
                    inherited = default
                    evidence = "Analyst description" if default else ""
                    if len(target) > 1:
                        parent = self.time_parent("Absence", target)
                        inherited = self.get("Absence", *parent).value
                        evidence = "From " + " × ".join(parent) if inherited else ""
                    self.propose(TIME, "Absence", target, inherited, ("zero_activity", "null"), evidence)
                    parent = self.time_parent("Process", target)
                    process = self.get("Process", *parent).value if parent else None
                    self.propose(TIME, "Process", target, process,
                                 choices=("event", "flow", "snapshot", "rate"),
                                 evidence="From " + " × ".join(parent) if process else "")
        for (name, stored_scope), fact in self.amendments.items():
            if name != "Item absence":
                continue
            parent, item = stored_scope[:-1], stored_scope[-1]
            if ("Absence", parent) in self.facts and item in self.absence_items(parent):
                self.facts[name, stored_scope] = fact

    def absence_items(self, scope: Scope) -> list[str]:
        if len(scope) < 2 or self.get("Role", scope[1]).value not in ("category", "identifier"):
            return []
        return sorted(self.data[scope[1]].dropna().unique())

    def correct_item_absence(self, scope: Scope, item: str, value: str | None) -> None:
        if item not in self.absence_items(scope):
            raise ValueError("Choose an observed item.")
        target = (*scope, item)
        self.propose(TIME, "Item absence", target, choices=self.get("Absence", *scope).choices)
        self.correct("Item absence", target, value)

    def time_absence(self, scope: Scope, item: str | None) -> str | None:
        if item is not None:
            for parent in (scope, scope[:2]) if len(scope) == 3 else (scope,):
                override = self.facts.get(("Item absence", (*parent, item)))
                if override and override.value:
                    return override.value
        return self.get("Absence", *scope).value

    def time_parent(self, name: str, scope: Scope) -> Scope:
        parent = scope[:-1]
        if len(scope) == 3:
            measure_scope = (scope[0], scope[2])
            measure = self.get(name, *measure_scope)
            if self.get(name, *parent).origin == "Inference" and measure.origin != "Inference":
                return measure_scope
        return parent


def profile(review: Review) -> None:
    frame = review.data.copy()
    for col, series in review.data.items():
        scope: Scope = (col,)
        observed = series.dropna()
        review.record(OBS, "Distinct", scope, observed.nunique())
        review.record(OBS, "Repeated rows beyond first", scope, len(observed) - observed.nunique())
        review.record(SHAPE, "Empty", scope, series.isna().sum())
        review.record(VALUES, "Valid value count", scope, len(observed))
        if observed.empty:
            continue
        numeric = pd.to_numeric(observed, errors="coerce")
        if numeric.notna().all():
            frame[col] = numeric.reindex(frame.index)
            for name, value in [
                ("Minimum", numeric.min()), ("Maximum", numeric.max()),
                ("Zeros", (numeric == 0).sum()), ("Negatives", (numeric < 0).sum()),
                ("Quartiles", numeric.quantile([.25, .5, .75]).tolist()),
            ]:
                review.record(SHAPE, name, scope, value)
        elif observed.str.contains(r"[-/]").all():
            dates = pd.to_datetime(observed, format="mixed", errors="coerce", utc=True)
            if dates.notna().all():
                months = observed.str.fullmatch(r"\d{4}[-/]\d{1,2}")
                clocks = observed.str.contains(r"\d+:\d+")
                if months.all():
                    review.record(TIME, "Recorded precision", scope, "month")
                    review.record(TIME, "Span", scope, f"{dates.min():%Y-%m} — {dates.max():%Y-%m}")
                    continue
                if months.any() or (clocks.any() and not clocks.all()):
                    review.record(TIME, "Mixed recorded precision", scope, "yes")
                precision = "day"
                if clocks.all():
                    precision = "second" if observed.str.contains(r":\d+:\d+").all() else "minute"
                review.record(TIME, "Recorded precision", scope, precision)
                review.record(TIME, "Span", scope, f"{dates.min()} — {dates.max()}")
                gaps = dates.drop_duplicates().sort_values().diff().dropna()
                if len(gaps):
                    review.record(TIME, "Observed spacing", scope, f"{gaps.min()} to {gaps.max()}")
    review.record(JOINT, "Alignment", (), "Source row")
    if len(frame.columns) > 1 and len(frame) > 1:
        for pair in column_associations(frame).itertuples():
            scope = (pair.left_column_name, pair.right_column_name)
            review.record(JOINT, "Association", scope, f"{pair.cramer_v:.3g}", "skrub",
                          "Cramér’s V on discretised columns, including missingness")



Model = Callable[[dict], list]


def resolve_gaps(review: Review, model: Model) -> None:
    keys = [key for key, fact in review.facts.items()
            if fact.editable and fact.value is None and fact.origin != "Analyst"
            and not fact.inherited]
    gaps: list[dict] = [{"id": i, "property": name, "scope": scope, "choices": review.facts[name, scope].choices}
            for i, (name, scope) in enumerate(keys)]
    fields = {col: {name: fact.value for (name, scope), fact in review.facts.items()
                    if scope == (col,) and fact.value is not None}
              for col in review.data}
    for gap in gaps:
        if gap["property"] == "Order":
            column = review.data[gap["scope"][0]]
            if column.nunique() <= 30:
                gap["levels"] = column.dropna().unique().tolist()
    try:
        answers = model({"description": review.get("Description").value,
                         "source": review.get("File").value, "rows": len(review.data),
                         "fields": fields, "gaps": gaps})
        if not isinstance(answers, list):
            raise ValueError()
    except (RequestException, TimeoutError, ValueError, KeyError, IndexError, TypeError):
        review.notice = "Model unavailable. Local checks are complete. Unanswered properties remain open."
        return
    for answer in answers:
        if not isinstance(answer, dict):
            continue
        i, value, reason = answer.get("id"), answer.get("value"), answer.get("reason", "")
        if (type(i) is not int or not 0 <= i < len(keys) or not isinstance(value, str)
                or not value.strip() or not isinstance(reason, str) or not reason.strip()):
            continue
        name, scope = keys[i]
        try:
            review.amend(name, scope, value, "Model", reason)
        except ValueError:
            continue
    review.refresh()


def analyse(filename: str, content: bytes, description: str = "", model: Model | None = None,
            previous: Review | None = None) -> Review:
    source, table = read_table(filename, content)
    review = Review(table)
    review.record(CONTEXT, "File", (), filename, "Source")
    review.record(CONTEXT, "Sheet or encoding", (), source, "Source")
    review.record(CONTEXT, "Description", (), description, "Analyst")
    review.record(OBS, "Rows", (), len(review.data))
    review.record(CONTEXT, "Missing values", (), "Only empty cells are missing. Other tokens are literal.")
    profile(review)
    review.measured = review.facts.copy()
    if previous and previous.table == table:
        review.amendments = {k: v for k, v in previous.amendments.items() if v.origin == "Analyst"}
    review.refresh()
    if model:
        resolve_gaps(review, model)
    return review
