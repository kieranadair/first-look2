import pytest

from metadata_review import analyse
from time_comparison import SeriesSpec, compare_time


DATA = b"""Month,Price,Volume,CPI
2024-01,50,,100
2024-02,0,2000,110
2024-03,60,3000,120
2024-04,90,4000,
2024-05,84,5000,140
2024-06,105,6000,150
"""


def reviewed_series():
    review = analyse("monthly.csv", DATA)
    for field in ("Price", "Volume", "CPI"):
        review.correct("Role", (field,), "number")
    for name, scope, value in [
        ("Date role", ("Month",), "period"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month",), "snapshot"),
        ("Quantity kind", ("Price",), "amount"),
        ("Quantity kind", ("Volume",), "amount"),
        ("Unit", ("Price",), "USD"),
        ("Unit", ("Volume",), "Items"),
    ]:
        review.correct(name, scope, value)
    return review


def test_index_uses_a_common_positive_baseline_and_preserves_actual_values():
    review = reviewed_series()
    specs = {"Price": SeriesSpec("Price"), "Volume": SeriesSpec("Volume")}
    comparison = compare_time(review, "Month", specs)
    assert not comparison.shared_scale
    assert [view.unit for view in comparison.series.values()] == ["USD", "Items"]
    assert [date[:7] for date in comparison.baselines] == ["2024-03", "2024-04", "2024-05", "2024-06"]
    assert not comparison.indexed("2024-02-01T00:00:00")
    indexed = comparison.indexed(comparison.baselines[0])
    assert [p.value for p in indexed["Price"].points[:4]] == [50 / 60 * 100, 0, 100, 150]
    assert [p.value for p in indexed["Volume"].points[:4]] == [None, 2000 / 3000 * 100, 100, 4000 / 3000 * 100]
    assert [p.value for p in comparison.series["Price"].points[:4]] == [50, 0, 60, 90]


def test_calendar_shift_preserves_source_periods_and_unshifted_values():
    view = compare_time(reviewed_series(), "Month", {"Price": SeriesSpec("Price"), "Volume": SeriesSpec("Volume")})
    assert not view.shifted("Price", "Volume", 5)
    shifted = view.shifted("Price", "Volume", -1)
    assert [point.value for point in shifted["Volume"].points] == [2000, 3000, 4000, 5000, 6000]
    first = shifted["Volume"].points[0]
    assert first.date[:7] == "2024-01" and first.source_date[:7] == "2024-02"
    assert view.series["Volume"].points[0].value is None


def test_snapshot_shifts_match_periods_and_require_compatible_processes():
    source = DATA
    for month in range(1, 7):
        token = f"2024-{month:02d}".encode()
        source = source.replace(token, token + b"-15")
    review = analyse("snapshots.csv", source)
    for name, scope, value in [
        ("Date role", ("Month",), "observation"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month",), "snapshot"),
    ]:
        review.correct(name, scope, value)
    specs = {"Price": SeriesSpec("Price"), "Volume": SeriesSpec("Volume")}
    view = compare_time(review, "Month", specs)
    first = view.shifted("Price", "Volume", -1)["Volume"].points[0]
    assert first.date[:10] == "2024-01-01"
    assert first.source_date == "2024-02-15T00:00:00"
    review.correct("Process", ("Month", "Volume"), "flow")
    mixed = compare_time(review, "Month", specs)
    assert not mixed.shifts("Price", "Volume")
    assert all(series.mode == "line" for series in mixed.series.values())


def test_nominal_and_constant_price_series_keep_independent_absolute_scales():
    review = reviewed_series()
    review.correct("Unit", ("Volume",), "USD")
    review.correct("Price basis", ("Price",), "nominal")
    review.correct("Price basis", ("Volume",), "constant")
    view = compare_time(review, "Month", {"Price": SeriesSpec("Price"), "Volume": SeriesSpec("Volume")})
    assert not view.shared_scale


def test_adjustment_uses_reviewed_price_basis_and_leaves_missing_index_periods_blank():
    from time_comparison import inflation_adjustment

    review = reviewed_series()
    spec = SeriesSpec("Price")
    price = compare_time(review, "Month", {"Price": spec}).series["Price"]
    assert not inflation_adjustment(review, "Month", spec, price).baselines
    review.correct("Price basis", ("Price",), "nominal")
    review.correct("Price index", ("Month", "Price"), "CPI")
    review.correct("Price index source and geography", ("Month", "Price"), "Example CPI · United States")
    adjustment = inflation_adjustment(review, "Month", spec, price)
    assert [period[:7] for period in adjustment.baselines] == ["2024-01", "2024-02", "2024-03", "2024-05", "2024-06"]
    adjusted = adjustment.adjusted(adjustment.baselines[0])
    assert adjusted.points[2].value == 50
    assert adjusted.points[3].value is None and adjusted.points[3].status == "Price index unavailable"
    assert adjusted.points[4].value == 60
    assert price.points[3].value == 90


def test_adjustment_uses_the_selected_items_price_index():
    from time_comparison import inflation_adjustment

    data = b"""Month,Area,Price,CPI
2024-01,A,50,100
2024-02,A,60,
2024-03,A,70,140
2024-01,B,150,200
2024-02,B,160,210
2024-03,B,170,230
"""
    review = analyse("regional-prices.csv", data)
    for name, scope, value in [
        ("Date role", ("Month",), "period"),
        ("Expected cadence", ("Month",), "month"),
        ("Process", ("Month",), "snapshot"),
        ("Quantity kind", ("Price",), "amount"),
        ("Unit", ("Price",), "USD"),
        ("Price basis", ("Price",), "nominal"),
        ("Price index", ("Month", "Price"), "CPI"),
        ("Price index source and geography", ("Month", "Price"), "Regional CPI by Area"),
    ]:
        review.correct(name, scope, value)
    spec = SeriesSpec("Price", "A")
    series = compare_time(review, "Month", {"A": spec}, grouping="Area").series["A"]
    adjustment = inflation_adjustment(review, "Month", spec, series, grouping="Area")
    assert [period[:7] for period in adjustment.baselines] == ["2024-01", "2024-03"]
    assert [point.value for point in adjustment.adjusted(adjustment.baselines[0]).points] == [50, None, 50]


def test_comparison_controls_keep_actuals_available_and_only_offer_supported_transforms(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import time_comparison_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key.split("-", 1)[0]] = options

    monkeypatch.setattr(time_comparison_charts, "st_echarts", capture)
    app.sidebar.file_uploader[0].set_value(("series.csv", DATA, "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.toggle[0].set_value(True).run()

    def correct(family, scope, name, value):
        next(w for w in app.selectbox if w.label == "Review").select(family).run()
        app.selectbox(key="property").select(f"{scope} · {name}").run()
        fields = app.selectbox if any(w.label == name for w in app.selectbox) else app.text_input
        next(w for w in fields if w.label == name).set_value(value)
        app.button[0].click().run()

    for name, value in [("Date role", "period"), ("Expected cadence", "month"), ("Process", "snapshot")]:
        correct("Time", "Month", name, value)
    for field, unit in [("Price", "USD"), ("Volume", "Items")]:
        correct("Values and operations", field, "Quantity kind", "amount")
        correct("Values and operations", field, "Unit", unit)
    next(w for w in app.main.toggle if w.label == "Compare multiple time series").set_value(True).run()
    actual = charts["compare"]
    assert len(actual["yAxis"]) == 2
    assert actual["xAxis"][0]["min"] == actual["xAxis"][1]["min"]
    extra = next(w for w in app.selectbox if w.label == "Additional comparison")
    assert extra.options == ["None", "Index to 100", "Lead or lag"]
    extra.select("Index to 100").run()
    assert next(w for w in app.selectbox if w.label == "Baseline date").options == [
        "2024-03-01", "2024-04-01", "2024-05-01", "2024-06-01",
    ]
    assert charts["indexed"]["series"][1]["data"][2][1] == 100
    next(w for w in app.selectbox if w.label == "Additional comparison").select("Lead or lag").run()
    assert charts["shifted"]["series"][1]["data"][0][0][:7] != charts["shifted"]["series"][1]["data"][0][3][:7]
    assert charts["compare"]["series"][0]["data"][3][1] == 90

    correct("Values and operations", "Price", "Price basis", "nominal")
    correct("Time", "Month × Price", "Price index", "CPI")
    correct("Time", "Month × Price", "Price index source and geography", "Example CPI · United States")
    next(w for w in app.selectbox if w.label == "Additional comparison").select("Constant prices").run()
    assert charts["real"]["series"][0]["data"][3][1] == 90
    assert charts["real"]["series"][1]["data"][3][1] is None
    assert not app.exception


def test_time_shares_keep_one_period_whole_when_some_items_are_hidden(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import time_comparison_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key.split("-", 1)[0]] = options

    monkeypatch.setattr(time_comparison_charts, "st_echarts", capture)
    data = b"Month,Area,Value\n2024-01,A,10\n2024-01,B,20\n2024-01,C,30\n2024-02,A,5\n2024-02,B,6\n"
    app.sidebar.file_uploader[0].set_value(("series.csv", data, "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation through time").run()
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Time").run()
    for name, value in [("Date role", "period"), ("Expected cadence", "month"), ("Process", "event")]:
        app.selectbox(key="property").select(f"Month · {name}").run()
        next(w for w in app.selectbox if w.label == name).select(value)
        app.button[0].click().run()
    next(w for w in app.main.toggle if w.label == "Compare multiple time series").set_value(True).run()
    next(w for w in app.radio if w.label == "Compare").set_value("Items").run()
    next(w for w in app.selectbox if w.label == "Comparison measure").select("Row count").run()
    next(w for w in app.selectbox if w.label == "Additional comparison").select("Share of period whole").run()
    assert [series["name"] for series in charts["shares"]["series"]] == ["A", "B"]
    assert [row[1] for row in charts["shares"]["series"][0]["data"]] == pytest.approx([100 / 3, 50])
    next(w for w in app.checkbox if w.label == "Inspect period wholes").set_value(True).run()
    assert app.main.dataframe[-1].value["Whole"].tolist() == [3, 2]
    next(w for w in app.multiselect if w.label == "Items to compare").set_value(["A"]).run()
    assert next(w for w in app.selectbox if w.label == "Additional comparison").value == "Share of period whole"
    assert app.main.dataframe[-1].value["Whole"].tolist() == [3, 2]
    assert [series["name"] for series in charts["shares"]["series"]] == ["A"]
    assert not app.exception
