import re
from dataclasses import dataclass, field
from math import isfinite

import numpy as np
import pandas as pd

from comparisons import source_row_measure
from metadata_review import LATITUDE, LONGITUDE, Review
from relationships import entity_calculations, quantitative_fields, relationship_keys


@dataclass(frozen=True)
class ProfileAttribute:
    unit: str = ""
    levels: tuple[str, ...] | None = None


@dataclass
class Profiles:
    data: pd.DataFrame
    grain: str
    attributes: dict[str, ProfileAttribute] = field(default_factory=dict)
    withheld: dict[str, str] = field(default_factory=dict)

    @property
    def numeric(self) -> list[str]:
        return [field for field, attr in self.attributes.items() if attr.levels is None]

    @property
    def lens_supported(self) -> bool:
        return len(self.data) >= 2 and len(self.numeric) >= 2

    def complete(self, fields: list[str]) -> pd.DataFrame:
        return self.data[fields].dropna()

    def set_numeric(self, name: str, values: pd.Series, unit: str) -> None:
        values = values.replace([np.inf, -np.inf], np.nan)
        if values.notna().any():
            self.data[name] = values
            self.attributes[name] = ProfileAttribute(unit)


def positional_number(review: Review, name: str) -> bool:
    if review.geographic_role(name) in LATITUDE | LONGITUDE:
        return True
    if (review.get("Role", name).origin == "Analyst" or review.get("Quantity kind", name).value
            or not re.fullmatch(r"(?:data(?:\.[^.]+)+\.index|index|row[ _-]?(?:index|number))", name, re.I)):
        return False
    values = pd.to_numeric(review.data[name], errors="coerce")
    return values.notna().all() and values.tolist() in (list(range(len(values))), list(range(1, len(values) + 1)))


def profiles(review: Review, key: str | None = None) -> Profiles:
    if key is not None and key not in relationship_keys(review):
        return Profiles(pd.DataFrame(), "Unresolved entity")
    entity = review.data[key] if key else None
    identity = entity.drop_duplicates() if entity is not None else review.data.index + 1
    grain = key or review.get("Row meaning").value or "Source row"
    view = Profiles(pd.DataFrame(index=pd.Index(identity)), grain)
    direct = entity is None or entity.is_unique
    positional = {name for name in quantitative_fields(review) if positional_number(review, name)}
    if direct:
        for name in quantitative_fields(review):
            if name in positional:
                continue
            measured_key = review.get("Measurement key", name).value
            if source_row_measure(review, name) or (key is not None and key == measured_key):
                values = pd.to_numeric(review.data[name], errors="coerce").set_axis(view.data.index)
                view.set_numeric(name, values, review.get("Unit", name).value or "")
    elif key is not None:
        for label, calc in entity_calculations(review, key).items():
            if not positional.intersection(calc.inputs):
                view.set_numeric(label, pd.Series(calc.values, dtype=float), calc.unit)

    for name in review.data:
        if review.get("Role", name).value != "category":
            continue
        values = review.data[name]
        if direct:
            values = values.set_axis(view.data.index)
        else:
            groups = values.groupby(entity, sort=False)
            if groups.nunique().gt(1).any():
                view.withheld[name] = f"Multiple values for some {key} profiles"
                continue
            values = groups.first()
        observed = set(values.dropna())
        if observed:
            order = [label for label in review.order(name) if label in observed]
            order.extend(sorted(observed - set(order)))
            label = name
            while label in view.attributes:
                label += " (category)"
            view.data[label] = values
            view.attributes[label] = ProfileAttribute(levels=tuple(order))
    return view


def lens_grains(review: Review) -> list[str | None]:
    source = profiles(review).lens_supported
    keys = relationship_keys(review)
    return ([None] if source else []) + [
        key for key in keys if (source and review.data[key].is_unique) or profiles(review, key).lens_supported
    ]


def lens_available(review: Review) -> bool:
    return profiles(review).lens_supported or any(profiles(review, key).lens_supported
                                                   for key in relationship_keys(review))


def filtered_profiles(view: Profiles, frame: pd.DataFrame, name: str, chosen: list[str] | tuple[float, float]) -> pd.DataFrame:
    values = view.data.loc[frame.index, name]
    if view.attributes[name].levels is not None:
        return frame[values.isin(chosen)]
    low, high = chosen
    return frame[values.between(low, high).fillna(False)]


def brush_update(event: object, size: int) -> tuple[int, list[list[float]]] | None:
    if not isinstance(event, dict):
        return None
    axis = event.get("axis")
    intervals = event.get("intervals")
    if type(axis) is not int or not 0 <= axis < size or not isinstance(intervals, list):
        return None
    result = []
    for interval in intervals:
        if not isinstance(interval, list) or len(interval) != 2 or not all(
            type(value) in (int, float) and isfinite(value) for value in interval
        ):
            return None
        result.append(sorted(interval))
    return axis, result


def brushed_count(view: Profiles, frame: pd.DataFrame, fields: list[str], brushes: dict[int, list[list[float]]]) -> int:
    selected = pd.Series(True, index=frame.index)
    for axis, intervals in brushes.items():
        if not intervals:
            continue
        name = fields[axis]
        values = frame[name]
        order = view.attributes[name].levels
        if order is not None:
            values = values.map({value: i for i, value in enumerate(order)})
        in_interval = pd.Series(False, index=frame.index)
        for low, high in intervals:
            in_interval |= values.between(low, high)
        selected &= in_interval
    return int(selected.sum())
