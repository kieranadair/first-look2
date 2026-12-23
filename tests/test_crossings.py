from ast import literal_eval
from pathlib import Path

from metadata_review import analyse


SUPERSTORE = Path("data/samples/flat/tableau_superstore__orders.csv")


def test_superstore_crossing_keeps_all_three_dimensions_and_their_populations():
    from crossings import crossing

    review = analyse(SUPERSTORE.name, SUPERSTORE.read_bytes())
    view = crossing(review, "Category", "Segment", "Region")
    rows = view.calculations.available["Rows"].values
    assert len(view.cells) == 36
    assert len(view.panels) == 12
    assert sum(value for value in rows.values() if value is not None) == 9994
    assert rows[view.cells["Furniture", "Consumer", "West"]] == 375
    assert rows[view.cells["Technology", "Home Office", "Central"]] == 83


def test_crossing_distinguishes_absent_cells_hierarchy_and_missing_values():
    from crossings import crossing

    data = b"""Area,Segment,Region,Sales
A1,Consumer,East,10
A1,Small,East,
A2,Consumer,East,12
A2,Consumer,East,5
B1,Consumer,West,4
B1,Small,West,3
"""
    review = analyse("areas.csv", data)
    review.correct("Parent", ("Area",), "Region")
    review.correct("Add across rows", ("Sales",), "yes")
    view = crossing(review, "Area", "Segment", "Region")
    sales = view.calculations.available["Total Sales"]
    assert view.value(("A2", "Consumer", "East"), sales) == 17
    assert view.status(("A2", "Small", "East")) == "Absent"
    assert view.status(("B1", "Consumer", "East")) == "Outside reviewed hierarchy"
    assert view.status(("A1", "Small", "East")) == "Observed"
    assert view.value(("A1", "Small", "East"), sales) is None
    assert "hierarchy" in crossing(review, "Area", "Region").reason
    review.correct("Add across rows", ("Sales", "Segment"), "no")
    assert "Total Sales" in crossing(review, "Area", "Segment", "Region").calculations.failed


def test_crossing_accepts_a_unique_measurement_key_and_keeps_blank_labels_distinct():
    from crossings import crossing

    data = b"""Line ID,Area,Segment,Region,Sales
A,North,Consumer,(empty cell),10
B,North,Consumer,(empty cell),30
C,North,Small,,25
D,South,Small,West,40
E,South,Consumer,West,50
"""
    review = analyse("lines.csv", data)
    review.correct("Measurement key", ("Sales",), "Line ID")
    review.correct("Add across rows", ("Sales",), "yes")
    review.correct("Mean", ("Sales",), "yes")
    view = crossing(review, "Area", "Segment", "Region")
    cell = ("North", "Consumer", "(empty cell)")
    assert view.value(cell, view.calculations.available["Total Sales"]) == 40
    assert view.value(cell, view.calculations.available["Mean Sales"]) == 20
    assert view.labels["Region"]["(empty cell)"] == "(empty cell)"
    assert view.labels["Region"][""] == "(empty cell)*"


def test_superstore_context_selection_is_local_and_keeps_common_scales(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=90).run()
    import crossing_charts
    import relationship_charts

    charts = {}

    def capture(options, key, **kwargs):
        charts[key] = options

    monkeypatch.setattr(crossing_charts, "st_echarts", capture)
    monkeypatch.setattr(relationship_charts, "st_echarts", capture)
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    app.sidebar.file_uploader[0].set_value((SUPERSTORE.name, SUPERSTORE.read_bytes(), "text/csv")).run()
    next(w for w in app.selectbox if w.label == "Horizontal measure").select("Sales").run()
    next(w for w in app.selectbox if w.label == "Vertical measure").select("Profit").run()
    base_key = next(key for key in charts if key.startswith("relationship-"))
    charts.clear()
    app.run()
    original = charts[base_key] if base_key in charts else next(iter(charts.values()))
    assert len(original["series"][0]["data"]) == 9994
    app.sidebar.radio[0].set_value("Categorical relationships").run()
    next(w for w in app.selectbox if w.label == "Category on bars").select("Category").run()
    next(w for w in app.selectbox if w.label == "Panel dimension").select("Segment").run()
    next(w for w in app.selectbox if w.label == "Context dimension").select("By Region").run()
    next(w for w in app.multiselect if w.label == "Aligned measures").set_value(["Rows", "Distinct Order"]).run()
    next(w for w in app.toggle if w.label == "Facet quantitative relationships").set_value(True).run()
    next(w for w in app.selectbox if w.label == "Horizontal facet measure").select("Sales").run()
    charts.clear()
    next(w for w in app.selectbox if w.label == "Vertical facet measure").select("Profit").run()
    baseline = next(chart for key, chart in charts.items() if key.startswith("cross-bars"))
    baseline_scatter = next(chart for key, chart in charts.items() if key.startswith("cross-scatter"))
    next(w for w in app.checkbox if w.label == "Inspect combinations and calculations").set_value(True).run()
    charts.clear()
    next(w for w in app.multiselect if w.label == "Show context levels").set_value(["West"]).run()
    bars = [chart for key, chart in charts.items() if key.startswith("cross-bars")]
    scatters = {literal_eval(key.removeprefix("cross-scatter-"))[-1]: chart
                for key, chart in charts.items() if key.startswith("cross-scatter-")}
    assert len(bars) == 3
    assert all(chart["xAxis"] == baseline["xAxis"] for chart in bars)
    assert len(scatters) == 8
    assert all(cell[-1] == "West" for cell in scatters)
    west_furniture = scatters["Furniture", "Consumer", "West"]
    assert len(west_furniture["series"][0]["data"]) == 375
    assert all(chart["xAxis"] == baseline_scatter["xAxis"] and chart["yAxis"] == baseline_scatter["yAxis"]
               for chart in scatters.values())
    cells = next(frame.value for frame in app.main.dataframe if "Cell coverage" in frame.value)
    assert set(cells["Group · Region"]) == {"West"}
    furniture = cells[(cells["Group · Category"] == "Furniture") & (cells["Group · Segment"] == "Consumer")]
    assert furniture["Rows"].tolist() == [375]
    assert next(w for w in app.multiselect if w.label == "Aligned measures").value == ["Rows", "Distinct Order"]
    charts.clear()
    app.sidebar.radio[0].set_value("Quantitative relationships").run()
    unaffected = next(chart for key, chart in charts.items() if key.startswith("relationship-"))
    assert unaffected["series"][0]["data"] == original["series"][0]["data"]
    assert not app.exception
