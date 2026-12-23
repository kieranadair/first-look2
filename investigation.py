import csv
import re
from collections import Counter
from dataclasses import dataclass
from io import BytesIO, StringIO
from typing import Literal

from openpyxl import load_workbook


@dataclass
class RowCounts:
    field: str
    bars: list[tuple[str, int]]

    @property
    def labels(self) -> list[str]:
        return group_labels([value for value, _ in self.bars])


def group_labels(values: list[str]) -> list[str]:
    blank = "(empty cell)"
    while blank in values:
        blank += "*"
    return [value or blank for value in values]


def read_table(filename: str, content: bytes) -> tuple[str, list[list[str]]]:
    if filename.lower().endswith(".csv"):
        return "UTF-8 CSV", list(csv.reader(StringIO(content.decode("utf-8-sig"), newline="")))
    book = load_workbook(BytesIO(content), read_only=True, data_only=True)
    try:
        return book.worksheets[0].title, [
            ["" if cell is None else str(cell) for cell in row]
            for row in book.worksheets[0].values
        ]
    finally:
        book.close()


Role = Literal["identifier", "number", "time", "possible identifier", "category"]


@dataclass(frozen=True)
class Field:
    role: Role
    order: tuple[str, ...] = ()


def infer_field(name: str, counts: Counter[str], observed: set[str]) -> Field:
    words = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    if observed and {value.casefold() for value in observed} <= {"0", "1", "true", "false"} and re.match(r"(is|has)[ _-]", words, re.I):
        return Field("category")
    if re.search(r"(^|[ _-])(type|category)[ _-]id$", words, re.I) and any(
        counts[v] > 1 for v in observed
    ):
        return Field("category")
    if re.search(r"(customer|patient|employee|first|last)[ _-]*name$", words, re.I):
        return Field("identifier")
    if re.search(r"(^|[\W_])(id|identifier|uuid|key)($|[\W_])", words, re.I):
        return Field("identifier")

    scales = (
        ("low", "medium", "high"),
        ("very negative", "negative", "neutral", "positive", "very positive"),
    )
    for levels in scales:
        if all(v.casefold() in levels for v in observed):
            order = sorted(observed, key=lambda v: (levels.index(v.casefold()), v))
            return Field("category", tuple(order))

    number = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
    if all(number.fullmatch(v.strip()) for v in observed):
        return Field("number")
    date = re.compile(
        r"(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{4})"
        r"(?:[ T]\d{1,2}:\d{2}.*)?"
    )
    if all(date.fullmatch(v.strip()) for v in observed):
        return Field("time")
    if all(counts[v] == 1 for v in observed):
        return Field("possible identifier")
    return Field("category")


def investigate(
    filename: str, content: bytes, reviewed: dict[str, Field] | None = None
) -> list[RowCounts]:
    _, table = read_table(filename, content)
    return row_counts(table, reviewed)


def row_counts(table: list[list[str]], reviewed: dict[str, Field] | None) -> list[RowCounts]:
    if len(table) < 2 or not table[0]:
        raise ValueError("A header and at least one data row are required.")
    headers, *rows = table
    charts = []
    for name, values in zip(headers, zip(*rows, strict=True), strict=True):
        counts = Counter(values)
        observed = set(counts) - {""}
        if len(observed) < 2:
            continue
        field = (reviewed or {}).get(name) or infer_field(name, counts, observed)
        if field.role != "category":
            continue
        bars = counts.most_common()
        if field.order:
            ranks = {value: i for i, value in enumerate(field.order)}
            bars.sort(key=lambda pair: ranks.get(pair[0], len(ranks)))
        charts.append(RowCounts(name, bars))
    return charts
