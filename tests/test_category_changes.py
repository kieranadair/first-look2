from category_changes import category_changes
from metadata_review import analyse


SAMPLE = b"""Month,Area,Sales
2024-01,A,10
2024-02,A,11
2024-03,A,12
2024-04,A,13
2024-01,B,20
2024-03,B,
2024-04,B,22
2024-02,C,5
2024-03,C,6
2024-04,C,8
2024-01,D,9
,Undated,99
"""


def reviewed_sample(data=SAMPLE):
    review = analyse("flows.csv", data)
    for name, scope, value in [
        ("Date role", ("Month",), "period"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month", "Sales"), "flow"),
        ("Add across rows", ("Sales",), "yes"),
        ("Add across time", ("Sales",), "yes"),
    ]:
        review.correct(name, scope, value)
    return review


def test_slopes_keep_one_sided_items_and_trajectories_keep_gaps():
    review = reviewed_sample()
    view = category_changes(review, "Month", "Area", "Sales")
    jan, feb, mar, apr = view.periods
    assert view.excluded == 1
    assert "Undated" not in view.items
    assert [p.value for p in view.points("A", [jan, apr])] == [10, 13]
    assert [p.value for p in view.points("B", [jan, apr])] == [20, 22]
    assert [p.value for p in view.points("C", [jan, apr])] == [None, 8]
    assert [p.value for p in view.points("D", [jan, apr])] == [9, None]
    assert [p.status for p in view.points("B", view.periods)] == [
        "Observed", "Absent", "Explicit null", "Observed",
    ]
    assert view.wholes == {jan: 39, feb: 16, apr: 43}
    assert view.points("A", [jan], shares=True)[0].value == 10 / 39 * 100
    assert view.points("A", [mar], shares=True)[0].value is None

    review.correct("Absence", ("Month", "Area", "Sales"), "zero_activity")
    updated = category_changes(review, "Month", "Area", "Sales")
    assert [p.value for p in updated.points("C", [jan, apr])] == [0, 8]
    assert [p.value for p in updated.points("D", [jan, apr])] == [9, 0]
    assert [(p.value, p.status) for p in updated.points("B", [feb, mar])] == [
        (0, "Zero activity"), (None, "Explicit null"),
    ]
    assert updated.wholes == view.wholes


def test_signed_interior_total_withholds_shares_for_that_period_only():
    review = reviewed_sample(SAMPLE.replace(b"2024-03,B,", b"2024-03,B,-2"))
    view = category_changes(review, "Month", "Area", "Sales")
    jan, _, mar, apr = view.periods
    assert mar not in view.wholes
    assert [p.value for p in view.points("B", [jan, mar, apr])] == [20, -2, 22]
    assert [p.value is not None for p in view.points("B", [jan, mar, apr], shares=True)] == [True, False, True]


def test_snapshot_comparison_detects_different_dates_within_an_endpoint():
    review = analyse("balance.csv", b"Date,Area,Balance\n2024-01-01,A,10\n2024-02-01,A,11\n"
                     b"2024-01-31,B,20\n2024-02-01,B,22\n2024-01-01,C,30\n2024-02-01,C,32\n"
                     b"2024-01-26,D,40\n")
    for name, scope, value in [
        ("Date role", ("Date",), "observation"),
        ("Expected cadence", ("Date",), "month"),
        ("Process", ("Date", "Balance"), "snapshot"),
    ]:
        review.correct(name, scope, value)
    view = category_changes(review, "Date", "Area", "Balance")
    jan, feb = view.periods
    assert not view.comparable_endpoints(["A", "B", "C", "D"], [jan, feb])
    assert view.comparable_endpoints(["A", "C", "D"], [jan, feb])
    assert [p.date[:10] for p in view.points("B", [jan, feb])] == ["2024-01-31", "2024-02-01"]
    assert [p.value for p in view.points("B", [jan, feb])] == [20, 22]


def test_different_source_dates_in_a_whole_need_time_additivity():
    review = analyse("flows.csv", b"Month,Area,Sales\n2024-01-01,A,10\n2024-02-01,A,11\n"
                     b"2024-01-31,B,20\n2024-02-01,B,22\n")
    for name, scope, value in [
        ("Date role", ("Month",), "event"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month", "Sales"), "flow"),
        ("Add across rows", ("Sales",), "yes"),
        ("Add across time", ("Sales",), "no"),
    ]:
        review.correct(name, scope, value)
    view = category_changes(review, "Month", "Area", "Sales")
    jan, feb = view.periods
    assert [p.value for p in view.points("B", view.periods)] == [20, 22]
    assert view.wholes == {feb: 33}
    assert "time additivity" in view.share_reasons[jan]


def test_reviewed_means_and_distinct_counts_have_different_share_rules():
    review = reviewed_sample(b"Month,Area,Order ID,Sales\n2024-01,A,O1,10\n2024-01,A,O1,20\n"
                             b"2024-01,B,O2,30\n2024-02,A,O3,40\n2024-02,B,O3,50\n")
    review.correct("Role", ("Order ID",), "identifier")
    review.correct("Entity", ("Order ID",), "Order")
    review.correct("Process", ("Month",), "event")
    review.correct("Mean", ("Sales",), "yes")
    means = category_changes(review, "Month", "Area", "Sales", operation="mean")
    assert [p.value for p in means.points("A", means.periods)] == [15, 40]
    assert not means.wholes
    counts = category_changes(review, "Month", "Area", "Order ID", operation="distinct")
    jan, feb = counts.periods
    assert [p.value for p in counts.points("A", counts.periods)] == [1, 1]
    assert counts.wholes == {jan: 2}
    assert "multiple items" in counts.share_reasons[feb]


def test_category_change_controls_keep_period_wholes_when_items_are_filtered(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import category_change_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts["slope" if key.startswith("category-slope") else "trajectory"] = options

    monkeypatch.setattr(category_change_charts, "st_echarts", capture)
    app.sidebar.file_uploader[0].set_value(("flows.csv", SAMPLE, "text/csv")).run()
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    for property_name, choice in [("Date role", "period"), ("Expected cadence", "month"), ("Process", "event")]:
        app.selectbox(key="property").select(f"Month · {property_name}").run()
        next(w for w in app.selectbox if w.label == property_name).select(choice)
        app.button[0].click().run()
    app.main.radio[0].set_value("Compare changes over time").run()
    slope = {series["name"]: series for series in charts["slope"]["series"]}
    trajectory = {series["name"]: series for series in charts["trajectory"]["series"]}
    assert slope["C"]["data"] == [None, 1]
    assert slope["B"]["data"] == [1, 1]
    assert [point[1] for point in trajectory["B"]["data"]] == [1, None, 1, 1]
    assert trajectory["B"]["connectNulls"] is False

    next(w for w in app.radio if w.label == "Display").set_value("Share of period whole").run()
    next(w for w in app.multiselect if w.label == "Show only items").set_value(["A"]).run()
    next(w for w in app.checkbox if w.label == "Inspect coverage and period wholes").set_value(True).run()
    assert charts["slope"]["series"][0]["data"] == [1 / 3 * 100, 1 / 3 * 100]
    assert app.main.dataframe[-2].value["Period whole"].tolist() == [3, 2, 3, 3]
    assert app.main.dataframe[-1].value["Item"].unique().tolist() == ["A"]

    app.selectbox(key="property").select("Month × Area · Absence").run()
    next(w for w in app.selectbox if w.label == "Absence").select("zero_activity")
    app.button[0].click().run()
    next(w for w in app.multiselect if w.label == "Show only items").set_value([]).run()
    slope = {series["name"]: series for series in charts["slope"]["series"]}
    trajectory = {series["name"]: series for series in charts["trajectory"]["series"]}
    assert slope["C"]["data"][0] == {"value": 0, "symbol": "emptyCircle"}
    assert trajectory["B"]["data"][1] == {"value": ["2024-02-01T00:00:00Z", 0], "symbol": "emptyCircle"}
    assert app.main.dataframe[-2].value["Period whole"].tolist() == [3, 2, 3, 3]
    assert not app.exception
