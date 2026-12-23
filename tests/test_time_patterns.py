from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from metadata_review import analyse
from time_patterns import calendar_heatmap, pattern_series


HOSPITAL = Path("data/samples/flat/rwfd_hospital_er.csv")
CALL_CENTER = Path("data/samples/flat/rwfd_call_center.csv")


def reviewed_events(path, date):
    review = analyse(path.name, path.read_bytes())
    review.correct("Date role", (date,), "event")
    review.correct("Process", (date,), "event")
    review.correct("Expected cadence", (date,), "hour")
    return review


def test_hospital_recorded_clock_preserves_counts_gaps_and_exposure_edges():
    review = reviewed_events(HOSPITAL, "date")
    series = pattern_series(review, "date")
    assert series.grain == "hour"
    heatmap = calendar_heatmap(series)
    assert heatmap.columns[0] == "2019-04-01"
    assert heatmap.cell("2019-04-01", 1).value == 2
    assert heatmap.cell("2019-04-01", 22).value == 3
    assert sum(point.value or 0 for point in series.points) == 9216
    assert heatmap.cell("2019-04-01", 3).value is None
    assert heatmap.cell("2019-04-01", 0).status == "Outside observed span"
    review.correct("Absence", ("date",), "zero_activity")
    heatmap = calendar_heatmap(pattern_series(review, "date"))
    assert heatmap.cell("2019-04-01", 3).value == 0
    assert heatmap.cell("2019-04-01", 3).status == "Zero activity"
    assert heatmap.cell("2019-04-01", 0).value is None


def test_call_center_date_only_does_not_produce_hourly_cells():
    review = reviewed_events(CALL_CENTER, "call_timestamp")
    review.correct("Precision", ("call_timestamp",), "hour")
    view = pattern_series(review, "call_timestamp")
    assert "recorded date precision" in view.reason
    assert not calendar_heatmap(view).columns


def test_weekday_progression_keeps_gaps_and_recomputes_the_mean_for_confirmed_zeros():
    from time_patterns import recurring_cycles

    data = b"""Date,Area,Sales
2024-01-01,A,4
2024-01-02,A,3
2024-01-08,B,8
2024-01-09,A,5
2024-01-09,B,6
2024-01-15,A,12
2024-01-15,B,10
"""
    review = analyse("daily.csv", data)
    for name, scope, value in [
        ("Date role", ("Date",), "event"),
        ("Expected cadence", ("Date",), "day"),
        ("Process", ("Date", "Sales"), "flow"),
        ("Add across rows", ("Sales",), "yes"),
    ]:
        review.correct(name, scope, value)
    cycles = recurring_cycles(pattern_series(review, "Date", "Area", "A", "Sales"))
    assert "Hour of day" not in cycles
    monday = cycles["Day of week"][0]
    assert monday.label == "Monday"
    assert [point.value for point in monday.points] == [4, None, 12]
    assert monday.average == 8
    assert monday.count == 2
    review.correct_item_absence(("Date", "Area", "Sales"), "A", "zero_activity")
    groups = recurring_cycles(pattern_series(review, "Date", "Area", "A", "Sales"))
    assert groups["Day of week"][0].average == 16 / 3
    groups_b = recurring_cycles(pattern_series(review, "Date", "Area", "B", "Sales"))
    assert [point.value for point in groups_b["Day of week"][0].points] == [None, 8, 10]


