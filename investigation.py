import csv
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO, StringIO

from openpyxl import load_workbook


@dataclass
class RowCounts:
    field: str
    bars: list[tuple[str, int]]


def read_table(filename: str, content: bytes) -> list[list[str]]:
    if filename.lower().endswith(".csv"):
        return list(csv.reader(StringIO(content.decode("utf-8-sig"), newline="")))
    book = load_workbook(BytesIO(content), read_only=True, data_only=True)
    try:
        return [
            ["" if cell is None else str(cell) for cell in row]
            for row in book.worksheets[0].values
        ]
    finally:
        book.close()


def infer_role(field: str, values: tuple[str, ...]) -> str:
    if re.search(r"(customer|patient|employee|first|last)[ _-]*name$", field, re.I):
        return "identifier"
    if re.search(r"(^|[\W_])(id|identifier|uuid|key)($|[\W_])", field, re.I):
        return "identifier"
    observed = [value for value in values if value != ""]
    unique = set(observed)
    if len(unique) < 2:
        return "constant"
    if all(re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", v.strip())
           for v in unique):
        return "number"
    try:
        for value in unique:
            datetime.fromisoformat(value)
        return "time"
    except ValueError:
        pass
    if len(unique) == len(observed):
        return "possible identifier"
    return "category"


@dataclass(frozen=True)
class Field:
    role: str
    order: tuple[str, ...] = ()


def infer_field(name: str, values: tuple[str, ...]) -> Field:
    role = infer_role(name, values)
    levels = ("low", "medium", "high")
    observed = set(values) - {""}
    if role != "identifier" and all(v.casefold() in levels for v in observed):
        return Field("category", tuple(sorted(observed, key=lambda v: levels.index(v.casefold()))))
    return Field(role)


def investigate(
    filename: str, content: bytes, reviewed: dict[str, Field] | None = None
) -> list[RowCounts]:
    table = read_table(filename, content)
    if len(table) < 2 or not table[0]:
        raise ValueError("A header and at least one data row are required.")
    headers, *rows = table
    charts = []
    for name, values in zip(headers, zip(*rows, strict=True), strict=True):
        field = (reviewed or {}).get(name) or infer_field(name, values)
        if field.role != "category" or len(set(values) - {""}) < 2:
            continue
        bars = Counter(values).most_common()
        if field.order:
            ranks = {value: i for i, value in enumerate(field.order)}
            bars.sort(key=lambda pair: ranks.get(pair[0], len(ranks)))
        charts.append(RowCounts(name, bars))
    return charts
