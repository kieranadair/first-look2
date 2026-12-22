from io import BytesIO
from pathlib import Path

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
    assert len(app.main.get("bidi_component")) == len(app.main.subheader)
    assert [heading.value for heading in app.main.subheader] == ["Rows by Region", "Rows by Priority"]
    assert "4 source rows" in app.main.caption[0].value


def test_repeated_camel_case_identifier_does_not_become_a_category():
    charts = investigate("extract.csv", b"CustomerID,Region\nAB,N\nAB,N\nCD,S")
    assert [chart.field for chart in charts] == ["Region"]


def test_call_center_orders_sentiment_and_withholds_dates():
    path = Path("data/samples/flat/rwfd_call_center.csv")
    groups = {c.field: c.bars for c in investigate(path.name, path.read_bytes())}
    assert [value for value, _ in groups["sentiment"]] == [
        "Very Negative", "Negative", "Neutral", "Positive", "Very Positive"
    ]
    assert "call_timestamp" not in groups


def test_blank_label_does_not_hide_literal_token():
    chart, = investigate("tokens.csv", b"Group,n\n(blank),1\n,2\nA,3\nA,4")
    assert chart.labels == ["A", "(blank)", "(empty cell)"]


def test_coded_groups_are_distinct_from_record_ids_and_quantities():
    data = b"item_id,type_id,is_ready,qty\n1,2,0,0\n1,2,1,1\n2,3,0,0"
    assert {c.field: c.bars for c in investigate("codes.csv", data)} == {
        "type_id": [("2", 2), ("3", 1)],
        "is_ready": [("0", 2), ("1", 1)],
    }
