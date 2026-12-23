from pathlib import Path

from metadata_review import analyse
from time_series import time_series


def test_missing_item_periods_preserve_nulls_and_observed_zeros():
    data = b"Month,Area,Sales\n2024-01,A,12\n2024-03,A,0\n2024-04,A,\n2024-01,B,9\n2024-02,B,8\n2024-03,B,7\n2024-04,B,6"
    review = analyse("flows.csv", data)
    review.correct("Date role", ("Month",), "period")
    review.correct("Expected cadence", ("Month",), "month")
    review.correct("Process", ("Month", "Area"), "flow")
    review.correct("Add across rows", ("Sales", "Area"), "yes")
    review.correct("Add across time", ("Sales",), "yes")
    view = time_series(review, "Month", "Area", "A", "Sales")
    assert view.mode == "line"
    assert [(p.value, p.status) for p in view.points] == [
        (12, "Observed"), (None, "Absent"), (0, "Observed"), (None, "Explicit null"),
    ]
    assert [p.value for p in time_series(review, "Month", "Area", "B", "Sales").points] == [9, 8, 7, 6]
    review.correct("Absence", ("Month", "Area", "Sales"), "zero_activity")
    view = time_series(review, "Month", "Area", "A", "Sales")
    assert [(p.value, p.status) for p in view.points] == [
        (12, "Observed"), (0, "Zero activity"), (0, "Observed"), (None, "Explicit null"),
    ]
    counts = time_series(review, "Month", "Area", "A")
    assert [p.value for p in counts.points] == [1, None, 1, 1]
    review.correct("Absence", ("Month", "Area"), "zero_activity")
    counts = time_series(review, "Month", "Area", "A")
    assert [p.value for p in counts.points] == [1, 0, 1, 1]
    review.correct_item_absence(("Month", "Area", "Sales"), "A", "null")
    assert time_series(review, "Month", "Area", "A", "Sales").points[1].value is None
    complete = time_series(review, "Month", "Area", "B", "Sales")
    assert [p.value for p in complete.points] == [9, 8, 7, 6]


def test_single_date_supply_chain_has_no_time_trend():
    from temporal import moving_window_limit, period_distributions, variability_references

    path = Path("data/samples/flat/rwfd_supply_chain__orderlist.csv")
    review = analyse(path.name, path.read_bytes())
    view = time_series(review, "Order Date", field="Weight")
    assert view.mode != "line"
    assert "one observed date" in view.reason.lower()
    assert moving_window_limit(view) == 0
    assert not variability_references(view)
    assert "more than one observed date" in period_distributions(review, "Order Date", "Weight").reason


def test_financials_process_controls_period_totals_and_snapshot_balances():
    path = Path("data/samples/flat/rwfd_financials.csv")
    review = analyse(path.name, path.read_bytes())
    company = ("Month", "Company")
    review.correct("Date role", ("Month",), "period")
    review.correct("Expected cadence", ("Month",), "month")
    sales = time_series(review, *company, "Everest Group", "Sales")
    assert sales.mode == "dots"
    assert "process is unresolved" in sales.reason
    review.correct("Process", (*company, "Sales"), "flow")
    review.correct("Add across rows", ("Sales", "Company"), "yes")
    review.correct("Add across time", ("Sales",), "yes")
    sales = time_series(review, *company, "Everest Group", "Sales")
    assert sales.mode == "line"
    assert sales.grains == ("month", "quarter", "year")
    assert len(sales.points) == 60
    review.correct("Process", (*company, "Assets"), "snapshot")
    review.correct("Quantity kind", ("Assets",), "balance")
    assets = time_series(review, *company, "Everest Group", "Assets")
    assert assets.mode == "dots"
    assert not assets.grains
    assert "No aggregation" in assets.reason
    assert any(point.value == 143232945.1838 for point in assets.points)


