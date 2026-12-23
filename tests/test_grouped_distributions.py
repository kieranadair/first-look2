from distributions import distributions, grouped_distributions
from metadata_review import analyse


SAMPLE = b"Group,Score\nA,0\nA,10\nB,0\nB,10\nB,20\nB,30\nC,2\nC,2\nD,5\nE,\n,100"


def test_unequal_groups_compare_matching_positions_on_the_same_measure():
    review = analyse("scores.csv", SAMPLE)
    view = grouped_distributions(review, distributions(review)["Score"])["Group"]
    assert list(view.groups) == ["A", "B", "C", "D"]
    assert view.pair_groups == ["A", "B", "C"]
    assert view.ranked_points("A") == [(25, 0, 1), (75, 10, 2)]
    assert view.ranked_points("B") == [(12.5, 0, 3), (37.5, 10, 4), (62.5, 20, 5), (87.5, 30, 6)]
    matched = {p: (a, b) for p, a, b in view.matched_percentiles("A", "B")}
    assert matched[0] == (0, 0)
    assert matched[25] == (2.5, 7.5)
    assert matched[50] == (5, 15)
    assert matched[100] == (10, 30)
    intervals, percentages = view.frequencies(2)
    assert intervals.edges == [0, 15, 30]
    assert percentages["A"] == [100, 0]
    assert percentages["B"] == [50, 50]
    assert sum(percentages["D"]) == 100


def test_withdrawing_group_role_keeps_the_single_distribution():
    review = analyse("scores.csv", SAMPLE)
    review.correct("Role", ("Group",), "identifier")
    measures = distributions(review)
    assert not grouped_distributions(review, measures["Score"])
    assert measures["Score"].values[-1] == 100


def test_group_views_and_pairs_follow_metadata_review(monkeypatch):
    import distribution_charts

    from streamlit.testing.v1 import AppTest

    charts = {}

    def capture(options, key, **kwargs):
        charts[key] = options

    monkeypatch.setattr(distribution_charts, "st_echarts", capture)
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value(("scores.csv", SAMPLE, "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation within measures").run()
    chooser = next(widget for widget in app.main.selectbox if widget.label == "Compare by")
    chooser.select("Group").run()
    assert app.main.radio[0].options == [
        "Detailed quantiles", "Frequency polygons", "Grouped boxes", "Matching percentiles",
    ]
    app.main.radio[0].set_value("Frequency polygons").run()
    assert not app.exception
    app.main.radio[0].set_value("Grouped boxes").run()
    assert not app.exception
    app.main.radio[0].set_value("Matching percentiles").run()
    first, second = app.main.selectbox[1:]
    assert first.options == ["A", "B", "C"]
    assert second.options == ["B", "C"]
    first.select("B").run()
    assert app.main.selectbox[2].options == ["A", "C"]
    app.main.selectbox[1].select("C").run()
    assert app.main.selectbox[2].options == ["A", "B"]
    app.main.selectbox[1].select("A").run()
    app.main.selectbox[2].select("B").run()
    app.main.checkbox[0].set_value(True).run()
    table = app.main.dataframe[0].value.set_index("Percentile")
    assert table.loc[50].tolist() == [5, 15, 10]
    qq = charts["distribution-group-qq-Score"]
    assert qq["xAxis"] == qq["yAxis"]
    assert [5, 15, 50] in qq["series"][1]["data"]
    assert [50, 10] in charts["distribution-group-difference-Score"]["series"][0]["data"]
    strips = charts["distribution-group-strips-Score"]["series"][0]["data"]
    assert [[5, 0, 50], [15, 1, 50]] in [strips[i:i + 2] for i in range(0, len(strips), 3)]

    app.sidebar.toggle[0].set_value(True).run()
    app.selectbox(key="property").select("Group · Role").run()
    next(widget for widget in app.selectbox if widget.label == "Role").select("identifier")
    app.button[0].click().run()
    assert not app.exception
    assert not any(widget.label == "Compare by" for widget in app.main.selectbox)
    assert [heading.value for heading in app.main.subheader] == ["Score"]
    assert app.main.radio[0].options == ["Histogram", "Frequency polygon"]



def test_relative_shape_and_quantile_differences_preserve_comparison_direction():
    review = analyse("scores.csv", b"Group,Score\nA,0\nA,10\nB,0\nB,10\nB,0\nB,10\nC,-10\nC,1000")
    view = grouped_distributions(review, distributions(review)["Score"])["Group"]
    _, frequencies = view.frequencies(view.pooled.default_bins)
    assert frequencies["A"] == frequencies["B"]
    assert sum(frequencies["B"]) == 100
    across = view.matched_percentiles("A", "C")
    reverse = view.matched_percentiles("C", "A")
    assert across[0].difference == -10
    assert across[-1].difference == 990
    for point, swapped in zip(across, reverse, strict=True):
        assert (point.percentile, point.first, point.second, point.difference) == (
            swapped.percentile, swapped.second, swapped.first, -swapped.difference,
        )
