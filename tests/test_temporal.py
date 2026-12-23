from pathlib import Path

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


def test_weekly_mortgage_rate_observations_support_monthly_distributions():
    path = Path("data/samples/flat/wow_mortgage_rates__mortgage_rates.csv")
    review = analyse(path.name, path.read_bytes())
    review.correct("Date role", ("Date",), "observation")
    review.correct("Expected cadence", ("Date",), "week")
    view = period_distributions(review, "Date", "30 yr FRM")
    assert view.grains == ("month", "quarter", "year")
    assert len(view.groups["Whole table"]["2013-01"].observations) == 5


def test_irregular_event_dates_can_form_distributions_and_partial_samples_are_retained():
    review = analyse("events.csv", b"Date,Value\n2024-03-04,1\n2024-03-04,2\n"
                     b"2024-03-28,3\n2024-03-28,4\n2024-04-10,5\n2024-06-12,6\n"
                     b"2024-06-12,7\n2024-06-12,8\n")
    review.correct("Date role", ("Date",), "event")
    review.correct("Expected cadence", ("Date",), "irregular")
    monthly = period_distributions(review, "Date", "Value", grain="month")
    assert monthly.groups["Whole table"]["2024-03"].quartiles[1] == 2.5
    assert moving_window_limit(time_series(review, "Date", field="Value")) == 0
    review.correct("Expected cadence", ("Date",), "month")
    quarterly = period_distributions(review, "Date", "Value", grain="quarter")
    assert quarterly.partial == {"2024Q1"}
    assert len(quarterly.groups["Whole table"]["2024Q1"].values) == 4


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
    months = [f"2024-{month:02d}" for month in [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12]] + ["2025-01"]
    for month in months:
        rows.extend(f"{month},{area},{sale}" for area, sale in [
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
    assert [row[1] for row in quarterly["series"][-1]["data"]] == [None, 39, None, None, None]
    assert next(w for w in app.selectbox if w.label == "Distribution period").value == "quarter"
    quarter_boxes = next(chart for key, chart in charts.items()
                         if key.startswith("period-distribution") and "'quarter'" in key)
    assert quarter_boxes["series"][0]["data"][-1][0] == "2025Q1"
    assert quarter_boxes["series"][-1]["data"][-1] == ["2025Q1", None, 6]

    charts.clear()
    app.sidebar.radio[0].set_value("Variation within measures").run()
    next(w for w in app.main.toggle if w.label == "Compare distributions across periods").set_value(True).run()
    grouped = {key: chart for key, chart in charts.items() if key.startswith("period-distribution")}
    assert len(grouped) == 2
    area_a = next(chart for key, chart in grouped.items() if "'A'" in key)
    assert area_a["series"][0]["data"][0] == ["2024-01", 1, 1.75, 2.5, 3.25, 4, 4]
    assert area_a["series"][-1]["data"][:2] == [["2024-01", 2.5, 4], ["2024-02", 2.5, 4]]
    assert area_a["series"][-1]["connectNulls"] is False
    for chart in grouped.values():
        assert chart["xAxis"]["data"][6] == "2024-07"
        assert chart["yAxis"]["min"] == 1 and chart["yAxis"]["max"] == 4
        assert chart["series"][-1]["data"][6] == ["2024-07", None, 0]
    assert [heading.value for heading in app.main.subheader] == ["Sales"]
    charts.clear()
    next(w for w in app.select_slider if w.label == "Periods shown").set_value(("2024-06", "2024-08")).run()
    assert len(charts) == 2
    assert all(chart["xAxis"]["data"] == ["2024-06", "2024-07", "2024-08"] for chart in charts.values())
    assert not app.exception
