from pathlib import Path
from types import SimpleNamespace

from metadata_review import analyse


BIKES = Path("data/samples/flat/wow_bike_sharing__free_bike_status.csv")


def test_bike_snapshot_supports_mixed_profiles_without_a_table_lens():
    from profiles import profiles

    review = analyse(BIKES.name, BIKES.read_bytes())
    view = profiles(review, "bike_id")
    assert view.numeric == ["current_range_meters"]
    assert "vehicle_type_id" in view.attributes
    assert "is_disabled" in view.attributes
    assert not view.lens_supported
    assert len(view.complete(["current_range_meters", "vehicle_type_id"])) == 925


def test_bike_upload_exposes_mixed_profiles_but_no_lens(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import profile_charts

    charts = {}
    monkeypatch.setattr(profile_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    app.sidebar.radio[0].set_value("Multiple perspectives and variables").run()
    app.sidebar.file_uploader[0].set_value((BIKES.name, BIKES.read_bytes(), "text/csv")).run()
    next(w for w in app.selectbox if w.label == "Profile grain").select("By bike_id").run()
    chart = next(reversed(charts.values()))
    assert {axis["type"] for axis in chart["parallelAxis"]} == {"value", "category"}
    assert [axis["name"] for axis in chart["parallelAxis"] if axis["type"] == "value"] == ["current_range_meters"]
    assert len(chart["series"][0]["data"]) == 925
    app.sidebar.radio[0].set_value("Variation across space").run()
    assert any("Confirm the coordinate reference system" in text.value for text in app.main.text)
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    assert not any(w.label == "Show table lens" for w in app.toggle)
    assert not app.exception


def test_price_index_remains_a_measure_and_unique_entity_lenses_are_reachable():
    from profiles import lens_available, lens_grains, profiles

    review = analyse("prices.csv", b"Product ID,Price Index,Quantity\nA,1,10\nB,2,20\nC,3,40\n")
    assert profiles(review).lens_supported
    for name in ("Price Index", "Quantity"):
        review.correct("Measurement key", (name,), "Product ID")
        review.correct("Repeated aggregate", (name,), "yes")
    assert not profiles(review).lens_supported
    assert lens_available(review) and lens_grains(review) == ["Product ID"]


def test_entity_profiles_keep_only_scalar_categories_and_supported_calculations():
    from profiles import profiles

    review = analyse("orders.csv", b"Customer ID,Area,Segment,Sales\nA,East,Home,10\n"
                     b"A,West,Home,20\nB,West,Work,30\n")
    view = profiles(review, "Customer ID")
    assert "Area" in view.withheld and "Area" not in view.attributes
    assert view.data["Segment"].tolist() == ["Home", "Work"]
    assert not view.lens_supported
    review.correct("Add across rows", ("Sales",), "yes")
    view = profiles(review, "Customer ID")
    assert view.lens_supported
    assert view.data["Total Sales"].tolist() == [30, 30]


def test_table_lens_sorts_whole_rows_and_preserves_each_scale(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import profile_charts

    charts = {}
    monkeypatch.setattr(profile_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    data = b"Area,Price,Quantity\nWest,2,600\nEast,5,80\nEast,-3,320\nWest,8,20\n"
    app.sidebar.file_uploader[0].set_value(("lens.csv", data, "text/csv")).run()
    next(w for w in app.toggle if w.label == "Show table lens").set_value(True).run()
    next(w for w in app.selectbox if w.label == "Sort all profiles by").select("By Price").run()
    chart = next(iter(charts.values()))
    assert chart["yAxis"][0]["data"] == chart["yAxis"][1]["data"] == ["4", "2", "1", "3"]
    assert chart["series"][0]["data"] == [8, 5, 2, -3]
    assert chart["series"][1]["data"] == [20, 80, 600, 320]
    assert [axis["max"] for axis in chart["xAxis"]] == [8, 600]
    assert not app.exception


def test_parallel_brush_filter_and_clear_are_separate_local_controls(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import profile_charts

    charts = {}
    events = []

    def capture(options, key, **kwargs):
        charts.clear()
        charts[key] = options
        assert "axisareaselected" in kwargs["events"]
        return SimpleNamespace(chart_event=events.pop(0) if events else None)

    monkeypatch.setattr(profile_charts, "st_echarts", capture)
    app.sidebar.radio[0].set_value("Multiple perspectives and variables").run()
    data = b"Area,Price\nWest,2\nEast,5\nEast,3\nWest,8\n"
    app.sidebar.file_uploader[0].set_value(("profiles.csv", data, "text/csv")).run()
    original = next(iter(charts.values()))
    assert [axis["type"] for axis in original["parallelAxis"]] == ["value", "category"]
    assert len(original["series"][0]["data"]) == 4

    events.append({"axis": 0, "intervals": [[2, 3]]})
    app.run()
    assert any("2 of 4 visible profiles highlighted" in x.value for x in app.main.caption)
    next(w for w in app.selectbox if w.label == "Filter profiles").select("By Area").run()
    next(w for w in app.multiselect if w.label == "Keep levels").set_value(["East"]).run()
    key, filtered = next(iter(charts.items()))
    assert filtered["parallelAxis"][0]["profileIntervals"] == [[2, 3]]
    assert filtered["parallelAxis"][0]["max"] == original["parallelAxis"][0]["max"]
    assert filtered["parallelAxis"][1]["data"] == ["East", "West"]
    assert [row["name"] for row in filtered["series"][0]["data"]] == ["2", "3"]
    assert any("1 of 2 visible profiles highlighted" in x.value for x in app.main.caption)

    next(w for w in app.button if w.label == "Clear brush").click().run()
    new_key, cleared = next(iter(charts.items()))
    assert key != new_key
    assert cleared["parallelAxis"][0]["profileIntervals"] == []
    assert len(cleared["series"][0]["data"]) == 2
    next(w for w in app.selectbox if w.label == "Filter profiles").select("All profiles").run()
    assert len(next(iter(charts.values()))["series"][0]["data"]) == 4
    next(w for w in app.selectbox if w.label == "Color profiles by").select("By Area").run()
    groups = next(iter(charts.values()))["series"]
    assert [group["name"] for group in groups] == ["East", "West"]
    assert groups[0]["lineStyle"]["color"] != groups[1]["lineStyle"]["color"]
    next(w for w in app.selectbox if w.label == "Filter profiles").select("By Price").run()
    next(w for w in app.select_slider if w.label == "Keep values in range").set_value((3.0, 5.0)).run()
    groups = next(iter(charts.values()))["series"]
    assert [row["name"] for group in groups for row in group["data"]] == ["2", "3"]
    assert not app.exception
