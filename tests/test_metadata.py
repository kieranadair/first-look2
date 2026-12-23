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
    assert review.get("Quartiles", "Amount").value == "[-0.5, 3.5, 7.25]"
    assert review.get("Precision", "Day").value == "day"
    assert review.get("Observed spacing", "Day").value == "2 days 00:00:00 to 2 days 00:00:00"
    assert review.get("Coverage", "Day", "Region").value == "1 of 2 groups lack observed dates"
    assert float(review.get("Association", "Region", "City").value) == pytest.approx(1)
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
            {"id": gaps["Absence", "Day", "City"], "value": "invented", "reason": "Guess"},
            {"id": gaps["Order", "City"], "value": '["A","X"]', "reason": "Guess"},
            {"id": -1, "value": "invalid"},
        ]

    review = analyse("orders.csv", DATA, "Sales in AUD", model=model)
    assert review.get("Unit", "Amount").value == "AUD"
    assert review.get("Unit", "Amount").status == "Proposed"
    assert review.get("Absence", "Day", "City").value is None
    assert review.get("Order", "City").value is None
    assert [c.field for c in review.charts()] == ["Region", "City"]


@pytest.mark.parametrize("description, row_meaning", [("", ""), ("Each row is an order line.", "an order line")])
def test_revisit_review_and_change_chart(description, row_meaning):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.text_area[0].set_value(description)
    app.sidebar.file_uploader[0].set_value(("orders.csv", DATA, "text/csv")).run()
    assert not app.exception
    app.sidebar.toggle[0].set_value(True).run()
    facts = app.main.dataframe[0].value
    assert facts.loc[facts["Property"] == "Row meaning", "Value"].fillna("").tolist() == [row_meaning]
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


def test_reanalysis_keeps_corrections_out_of_model_questions():
    review = analyse("orders.csv", DATA)
    review.correct("Unit", ("Amount",), "AUD")
    review.correct("Role", ("Region",), "identifier")

    def model(payload):
        assert payload["fields"]["Amount"]["Unit"] == "AUD"
        assert payload["fields"]["Region"]["Role"] == "identifier"
        assert all(q["property"] != "Unit" for q in payload["gaps"])
        return []

    updated = analyse("orders.csv", DATA, "Sales", model=model, previous=review)
    assert [c.field for c in updated.charts()] == ["City"]


def test_monthly_series_respect_context_and_measure_scope():
    data = b"Month,Area,Sales,Balance\n2025-01,A,-5,30\n2025-02,A,2,20\n2025-02,B,1,10"

    def model(payload):
        assert payload["fields"]["Sales"]["Unit"] == "USD"
        assert all(g["property"] != "Absence" for g in payload["gaps"])
        return [{"id": g["id"], "value": "positive only", "reason": "Header"}
                for g in payload["gaps"] if g["property"] == "Valid domain"]

    review = analyse("sales.csv", data, "Sales are monthly balances in USD. Missing records mean unknown.", model)
    assert review.get("Precision", "Month").value == "month"
    assert review.get("Valid domain", "Sales").value is None
    review.correct("Absence", ("Month", "Area", "Sales"), "zero_activity")
    assert review.get("Absence", "Month", "Area", "Balance").value == "null"
    assert [c.field for c in review.charts()] == ["Area"]


def test_openai_transport_uses_only_summaries_and_proposed_answers(monkeypatch):
    import json
    import requests

    from interpretation import interpret

    def respond(url, **kwargs):
        assert url == "https://api.openai.com/v1/chat/completions"
        assert kwargs["headers"]["Authorization"] == "Bearer test-only"
        payload = json.loads(kwargs["json"]["messages"][1]["content"])
        assert "secret-order-id" not in json.dumps(payload)
        unit = next(g for g in payload["gaps"] if g["property"] == "Unit")
        answer = {"id": unit["id"], "value": "EUR", "reason": "Sales in euros"}
        content = json.dumps({"answers": [answer]})
        response = requests.Response()
        response.status_code = 200
        response._content = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
        return response

    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    monkeypatch.setattr(requests, "post", respond)
    review = analyse("orders.csv", DATA.replace(b"01,East", b"secret-order-id,East"),
                     "Sales in euros", model=interpret)
    assert review.get("Unit", "Amount").value == "EUR"
    assert review.get("Unit", "Amount").origin == "Model"