def test_hospital_hourly_heatmap_is_reachable_in_the_app(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import time_pattern_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key.split("-", 1)[0]] = options

    monkeypatch.setattr(time_pattern_charts, "st_echarts", capture)
    app.sidebar.file_uploader[0].set_value((HOSPITAL.name, HOSPITAL.read_bytes(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    next(w for w in app.selectbox if w.label == "Measure").select("Row count").run()
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    for name, value in [("Date role", "event"), ("Expected cadence", "hour"), ("Process", "event")]:
        app.selectbox(key="property").select(f"date · {name}").run()
        next(w for w in app.selectbox if w.label == name).select(value)
        app.button[0].click().run()
    next(w for w in app.main.toggle if w.label == "Explore cycles and dense periods").set_value(True).run()
    assert next(w for w in app.selectbox if w.label == "Pattern period").value == "hour"
    next(w for w in app.radio if w.label == "Time pattern").set_value("Calendar heatmap").run()
    observed, gaps, outside = [row["data"] for row in charts["heatmap"]["series"]]
    assert ["2019-04-01", "01:00", 2, "Observed"] in observed
    assert ["2019-04-01", "03:00", 0, "Absent from table"] in gaps
    assert ["2019-04-01", "00:00", 0, "Outside observed span"] in outside
    app.selectbox(key="property").select("date · Absence").run()
    next(w for w in app.selectbox if w.label == "Absence").select("zero_activity")
    app.button[0].click().run()
    observed, _, outside = [row["data"] for row in charts["heatmap"]["series"]]
    assert ["2019-04-01", "03:00", 0, "Zero activity"] in observed
    assert ["2019-04-01", "00:00", 0, "Outside observed span"] in outside
    assert not app.exception


def test_time_pattern_controls_show_seasonality_calendar_cells_and_folded_bands(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import time_pattern_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key.split("-", 1)[0]] = options

    monkeypatch.setattr(time_pattern_charts, "st_echarts", capture)
    first = date(2024, 1, 20)
    rows = ["Date,Sales"]
    for index in range(32):
        if index != 21:
            rows.append(f"{first + timedelta(days=index)},{index}")
    app.sidebar.file_uploader[0].set_value(("daily.csv", "\n".join(rows).encode(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    for name, value in [("Date role", "event"), ("Expected cadence", "day"), ("Process", "flow")]:
        app.selectbox(key="property").select(f"Date · {name}").run()
        next(w for w in app.selectbox if w.label == name).select(value)
        app.button[0].click().run()
    next(w for w in app.main.toggle if w.label == "Explore cycles and dense periods").set_value(True).run()
    assert next(w for w in app.selectbox if w.label == "Recurring position").options == ["Day of week", "Day of month"]
    next(w for w in app.selectbox if w.label == "Start cycle at").select("Sunday").run()
    assert charts["average"]["xAxis"]["data"][0] == "Sunday"
    assert charts["average"]["series"][0]["data"][0] == ["Sunday", 15, 5]
    progression = charts["cycle"]["series"][1]
    assert not progression["connectNulls"]
    assert [row[1] for row in charts["cycle"]["series"][0]["data"][:3]] == [15, 15, None]
    assert any(row[1] is None and row[2].startswith("2024-02-10") for row in progression["data"])

    next(w for w in app.radio if w.label == "Time pattern").set_value("Calendar heatmap").run()
    assert charts["heatmap"]["xAxis"]["data"] == ["2024-01", "2024-02"]
    observed, gaps, outside = [series["data"] for series in charts["heatmap"]["series"]]
    assert ["2024-01", "20", 0, "Observed"] in observed
    assert ["2024-02", "10", 0, "Absent from table"] in gaps
    assert ["2024-02", "31", 0, "No such calendar day"] in outside

    next(w for w in app.radio if w.label == "Time pattern").set_value("Horizon chart").run()
    bands = charts["horizon"]["series"]
    assert len(bands) == 6
    assert all(series["data"][21][1] is None and series["type"] == "bar" for series in bands)
    assert bands[0]["data"][-1][1] == pytest.approx(charts["horizon"]["yAxis"][0]["max"])
    assert bands[-1]["data"][0][1] > 0
    assert bands[0]["itemStyle"]["color"] != bands[3]["itemStyle"]["color"]
    assert not app.exception


def test_mostly_unobserved_or_unresolved_spans_do_not_offer_dense_views():
    from time_patterns import horizon_profile
    from time_series import TimePoint, TimeSeries

    points = []
    first = datetime(2024, 1, 1)
    for hour in range(480):
        timestamp = (first + timedelta(hours=hour)).isoformat()
        observed = hour < 12 or hour >= 468
        points.append(TimePoint(timestamp, hour % 5 if observed else None,
                                "Observed" if observed else "Absent", timestamp))
    series = TimeSeries("line", "", points, grain="hour")
    assert not calendar_heatmap(series).columns
    assert horizon_profile(series) is None
