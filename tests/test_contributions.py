from pathlib import Path

import pytest

from comparisons import compare
from contributions import contributions
from metadata_review import analyse


@pytest.fixture(scope="module")
def orders():
    path = Path("data/samples/flat/tableau_superstore__orders.csv")
    review = analyse(path.name, path.read_bytes())
    review.correct("Parent", ("Sub-Category",), "Category")
    review.correct("Add across rows", ("Profit",), "yes")
    review.correct("Add across time", ("Profit",), "yes")
    return review


def test_superstore_partitions_and_signed_rankings(orders):
    categories = contributions(orders, "Category")
    assert "Distinct Order" not in categories.available
    assert "overlap" in categories.failed["Distinct Order"]
    assert compare(orders, "Category").available["Distinct Order"].values["Technology"] == 1544
    regional = contributions(orders, "Region").available["Distinct Order"]
    assert regional.whole == 5009
    assert regional.shares["West"] == pytest.approx(1611 / 5009 * 100)
    assert sum(regional.shares.values()) == pytest.approx(100)
    assert "Total Profit" in categories.available
    assert "Total Profit" not in contributions(orders, "Sub-Category").available
    signed = compare(orders, "Sub-Category")
    assert signed.available["Total Profit"].values["Bookcases"] == pytest.approx(-3472.556)
    assert signed.rank("Total Profit")[-1] == "Tables"


def test_superstore_drill_keeps_all_parents_and_the_original_denominator(orders):
    category = contributions(orders, "Category")
    rows = category.available["Rows"]
    furniture = rows.children["Sub-Category"]["Furniture"]
    assert furniture.whole == rows.whole == 9994
    assert furniture.shares["Chairs"] == pytest.approx(617 / 9994 * 100)
    assert sum(furniture.shares.values()) == pytest.approx(rows.shares["Furniture"])
    assert len(rows.values) == 3
    assert "Total Profit · Furniture → Sub-Category" in category.failed
    profit = category.available["Total Profit"]
    assert "Furniture" not in profit.children["Sub-Category"]
    assert "Technology" in profit.children["Sub-Category"]


def test_pareto_is_ranked_by_entity_totals_with_zeros_and_stable_ties():
    review = analyse("sales.csv", b"""Client ID,Net
b,12
b,-2
a,10
c,5
d,0""")
    review.correct("Add across rows", ("Net",), "yes")
    net = contributions(review, "Client ID").available["Total Net"]
    assert net.whole == 25
    assert net.pareto() == [("a", 40, 40), ("b", 40, 80), ("c", 20, 100), ("d", 0, 100)]


def test_non_additive_or_zero_wholes_do_not_offer_shares():
    review = analyse("sales.csv", b"Area,Net\nEast,0\nEast,0\nWest,0")
    review.correct("Mean", ("Net",), "yes")
    review.correct("Add across rows", ("Net",), "yes")
    view = contributions(review, "Area")
    assert "Total Net" in view.failed
    assert "Mean Net" not in view.available
    assert view.available["Rows"].whole == 3


def test_analyst_can_expand_shares_and_switch_to_treemap_and_pareto(monkeypatch):
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    import contribution_charts

    charts = {}
    monkeypatch.setattr(contribution_charts, "st_echarts", lambda options, key, **_: charts.update({key: options}))
    data = b"Region,City,Profit\nEast,A,-4\nEast,A,-2\nEast,B,3\nWest,C,4\nWest,C,3"
    app.sidebar.file_uploader[0].set_value(("sales.csv", data, "text/csv")).run()
    app.sidebar.toggle[0].set_value(True).run()
    app.selectbox[0].select("Categories and hierarchies").run()
    app.selectbox(key="property").select("City · Parent").run()
    app.selectbox[-1].select("Region")
    app.button[0].click().run()
    app.selectbox[0].select("Values and operations").run()
    app.selectbox(key="property").select("Profit · Add across rows").run()
    next(w for w in app.selectbox if w.label == "Add across rows").select("yes")
    app.button[0].click().run()
    app.sidebar.toggle[0].set_value(False).run()
    app.main.radio[0].set_value("Contributions and concentration").run()
    assert not app.exception
    app.main.selectbox[-1].select("East").run()
    shares = [table.value for table in app.dataframe if "% of whole" in table.value]
    assert shares[0]["Item"].tolist() == ["East", "West"]
    assert shares[0]["% of whole"].tolist() == [60, 40]
    assert shares[1]["Item"].tolist() == ["A", "B"]
    assert shares[1]["% of whole"].tolist() == [40, 20]
    assert any("5 rows" in caption.value for caption in app.caption)
    app.main.radio[-1].set_value("Treemap").run()
    next(w for w in app.main.selectbox if w.label == "Colour by").select(("total", ("Profit",), "Source units")).run()
    series = next(reversed(charts.values()))["series"][0]
    east, west = series["data"]
    assert east["value"] == [3, -3]
    assert west["value"] == [2, 7]
    assert [child["value"] for child in east["children"]] == [[2, -6], [1, 3]]
    assert series["dimensions"] == ["Rows", "Total Profit"]
    assert east["itemStyle"]["color"] != west["itemStyle"]["color"]
    app.main.radio[-1].set_value("Pareto").run()
    assert not app.exception
    assert app.dataframe[0].value["Cumulative %"].tolist() == [60, 100]


def test_entity_rankings_and_unavailable_share_reasons():
    review = analyse("clients.csv", b"Client ID,Net\na,5\na,4\nb,-2")
    assert "Total Net" in contributions(review, "Client ID").unresolved
    review.correct("Add across rows", ("Net",), "no")
    assert "Total Net" in contributions(review, "Client ID").failed
    review.correct("Add across rows", ("Net",), "yes")
    assert "Total Net" in contributions(review, "Client ID").failed
    ranking = compare(review, "Client ID", by_entity=True)
    assert ranking.available["Total Net"].values == {"a": 9, "b": -2}
