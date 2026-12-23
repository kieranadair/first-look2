from metadata_review import analyse


def test_relationship_requires_a_shared_grain_and_checks_entity_values():
    from relationships import relationship

    review = analyse("orders.csv", b"Order ID,Amount,Cost\nA,10,3\nA,10,3\nB,20,5\nC,30,8\n")
    assert len(relationship(review, "Amount", "Cost").points) == 4
    review.correct("Repeated aggregate", ("Amount",), "yes")
    assert "grain" in relationship(review, "Amount", "Cost").reason.lower()
    review.correct("Measurement key", ("Amount",), "Order ID")
    assert "same" in relationship(review, "Amount", "Cost").reason.lower()
    review.correct("Measurement key", ("Cost",), "Order ID")
    view = relationship(review, "Amount", "Cost")
    assert view.key == "Order ID"
    assert [(point.identity, point.x, point.y) for point in view.points] == [
        ("A", 10, 3), ("B", 20, 5), ("C", 30, 8),
    ]
    conflicting = analyse("orders.csv", b"Order ID,Amount,Cost\nA,10,3\nA,12,4\nB,20,5\nC,30,8\n")
    for name in ("Amount", "Cost"):
        conflicting.correct("Measurement key", (name,), "Order ID")
    assert "conflicting" in relationship(conflicting, "Amount", "Cost").reason


def test_fit_options_are_independent_of_the_paired_population():
    from relationships import linear_fit, local_smooth, relationship, transform

    review = analyse("points.csv", b"Amount,Cost\n-1,3\n1,10\n2,7\n")
    points = relationship(review, "Amount", "Cost").points
    assert len(points) == 3
    assert not transform(points, "Log10", "Original")
    assert linear_fit(points).line
    assert not linear_fit(points).influence
    assert not local_smooth(points, 0.5)
    assert linear_fit(points[:2]).reason
    assert len(transform(points, "Original", "Square root")) == 3


def test_derived_entity_pairs_use_one_grain_and_require_complete_inputs():
    from relationships import entity_calculations, entity_relationship

    review = analyse("orders.csv", b"Customer ID,Order ID,Sales\nA,O1,10\nA,O1,5\nA,O2,7\n"
                     b"B,O3,40\nC,O4,\nC,O5,15\n")
    review.correct("Add across rows", ("Sales",), "yes")
    calculations = entity_calculations(review, "Customer ID")
    view = entity_relationship(review, "Customer ID", calculations["Total Sales"], calculations["Distinct Order"])
    assert view.population == 3
    assert [(point.identity, point.x, point.y) for point in view.points] == [("A", 22, 2), ("B", 40, 1)]
    review.correct("Repeated aggregate", ("Sales",), "yes")
    assert "Total Sales" not in entity_calculations(review, "Customer ID")


def test_a_single_reviewed_entity_keeps_its_paired_point():
    from relationships import relationship

    review = analyse("readings.csv", b"Patient ID,Amount,Cost\nA,10,3\nA,10,3\n")
    review.correct("Role", ("Patient ID",), "identifier")
    for name in ("Amount", "Cost"):
        review.correct("Measurement key", (name,), "Patient ID")
    assert len(relationship(review, "Amount", "Cost").points) == 1


def test_cook_distance_and_smoother_preserve_the_fit_population():
    from relationships import PairedPoint, linear_fit, local_smooth

    points = [PairedPoint(i, i, 2 * i + 1) for i in range(1, 10)]
    points.append(PairedPoint(10, 10, 60))
    fitted = linear_fit(points)
    assert max(fitted.influence, key=fitted.influence.__getitem__) == 10
    assert linear_fit(points[:-1]).line == [(1, 3), (9, 19)]
    assert fitted.line[-1] != (10, 21)
    smooth = local_smooth(points, 0.5)
    assert smooth[0][0] == 1 and smooth[-1][0] == 10
    assert len(points) == 10


