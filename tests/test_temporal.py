from metadata_review import analyse
from temporal import moving_average, moving_window_limit, period_distributions, variability_references
from time_series import time_series


def test_moving_average_requires_complete_periods_but_references_use_the_full_series():
    review = analyse("sales.csv", b"Month,Sales\n2024-01,2\n2024-02,4\n2024-04,8\n"
                     b"2024-05,10\n2024-06,12\n2024-07,\n2024-08,14\n")
    for name, scope, value in [
        ("Date role", ("Month",), "period"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month", "Sales"), "flow"),
        ("Add across rows", ("Sales",), "yes"),
    ]:
        review.correct(name, scope, value)
    view = time_series(review, "Month", field="Sales")
    assert moving_window_limit(view) == 3
    assert moving_average(view, 4) == []
    assert moving_average(view, 3) == [None, None, None, None, None, 10, None, None]
    assert variability_references(view) == {"Low": 2, "Mean": 50 / 6, "High": 14}
    review.correct("Absence", ("Month", "Sales"), "zero_activity")
    view = time_series(review, "Month", field="Sales")
    assert moving_window_limit(view) == 6
    assert moving_average(view, 3) == [None, None, 2, 4, 6, 10, None, None]


def test_period_distributions_use_observations_and_align_groups_across_gaps():
    review = analyse("readings.csv", b"Month,Area,Score\n2024-01,A,1\n2024-01,A,2\n2024-01,A,3\n2024-01,A,4\n"
                     b"2024-03,A,0\n2024-03,A,2\n2024-03,A,3\n2024-03,A,10\n"
                     b"2024-02,B,5\n2024-02,B,6\n2024-03,B,7\n2024-03,B,\n")
    review.correct("Date role", ("Month",), "period")
    review.correct("Expected cadence", ("Month",), "month")
    review.correct("Absence", ("Month", "Score"), "zero_activity")
    result = period_distributions(review, "Month", "Score", grouping="Area")
    assert result.periods == ["2024-01", "2024-02", "2024-03"]
    first = result.groups["A"]["2024-01"]
    last = result.groups["A"]["2024-03"]
    assert first.quartiles == (1.75, 2.5, 3.25)
    assert last.quartiles == (1.5, 2.5, 4.75)
    assert "2024-02" not in result.groups["A"]
    assert result.groups["B"]["2024-03"].values == [7]
    assert result.groups["B"]["2024-02"].box is None
    assert period_distributions(review, "Month", "Score", grain="quarter").reason


def test_grain_refreshes_time_overlays_and_grouped_distributions(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import temporal_charts
    import time_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key] = options

    monkeypatch.setattr(time_charts, "st_echarts", capture)
    monkeypatch.setattr(temporal_charts, "st_echarts", capture)
    rows = ["Month,Area,Sales"]
    for month in [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12]:
        rows.extend(f"2024-{month:02d},{area},{sale}" for area, sale in [
            ("A", 1), ("A", 2), ("A", 3), ("A", 4), ("B", 1), ("B", 2),
        ])
    app.sidebar.file_uploader[0].set_value(("flows.csv", "\n".join(rows).encode(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.toggle[0].set_value(True).run()
    for family, scope, prop, value in [
        ("Time", "Month", "Date role", "period"),
        ("Time", "Month", "Expected cadence", "month"),
        ("Time", "Month", "Process", "flow"),
        ("Values and operations", "Sales", "Add across rows", "yes"),
        ("Values and operations", "Sales", "Add across time", "yes"),
    ]:
        next(w for w in app.selectbox if w.label == "Review").select(family).run()
        app.selectbox(key="property").select(f"{scope} · {prop}").run()
        next(w for w in app.selectbox if w.label == prop).select(value)
        app.button[0].click().run()

    next(w for w in app.selectbox if w.label == "Moving average").select(6).run()
    next(w for w in app.checkbox if w.label == "Show low, mean and high").set_value(True).run()
    monthly = next(chart for key, chart in charts.items() if key.startswith("time-chart") and "'month'" in key)
    assert monthly["series"][0]["markLine"]["data"] == [{"name": "Low / Mean / High", "yAxis": 13}]
    monthly_average = monthly["series"][-1]["data"]
    assert [row[1] for row in monthly_average[5:8]] == [13, None, None]

    next(w for w in app.selectbox if w.label == "Period").select("quarter").run()
    moving = next(w for w in app.selectbox if w.label == "Moving average")
    assert moving.options == ["Off", "Trailing 2 quarters"]
    moving.select(2).run()
    next(w for w in app.checkbox if w.label == "Show low, mean and high").set_value(True).run()
    quarterly = next(chart for key, chart in charts.items() if key.startswith("time-chart") and "'quarter'" in key)
    assert quarterly["series"][0]["markLine"]["data"] == [{"name": "Low / Mean / High", "yAxis": 39}]
    assert [row[1] for row in quarterly["series"][-1]["data"]] == [None, 39, None, None]
    assert next(w for w in app.selectbox if w.label == "Distribution period").value == "quarter"

    charts.clear()
    app.sidebar.radio[0].set_value("Variation within measures").run()
    next(w for w in app.main.toggle if w.label == "Compare distributions across periods").set_value(True).run()
    grouped = {key: chart for key, chart in charts.items() if key.startswith("period-distribution")}
    assert len(grouped) == 2
    for chart in grouped.values():
        assert chart["xAxis"]["data"][6] == "2024-07"
        assert chart["yAxis"]["min"] == 1 and chart["yAxis"]["max"] == 4
        assert chart["series"][-1]["data"][6] == ["2024-07", None, 0]
    assert not app.exception
