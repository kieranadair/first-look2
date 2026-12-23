from pathlib import Path

from distributions import distributions
from metadata_review import analyse


MORTGAGES = Path("data/samples/flat/wow_mortgage_rates__mortgage_rates.csv")


def test_ungrouped_rates_keep_each_observation_and_respond_to_review():
    review = analyse(MORTGAGES.name, MORTGAGES.read_bytes())
    assert not review.groupings()
    review.correct("Unit", ("30 yr FRM",), "%")
    views = distributions(review)
    rate = views["30 yr FRM"]
    assert rate.unit == "%"
    assert len(rate.observations) == 523
    assert rate.observations[0].value == 2.65
    assert rate.observations[261].value == 3.91
    assert rate.observations[-1].value == rate.observations[-2].value == 7.08
    assert sum(count for _, count in rate.intervals(10).polygon) == 523
    review.correct("Role", ("30 yr FRM",), "identifier")
    assert list(distributions(review)) == ["15 yr FRM"]


def test_interval_boundaries_zeros_ties_and_missing_values():
    review = analyse("values.csv", b"ID,Value\n01,-2\n02,0\n03,\n04,1\n05,0\n06,2")
    view = distributions(review)["Value"]
    assert [item.row for item in view.observations] == [1, 2, 5, 4, 6]
    assert view.max_bins == 4
    bins = view.intervals(4)
    assert bins.edges == [-2, -1, 0, 1, 2]
    assert bins.counts == [1, 0, 2, 2]
    assert bins.polygon == [(-1.5, 1), (-0.5, 0), (0.5, 2), (1.5, 2)]
    assert view.intervals(2).counts == [1, 4]


def test_whiskers_use_observed_values_and_outliers_remain_in_the_sample():
    review = analyse("values.csv", b"Value\n1\n2\n3\n4\n5\n50")
    view = distributions(review)["Value"]
    assert view.quartiles == (2.25, 3.5, 4.75)
    assert view.box == (1, 2.25, 3.5, 4.75, 5)
    assert view.values == [1, 2, 3, 4, 5, 50]
    assert sum(view.intervals(3).counts) == 6


def test_optional_views_do_not_gate_the_observations():
    review = analyse("sample.csv", b"Flat,Small\n3,1\n3,2\n3,\n3,")
    flat, small = distributions(review).values()
    assert flat.values == [3] * 4
    assert flat.box is None and flat.max_bins == 0
    assert small.box is None and small.intervals(2).counts == [1, 1]


def test_mortgage_page_keeps_detail_and_independent_interval_choices(monkeypatch):
    import distribution_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key] = options["series"]

    monkeypatch.setattr(distribution_charts, "st_echarts", capture)
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value((MORTGAGES.name, MORTGAGES.read_bytes(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation within measures").run()
    assert [h.value for h in app.main.subheader] == ["30 yr FRM", "15 yr FRM"]
    app.main.radio[0].set_value("Frequency polygon").run()
    app.main.slider[0].set_value(8).run()
    app.main.toggle[0].set_value(True).run()
    app.main.checkbox[0].set_value(True).run()
    assert not app.exception
    assert app.main.radio[1].value == "Histogram"
    assert charts["distribution-shape-30 yr FRM"][0]["type"] == "line"
    assert charts["distribution-shape-15 yr FRM"][0]["type"] == "bar"
    strip = charts["distribution-strip-30 yr FRM"]
    assert any(series["type"] == "boxplot" for series in strip)
    assert sum(len(series["data"]) for series in strip if series["type"] == "scatter") == 523
    observations, intervals = [table.value for table in app.main.dataframe]
    assert len(observations) == intervals["Count"].sum() == 523
    assert len(intervals) == 8
    assert observations["Value"].iloc[-1] == 7.08
    app.sidebar.toggle[0].set_value(True).run()
    app.selectbox(key="property").select("15 yr FRM · Role").run()
    app.selectbox[-1].select("identifier")
    app.button[0].click().run()
    assert not app.exception
    assert [h.value for h in app.main.subheader] == ["30 yr FRM"]
    assert app.main.radio[0].value == "Frequency polygon"
    assert app.main.slider[0].value == 8
    next(w for w in app.selectbox if w.label == "Review").select("Values and operations").run()
    app.selectbox(key="property").select("30 yr FRM · Quantity kind").run()
    next(w for w in app.selectbox if w.label == "Quantity kind").select("rate")
    app.button[0].click().run()
    app.sidebar.radio[0].set_value("Variation within categories").run()
    next(w for w in app.main.checkbox if w.label == "Values, denominators and eligibility").set_value(True).run()
    decisions = next(table.value for table in app.main.dataframe if "Reason" in table.value)
    assert decisions.loc[decisions["Calculation"] == "Total 30 yr FRM", "Reason"].tolist() == [
        "A supplied rate cannot be summed"
    ]
    assert not app.exception


def test_hiding_outside_points_is_local_and_reversible():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value(("values.csv", b"Value\n1\n2\n3\n4\n5\n50", "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation within measures").run()
    app.main.toggle[0].set_value(True).run()
    app.main.checkbox[0].set_value(True).run()
    for hidden, visible in [(False, 6), (True, 5), (False, 6)]:
        app.main.toggle[1].set_value(hidden).run()
        assert not app.exception
        assert any(f"{visible} of 6 observations shown" in caption.value for caption in app.main.caption)
        assert list(app.main.dataframe[0].value["Value"]) == [1, 2, 3, 4, 5, 50]
        assert app.main.dataframe[1].value["Count"].sum() == 6


def test_repeated_order_totals_are_not_line_observations():
    review = analyse("orders.csv", b"Total,Cost\n20,10\n20,10\n14,14")
    review.correct("Repeated aggregate", ("Total",), "yes")
    assert list(distributions(review)) == ["Cost"]
    assert distributions(review)["Cost"].values == [10, 10, 14]


def test_no_intervals_when_a_midpoint_cannot_be_represented():
    review = analyse("values.csv", b"Value\n1\n1.0000000000000002")
    view = distributions(review)["Value"]
    assert view.max_bins == 0
    assert len(view.observations) == 2