def test_quantitative_section_preserves_points_when_fits_are_withheld(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import relationship_charts

    charts = {}
    monkeypatch.setattr(relationship_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    data = b"Area,Amount,Cost,Units\nEast,-1,6,10\nEast,-1,8,20\nWest,-1,10,30\nWest,-1,12,40\n"
    app.sidebar.file_uploader[0].set_value(("pairs.csv", data, "text/csv")).run()
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    assert next(w for w in app.selectbox if w.label == "Horizontal scale").options == ["Original"]
    assert any("Log10 requires positive values" in value.value for value in app.main.caption)
    assert any("finite variation" in value.value for value in app.main.caption)
    assert any("Influence comparison requires" in value.value for value in app.main.caption)
    assert not any(w.label == "Show linear fit" for w in app.checkbox)
    scatter = next(iter(charts.values()))
    assert len(scatter["series"][0]["data"]) == 4
    next(w for w in app.selectbox if w.label == "Group panels by").select("By Area").run()
    panels = [plot for key, plot in charts.items() if key.startswith("relationship-group")]
    assert len(panels) == 2
    assert all(plot["yAxis"] == panels[0]["yAxis"] for plot in panels)
    assert sum(len(plot["series"][0]["data"]) for plot in panels) == 4
    next(w for w in app.checkbox if w.label == "Inspect original paired values").set_value(True).run()
    table = app.main.dataframe[0].value
    assert table["Amount"].tolist() == ["-1", "-1", "-1", "-1"]
    assert table.index.tolist() == [1, 2, 3, 4]
    assert not app.exception


def test_influence_and_smooth_controls_keep_both_fits_and_all_points(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import relationship_charts

    charts = {}
    monkeypatch.setattr(relationship_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    data = "Amount,Cost\n" + "".join(f"{i},{2 * i + 1}\n" for i in range(1, 10)) + "10,60\n"
    app.sidebar.file_uploader[0].set_value(("influence.csv", data.encode(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    next(w for w in app.checkbox if w.label == "Compare influence").set_value(True).run()
    next(w for w in app.multiselect if w.label == "Omit from second fit").set_value([10]).run()
    next(w for w in app.checkbox if w.label == "Show local smooth").set_value(True).run()
    series = next(iter(charts.values()))["series"]
    assert len(series[0]["data"]) + len(series[1]["data"]) == 10
    assert series[1]["data"] == [[10, 60, "10"]]
    assert [line["name"] for line in series[2:]] == [
        "Least squares · all pairs", "Fit with selected observations omitted", "Local linear · tricube weights",
    ]
    assert series[3]["data"] == [(1, 3), (9, 19)]
    assert not app.exception


def test_entity_calculations_follow_metadata_review_in_the_app(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import relationship_charts

    charts = {}
    monkeypatch.setattr(relationship_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    data = b"Customer ID,Order ID,Sales\nA,O1,10\nA,O1,5\nA,O2,7\nB,O3,40\nC,O4,\nC,O5,15\n"
    app.sidebar.file_uploader[0].set_value(("entity.csv", data, "text/csv")).run()
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    next(w for w in app.selectbox if w.label == "Point grain").select("By Customer ID").run()
    assert "Total Sales" not in next(w for w in app.selectbox if w.label == "Horizontal measure").options
    app.sidebar.toggle[0].set_value(True).run()
    next(w for w in app.selectbox if w.label == "Review").select("Values and operations").run()
    app.selectbox(key="property").select("Sales · Add across rows").run()
    next(w for w in app.selectbox if w.label == "Add across rows").select("yes")
    app.button[0].click().run()
    assert next(w for w in app.selectbox if w.label == "Point grain").value == "By Customer ID"
    next(w for w in app.selectbox if w.label == "Horizontal measure").select("Total Sales").run()
    charts.clear()
    next(w for w in app.selectbox if w.label == "Vertical measure").select("Distinct Order").run()
    series = next(iter(charts.values()))["series"][0]
    assert series["data"] == [[22, 2, "A"], [40, 1, "B"]]
    assert not app.exception
