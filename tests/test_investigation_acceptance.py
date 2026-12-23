from datetime import date, timedelta
from pathlib import Path

from streamlit.testing.v1 import AppTest


SAMPLES = Path("data/samples/flat")
TIME = "Variation through time"
CATEGORIES = "Variation within categories"


def upload(name: str, section: str, description: str = ""):
    file = SAMPLES / name
    app = AppTest.from_file("../app.py", default_timeout=90).run()
    app.sidebar.radio[0].set_value(section)
    if description:
        app.sidebar.text_area[0].set_value(description)
    app.sidebar.file_uploader[0].set_value((file.name, file.read_bytes(), "text/csv")).run()
    assert not app.exception
    return app


def widget(widgets, label: str):
    return next(w for w in widgets if w.label == label)


def correct(app, family: str, subject: str, prop: str, value: str) -> None:
    review = widget(app.selectbox, "Review")
    if review.value != family:
        review.select(family).run()
    app.selectbox(key="property").select(f"{subject} · {prop}").run()
    widget(app.selectbox, prop).select(value)
    widget(app.button, "Apply correction").click().run()
    assert not app.exception


def test_call_center_upload_keeps_daily_counts_when_hourly_precision_is_withheld():
    app = upload("rwfd_call_center.csv", TIME)
    widget(app.main.selectbox, "Measure").select("Row count").run()
    app.sidebar.toggle[0].set_value(True).run()
    for prop, value in [("Date role", "event"), ("Process", "event"), ("Expected cadence", "hour")]:
        correct(app, "Time", "call_timestamp", prop, value)
    assert any("finer than the recorded date precision" in value.value for value in app.main.info)
    assert not any(w.label == "Period" for w in app.main.selectbox)
    correct(app, "Time", "call_timestamp", "Expected cadence", "day")
    assert "Hour" not in widget(app.main.selectbox, "Period").options
    widget(app.main.checkbox, "Inspect period coverage").set_value(True).run()
    coverage = app.main.dataframe[-1].value
    assert coverage["Value"].sum() == 32941
    assert not app.exception


def test_supply_chain_upload_withholds_trend_but_keeps_category_comparisons():
    app = upload("rwfd_supply_chain__orderlist.csv", TIME)
    widget(app.main.selectbox, "Measure").select("Value of Weight").run()
    assert any("one observed date" in value.value.lower() for value in app.main.info)
    assert not any(w.label == "Moving average" for w in app.main.selectbox)
    widget(app.main.checkbox, "Inspect period coverage").set_value(True).run()
    assert len(set(app.main.dataframe[-1].value["Date"])) == 1
    app.sidebar.radio[0].set_value(CATEGORIES).run()
    assert "Rows" in widget(app.main.multiselect, "Compare by Plant Code").options
    assert "Valid Weight" in widget(app.main.multiselect, "Compare by Plant Code").options
    assert not app.exception


def test_financials_upload_reacts_to_reviewed_flow_without_summing_snapshots():
    app = upload("rwfd_financials.csv", TIME, "Each row is a finance record. Sales are in USD.")
    widget(app.main.selectbox, "Identify items by").select("Company").run()
    widget(app.main.selectbox, "Item").select("Everest Group").run()
    widget(app.main.selectbox, "Measure").select("Value of Sales").run()
    assert any("process is unresolved" in value.value for value in app.main.info)
    app.sidebar.toggle[0].set_value(True).run()
    for family, scope, prop, value in [
        ("Time", "Month", "Date role", "period"),
        ("Time", "Month", "Expected cadence", "month"),
        ("Time", "Month × Company × Sales", "Process", "flow"),
        ("Values and operations", "Sales × Company", "Add across rows", "yes"),
        ("Values and operations", "Sales", "Add across time", "yes"),
    ]:
        correct(app, family, scope, prop, value)
    assert any("USD" in value.value and "Month periods" in value.value for value in app.main.caption)
    assert "Quarter" in widget(app.main.selectbox, "Period").options
    assert widget(app.main.selectbox, "Moving average").options[0] == "Off"
    correct(app, "Time", "Month × Company × Assets", "Process", "snapshot")
    correct(app, "Values and operations", "Assets", "Quantity kind", "balance")
    widget(app.main.selectbox, "Measure").select("Value of Assets").run()
    assert any("No aggregation is supported" in value.value for value in app.main.info)
    assert not any(w.label == "Moving average" for w in app.main.selectbox)
    widget(app.main.checkbox, "Inspect period coverage").set_value(True).run()
    assert 143232945.1838 in app.main.dataframe[-1].value["Value"].tolist()
    assert not app.exception


