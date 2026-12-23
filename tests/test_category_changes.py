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


def test_category_change_controls_keep_period_wholes_when_items_are_filtered(monkeypatch):
    from streamlit.testing.v1 import AppTest

    import category_change_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts["slope" if key.startswith("category-slope") else "trajectory"] = options

    monkeypatch.setattr(category_change_charts, "st_echarts", capture)
    app = AppTest.from_file("../app.py", default_timeout=60).run()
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
    assert trajectory["B"]["data"] == [1, None, 1, 1]
    assert trajectory["B"]["connectNulls"] is False

    next(w for w in app.radio if w.label == "Display").set_value("Share of period whole").run()
    next(w for w in app.multiselect if w.label == "Show only items").set_value(["A"]).run()
    next(w for w in app.checkbox if w.label == "Inspect coverage and period wholes").set_value(True).run()
    assert charts["slope"]["series"][0]["data"] == [1 / 3 * 100, 1 / 3 * 100]
    assert app.main.dataframe[-2].value["Period whole"].tolist() == [3, 2, 3, 3]
    assert app.main.dataframe[-1].value["Item"].unique().tolist() == ["A"]
    assert not app.exception