def test_coarser_totals_keep_missing_months_and_partial_boundaries_distinct():
    data = b"Month,Sales\n2024-02,1\n2024-03,2\n2024-04,3\n2024-06,6\n2024-07,7\n2024-08,8\n2024-09,9"
    review = analyse("flows.csv", data)
    review.correct("Date role", ("Month",), "period")
    review.correct("Expected cadence", ("Month",), "month")
    review.correct("Process", ("Month", "Sales"), "flow")
    review.correct("Add across rows", ("Sales",), "yes")
    review.correct("Add across time", ("Sales",), "yes")
    monthly = time_series(review, "Month", field="Sales")
    assert monthly.points[3].status == "Absent from table"
    quarterly = time_series(review, "Month", field="Sales", grain="quarter")
    assert [(p.value, p.status) for p in quarterly.points] == [
        (None, "Partial period"), (None, "Contains absent periods"), (24, "Observed"),
    ]
    review.correct("Absence", ("Month", "Sales"), "zero_activity")
    quarterly = time_series(review, "Month", field="Sales", grain="quarter")
    assert [p.value for p in quarterly.points] == [None, 9, 24]


def test_time_page_refreshes_period_coverage_after_metadata_correction():
    from streamlit.testing.v1 import AppTest

    data = b"Month,Area,Sales\n2024-01,A,12\n2024-03,A,0\n2024-04,A,\n2024-01,B,9\n2024-02,B,8\n2024-03,B,7\n2024-04,B,6"
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value(("flows.csv", data, "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    assert any("process is unresolved" in msg.value for msg in app.main.info)
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    for target, prop, value in [
        ("Month · Expected cadence", "Expected cadence", "month"),
        ("Month · Date role", "Date role", "period"),
        ("Month × Area · Process", "Process", "flow"),
    ]:
        app.selectbox(key="property").select(target).run()
        next(w for w in app.selectbox if w.label == prop).select(value)
        app.button[0].click().run()
    next(w for w in app.selectbox if w.label == "Review").select("Values and operations").run()
    app.selectbox(key="property").select("Sales × Area · Add across rows").run()
    next(w for w in app.selectbox if w.label == "Add across rows").select("yes")
    app.button[0].click().run()

    next(w for w in app.selectbox if w.label == "Identify items by").select("Area").run()
    next(w for w in app.checkbox if w.label == "Inspect period coverage").set_value(True).run()
    assert app.main.dataframe[-1].value["Coverage"].tolist() == ["Observed", "Absent", "Observed", "Explicit null"]
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    app.selectbox(key="property").select("Month × Area × Sales · Absence").run()
    next(w for w in app.selectbox if w.label == "Apply absence to").select("A")
    next(w for w in app.selectbox if w.label == "Absence").select("zero_activity")
    app.button[0].click().run()
    table = app.main.dataframe[-1].value
    assert table["Coverage"].tolist() == ["Observed", "Zero activity", "Observed", "Explicit null"]
    assert table["Value"].iloc[:3].tolist() == [12, 0, 0]
    assert not app.exception



def test_snapshot_dates_are_preserved_with_or_without_period_coverage():
    review = analyse("balances.csv", b"Date,Balance\n2024-01-31,12\n2024-03-31,18")
    review.correct("Process", ("Date", "Balance"), "snapshot")
    review.correct("Expected cadence", ("Date",), "month")
    assert time_series(review, "Date", field="Balance").mode == "dots"
    review.correct("Date role", ("Date",), "observation")
    review.correct("Absence", ("Date", "Balance"), "zero_activity")
    regular = time_series(review, "Date", field="Balance")
    assert [point.date[:10] for point in regular.points] == ["2024-01-31", "2024-02-01", "2024-03-31"]
    assert regular.points[0].period == "2024-01-01T00:00:00"
    assert regular.points[1].value is None
    review.correct("Expected cadence", ("Date",), "irregular")
    irregular = time_series(review, "Date", field="Balance")
    assert irregular.mode == "dots"
    assert [p.value for p in irregular.points] == [12, 18]


def test_mixed_month_and_day_tokens_cannot_manufacture_a_daily_reading():
    review = analyse("readings.csv", b"Date,Value\n2024-01,12\n2024-02-15,18")
    assert not time_series(review, "Date", field="Value").points
    assert "mixed" in time_series(review, "Date", field="Value").reason.lower()