def test_superstore_upload_shows_overlapping_order_counts_and_retains_drill_whole():
    app = upload("tableau_superstore__orders.csv", CATEGORIES)
    assert "Distinct Order" in widget(app.main.multiselect, "Compare by Category").options
    assert "Distinct Order" in widget(app.main.multiselect, "Compare by Region").options
    app.sidebar.toggle[0].set_value(True).run()
    correct(app, "Categories and hierarchies", "Sub-Category", "Parent", "Category")
    widget(app.main.radio, "Explore").set_value("Contributions and concentration").run()
    widget(app.main.selectbox, "Group by").select("Category").run()
    assert "Distinct Order" not in widget(app.main.selectbox, "Contribution").options
    decisions = next(table.value for table in app.main.dataframe if "Calculation" in table.value and "Reason" in table.value)
    assert any("overlap" in value.lower() for value in decisions.loc[decisions["Calculation"] == "Distinct Order", "Reason"])
    widget(app.main.selectbox, "Contribution").select("Rows").run()
    widget(app.main.selectbox, "Detail by").select("Sub-Category").run()
    widget(app.main.selectbox, "Expand an item").select("Furniture").run()
    shares = [table.value for table in app.main.dataframe if "% of whole" in table.value]
    assert set(shares[0]["Item"]) == {"Furniture", "Office Supplies", "Technology"}
    assert abs(shares[1].loc[shares[1]["Item"] == "Chairs", "% of whole"].iloc[0] - 617 / 9994 * 100) < 1e-9
    widget(app.main.selectbox, "Group by").select("Region").run()
    widget(app.main.selectbox, "Contribution").select("Distinct Order").run()
    assert any("5,009" in value.value for value in app.main.caption)
    assert not app.exception


def test_reviewed_period_calculations_can_use_overlays_and_time_patterns(monkeypatch):
    rows = ["Date,Order ID,Sales"]
    for index in range(32):
        stamp = date(2024, 1, 20) + timedelta(days=index)
        rows.extend(f"{stamp},O{index}-{line // 2},{index + line}" for line in range(1 + index % 3))
    app = AppTest.from_file("../app.py", default_timeout=90).run()
    import time_pattern_charts

    charts = {}
    monkeypatch.setattr(time_pattern_charts, "st_echarts",
                        lambda options, key, **_: charts.update({key.split("-", 1)[0]: options}))
    app.sidebar.radio[0].set_value(TIME)
    app.sidebar.file_uploader[0].set_value(("events.csv", "\n".join(rows).encode(), "text/csv")).run()
    app.sidebar.toggle[0].set_value(True).run()
    for prop, value in [("Date role", "event"), ("Expected cadence", "day"), ("Process", "event")]:
        correct(app, "Time", "Date", prop, value)
    correct(app, "Values and operations", "Sales", "Mean", "yes")
    for measure, value in [("Distinct count of Order ID", 2), ("Mean of Sales", 3)]:
        widget(app.main.selectbox, "Measure").select(measure).run()
        assert "Trailing 2 days" in widget(app.main.selectbox, "Moving average").options
        widget(app.main.selectbox, "Moving average").select(2).run()
        widget(app.main.checkbox, "Show low, mean and high").set_value(True).run()
        widget(app.main.toggle, "Explore cycles and dense periods").set_value(True).run()
        assert set(widget(app.main.radio, "Time pattern").options) == {
            "Recurring cycle", "Calendar heatmap", "Horizon chart"
        }
        widget(app.main.radio, "Time pattern").set_value("Calendar heatmap").run()
        assert ["2024-01", "22", value, "Observed"] in charts["heatmap"]["series"][0]["data"]
        assert not app.exception
