import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache
from math import isfinite
from pathlib import Path
from typing import Generic, TypeVar

import pandas as pd

from comparisons import compare
from distributions import Distribution, distributions
from metadata_review import COUNTRY_CODES, LATITUDE, LONGITUDE, WGS84, Review


BOUNDARY_SOURCE = "Natural Earth 1:110m · v5.1.2"
NORMALISED = {"rate", "ratio", "percentage", "average"}
SIZE_KINDS = {"amount", "flow", "balance", "stock"}
Key = TypeVar("Key", int, str)


@cache
def country_boundaries() -> dict:
    path = Path(__file__).with_name("data") / "boundaries" / "ne-110m-countries.geojson"
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass
class MapMeasure(Generic[Key]):
    unit: str
    values: dict[Key, float]


@dataclass
class Areas:
    measures: dict[str, MapMeasure[str]]
    unmatched: dict[str, int]
    missing: int


@dataclass
class Points:
    coordinates: dict[int, tuple[float, float]]
    measures: dict[str, MapMeasure[int]]
    sized: set[str]
    excluded: int


@dataclass
class Geography:
    areas: dict[str, Areas] = field(default_factory=dict)
    points: dict[tuple[str, str], Points] = field(default_factory=dict)
    reasons: list[str] = field(default_factory=list)


def area_measures(review: Review, location: str, keys: list[str],
                  measures: dict[str, Distribution]) -> dict[str, MapMeasure[str]]:
    result = {}
    dates = [col for col in review.data if review.get("Role", col).value == "time"]
    for name, measure in measures.items():
        if review.get("Quantity kind", name).value not in NORMALISED:
            continue
        grouped = defaultdict(list)
        for obs in measure.observations:
            if code := keys[obs.row - 1]:
                grouped[code].append(obs.value)
        rows = [obs.row - 1 for obs in measure.observations if keys[obs.row - 1]]
        same_period = all(review.data[date].iloc[rows].nunique(dropna=False) <= 1 for date in dates)
        if grouped and same_period and all(len(values) == 1 for values in grouped.values()):
            result[name] = MapMeasure(measure.unit, {code: values[0] for code, values in grouped.items()})
    labels = {label: key for label, key in zip(review.data[location], keys) if key}
    # Aliases would require regrouping source rows before computing a combined value.
    if location in review.groupings() and len(set(labels.values())) == len(labels):
        for name, calculation in compare(review, location).available.items():
            if calculation.operation not in {"mean", "per entity", "component ratio"}:
                continue
            if any(col not in measures for col in calculation.inputs if review.get("Role", col).value == "number"):
                continue
            values = {labels[label]: value for label, value in calculation.values.items()
                      if label in labels and value is not None and isfinite(value)}
            if values:
                label = name
                suffix = 2
                while label in result:
                    label = f"{name} ({suffix})"
                    suffix += 1
                result[label] = MapMeasure(calculation.unit, values)
    return result


def add_areas(result: Geography, review: Review, location: str, measures: dict[str, Distribution]) -> None:
    context = review.get("Place context", location)
    if context.status != "Supplied" or (context.value or "").strip().casefold() != COUNTRY_CODES.casefold():
        result.reasons.append(f"{location} · Confirm {COUNTRY_CODES} in Place context for bundled country boundaries.")
        return
    codes = {f["properties"]["name"] for f in country_boundaries()["features"]
             if len(f["properties"]["name"]) == 3 and f["properties"]["name"].isupper()}
    source = review.data[location].fillna("").tolist()
    labels = [str(value).strip().upper() for value in source]
    keys = [code if code in codes else "" for code in labels]
    unmatched = dict(Counter(code for code in labels if code and code not in codes))
    if not any(keys):
        result.areas[location] = Areas({}, unmatched, labels.count(""))
        result.reasons.append(f"{location} · No country identifiers match the bundled boundaries.")
        return
    values = area_measures(review, location, keys, measures)
    result.areas[location] = Areas(values, unmatched, labels.count(""))
    if not values:
        result.reasons.append(f"{location} · Filled areas need a comparable rate, ratio, percentage or "
                              "average with one value per country at a common period, or an approved normalised calculation.")


def add_points(result: Geography, review: Review, latitude: str, longitude: str,
               measures: dict[str, Distribution]) -> None:
    scope = (latitude, longitude)
    crs = review.get("CRS", *scope)
    name = f"{latitude} × {longitude}"
    if crs.status != "Supplied":
        result.reasons.append(f"{name} · Confirm the coordinate reference system for this pair in metadata review.")
        return
    if (crs.value or "").strip().upper() != WGS84:
        result.reasons.append(f"{name} · CRS {crs.value} is unsupported. Point maps use {WGS84} (WGS 84).")
        return
    lat = pd.to_numeric(review.data[latitude], errors="coerce")
    lon = pd.to_numeric(review.data[longitude], errors="coerce")
    coordinates = {row: (x, y) for row, (x, y) in enumerate(zip(lon, lat), 1)
                   if pd.notna(x) and pd.notna(y) and -180 <= x <= 180 and -90 <= y <= 90}
    if not coordinates:
        result.reasons.append(f"{name} · No complete coordinates within longitude and latitude bounds.")
        return
    mapped = {}
    sized = set()
    for field, measure in measures.items():
        values = {item.row: item.value for item in measure.observations if item.row in coordinates}
        if not values:
            continue
        mapped[field] = MapMeasure(measure.unit, values)
        if (min(values.values()) >= 0 and review.get("Quantity kind", field).value in SIZE_KINDS
                and review.get("Valid domain", field).value != "signed"):
            sized.add(field)
    result.points[scope] = Points(coordinates, mapped, sized, len(review.data) - len(coordinates))


def geography(review: Review) -> Geography:
    result = Geography()
    roles = {col: review.geographic_role(col) for col in review.data}
    if not any(roles.values()):
        return result
    measures = {col: view for col, view in distributions(review).items() if not roles[col]}
    for location, role in roles.items():
        if role == "country":
            add_areas(result, review, location, measures)
        elif role and role not in LATITUDE | LONGITUDE:
            result.reasons.append(f"{location} · No bundled boundaries for {role}. Country boundaries are supported.")
    pairs = review.coordinate_pairs()
    for latitude, longitude in pairs:
        add_points(result, review, latitude, longitude, measures)
    if not pairs and any(role in LATITUDE | LONGITUDE for role in roles.values()):
        result.reasons.append("Point maps need both numeric latitude and longitude fields.")
    return result
