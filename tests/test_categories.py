from io import BytesIO

import pytest
from openpyxl import Workbook

from investigation import investigate

ROWS = [
    ["001", "East", "High", "0"],
    ["001", "West", "Low", "9"],
    ["002", "West", "High", "12"],
    ["003", "West", "Medium", "3"],
]


def upload(extension, headers):
    rows = [headers, *ROWS]
    if extension == "csv":
        return "\n".join(",".join(row) for row in rows).encode()
    workbook = Workbook()
    for row in rows:
        workbook.active.append(row)
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
@pytest.mark.parametrize("headers", [
    ["Order ID", "Region", "Priority", "Value"],
    ["Reference ID", "Area", "Level", "Amount"],
])
def test_upload_to_ordered_row_counts(extension, headers):
    charts = investigate(f"table.{extension}", upload(extension, headers))
    assert {chart.field: chart.bars for chart in charts} == {
        headers[1]: [("West", 3), ("East", 1)],
        headers[2]: [("Low", 1), ("Medium", 1), ("High", 2)],
    }


def test_only_supported_groups_count_source_tokens():
    charts = investigate("extract.csv", b"""customer_id,Referral,Price,Recorded,Key,Constant
AB,NA,0,2020-03-20 08:47:01,A,x
AB,None,2.5,2020-03-21 08:47:01,B,x
CD,0,-1,2020-03-20 08:47:01,C,x
EF,001,0,2020-03-20 08:47:01,D,x
EF,,2,2020-03-20 08:47:01,E,x
EF,None,1,2020-03-20 08:47:01,F,x""")
    assert {chart.field: chart.bars for chart in charts} == {
        "Referral": [("None", 2), ("NA", 1), ("0", 1), ("001", 1), ("", 1)]
    }


def test_superstore_groups_records_without_ranking_entity_names():
    from pathlib import Path

    path = Path("data/samples/flat/tableau_superstore__orders.csv")
    groups = {c.field: c.bars for c in investigate(path.name, path.read_bytes())}
    assert "Customer Name" not in groups
    assert "Order ID" not in groups
    assert groups["Category"] == [
        ("Office Supplies", 6026), ("Furniture", 2121), ("Technology", 1847)
    ]


def test_reviewed_roles_and_order_take_precedence_over_storage_and_names():
    from investigation import Field

    charts = investigate(
        "coded.csv", b"Code,Tag\n0,A\n1,A\n2,B\n2,B",
        {"Code": Field("category", ("1", "0", "2")), "Tag": Field("identifier")},
    )
    assert {c.field: c.bars for c in charts} == {"Code": [("1", 1), ("0", 1), ("2", 2)]}


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_upload_in_first_section(extension):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=15).run()
    data = upload(extension, ["Order ID", "Region", "Priority", "Value"])
    app.sidebar.file_uploader[0].set_value((f"table.{extension}", data, "application/octet-stream")).run()
    assert not app.exception
    assert [heading.value for heading in app.main.subheader] == ["Rows by Region", "Rows by Priority"]
    assert "4 source rows" in app.main.caption[0].value
