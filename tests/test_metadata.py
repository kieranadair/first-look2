import pytest

from metadata_review import analyse

DATA = b"""Order ID,Region,City,Day,Amount
01,East,A,2025-01-01,0
01,East,A,2025-01-03,7
02,West,B,2025-01-03,-2
03,West,C,2025-01-03,8
"""


@pytest.mark.parametrize("description", ["", "Each row is an order line."])
def test_review_and_correct_without_losing_other_views(description):
    review = analyse("orders.csv", DATA, description)
    assert review.get("Description").value == description
    assert review.get("Distinct", "Order ID").value == "3"
    assert review.get("Zeros", "Amount").value == "1"
    assert review.get("Precision", "Day").value == "day"
    assert review.get("Parent candidates", "City").value == "Region"
    assert review.get("Association", "Region", "City").origin == "skrub"
    assert review.get("Geography", "City").value == "city"
    assert review.get("Absence", "Day", "Region").value is None
    assert [c.field for c in review.charts()] == ["Region", "City"]
    review.correct("Role", ("Region",), "identifier")
    assert review.get("Role", "Region").origin == "Analyst"
    assert [c.field for c in review.charts()] == ["City"]
    assert review.get("Parent candidates", "City").value != "Region"
    review.correct("Role", ("Amount",), "category")
    assert [c.field for c in review.charts()] == ["City", "Amount"]


def test_only_gaps_go_to_model_and_observations_win():
    def model(payload):
        assert payload["description"] == "Sales in AUD"
        gaps = {(entry["property"], *entry["scope"]): entry["id"] for entry in payload["gaps"]}
        assert ("Zeros", "Amount") not in gaps
        assert ("Role", "Region") not in gaps
        return [
            {"id": gaps["Unit", "Amount"], "value": "AUD", "reason": "Description"},
            {"id": gaps["Absence", "Day", "City"], "value": "invented"},
            {"id": gaps["Order", "City"], "value": '["A","X"]'},
            {"id": -1, "value": "invalid"},
        ]

    review = analyse("orders.csv", DATA, "Sales in AUD", model=model)
    assert review.get("Unit", "Amount").value == "AUD"
    assert review.get("Unit", "Amount").status == "Proposed"
    assert review.get("Absence", "Day", "City").value is None
    assert review.get("Order", "City").value is None
    assert [c.field for c in review.charts()] == ["Region", "City"]


def test_revisit_review_and_change_chart():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.text_area[0].set_value("One row per line")
    app.sidebar.file_uploader[0].set_value(("orders.csv", DATA, "text/csv")).run()
    assert not app.exception
    app.sidebar.toggle[0].set_value(True).run()
    app.selectbox(key="property").select("Region · Role").run()
    app.selectbox[-1].select("identifier")
    app.button[-1].click().run()
    assert not app.exception
    assert [heading.value for heading in app.main.subheader] == ["Rows by City"]
    app.sidebar.toggle[0].set_value(False).run()
    assert [heading.value for heading in app.main.subheader] == ["Rows by City"]


def test_context_precedes_model_and_outage_keeps_local_results():
    def offline(payload):
        assert "Row meaning" not in {gap["property"] for gap in payload["gaps"]}
        raise TimeoutError()

    review = analyse("orders.csv", DATA, "Each row is an order line.", model=offline)
    assert review.get("Row meaning").value == "an order line"
    assert review.notice
    assert review.get("Unit", "Amount").value is None
    assert [c.field for c in review.charts()] == ["Region", "City"]
