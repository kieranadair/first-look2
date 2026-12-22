from pathlib import Path

import pytest

from comparisons import compare
from metadata_review import analyse


def example(name):
    path = Path("data/samples/flat") / name
    return analyse(name, path.read_bytes())


def test_superstore_orders_and_customers_are_separate_denominators():
    review = example("tableau_superstore__orders.csv")
    review.correct("Entity", ("Order ID",), "order")
    review.correct("Entity", ("Customer ID",), "customer")
    review.correct("Unit", ("Sales",), "USD")
    review.correct("Add across rows", ("Sales",), "yes")
    review.correct("Add across time", ("Sales",), "yes")
    view = compare(review, "Category")
    assert view.available["Rows"].values["Technology"] == 1847
    assert view.available["Distinct order"].values["Technology"] == 1544
    assert view.available["Distinct customer"].values["Technology"] == 687
    assert view.available["Total Sales"].values["Technology"] == pytest.approx(836154.033)
    assert view.available["Sales per order"].values["Technology"] == pytest.approx(836154.033 / 1544)
    assert view.available["Sales per customer"].values["Technology"] == pytest.approx(836154.033 / 687)
    assert view.available["Sales per customer"].unit == "USD / customer"
    assert view.defaults == ["Total Sales", "Distinct order", "Sales per order", "Sales per customer"]
    assert view.available["Distinct order / Distinct customer"].values["Technology"] == pytest.approx(1544 / 687)


def test_mortgage_rates_mean_without_total():
    review = example("wow_mortgage_rates__mortgage_rates.csv")
    rate = ("30 yr FRM",)
    review.correct("Quantity kind", rate, "rate")
    review.correct("Mean", rate, "yes")
    review.correct("Unit", rate, "%")
    review.correct("Add across rows", rate, "yes")
    view = compare(review)
    mean = view.available["Mean 30 yr FRM"]
    assert mean.values["All rows"] == pytest.approx(3.95690248566)
    assert mean.denominator == "Valid 30 yr FRM"
    assert view.available[mean.denominator].values["All rows"] == 523
    assert "Total 30 yr FRM" not in view.available
    assert "rate" in view.failed["Total 30 yr FRM"]
    assert "Mean 15 yr FRM" in view.unresolved


def test_matching_populations_signed_ranks_and_optional_references():
    data = b"""Group,Client ID,Net
B,b,-6
B,c,
C,d,10
C,d,0
A,a,2
D,e,
"""
    review = analyse("net.csv", data)
    review.correct("Entity", ("Client ID",), "client")
    review.correct("Mean", ("Net",), "yes")
    review.correct("Add across rows", ("Net",), "yes")
    view = compare(review, "Group")
    assert view.available["Mean Net"].values == {"A": 2, "B": -6, "C": 5, "D": None}
    assert view.available["Net per client"].values == {"A": 2, "B": -6, "C": 10, "D": None}
    assert view.available["Distinct client"].values["B"] == 2
    assert view.available["Net per client"].divisors["B"] == 1
    assert view.rank("Total Net") == ["C", "A", "B", "D"]
    assert view.available["Total Net"].peers == (-2, 2, 6)
    review.correct_order("Group", ["A", "B", "C", "D"])
    assert compare(review, "Group").rank("Total Net") == ["A", "B", "C", "D"]


def test_additivity_depends_on_the_dates_combined_in_each_group():
    review = analyse("balances.csv", b"""Area,Period,Day,Balance
A,Q1,2025-01-01,3
A,Q2,2025-04-01,5
B,Q1,2025-01-01,4
B,Q2,2025-04-01,7""")
    review.correct("Quantity kind", ("Balance",), "balance")
    review.correct("Add across rows", ("Balance",), "yes")
    assert compare(review, "Period").available["Total Balance"].values == {"Q1": 7, "Q2": 12}
    assert "Total Balance" in compare(review, "Area").failed
    review.correct("Quantity kind", ("Balance",), "flow")
    assert "Total Balance" in compare(review, "Area").unresolved
    review.correct("Add across time", ("Balance",), "yes")
    assert compare(review, "Area").available["Total Balance"].values == {"A": 8, "B": 11}
    review.correct("Add across rows", ("Balance", "Area"), "no")
    assert "Total Balance" in compare(review, "Area").failed
    assert "Total Balance" in compare(review, "Period").available


def test_declared_components_share_a_population_and_zero_never_implies_a_rate():
    review = analyse("usage.csv", b"""Group,Account ID,Cost,Hours,Rate
A,x,12,3,4
A,,8,1,8
B,y,9,0,
C,z,6,2,3
C,z,,5,""")
    for col in ["Cost", "Hours"]:
        review.correct("Add across rows", (col,), "yes")
    review.correct("Entity", ("Account ID",), "account")
    review.correct("Ratio components", ("Rate",), "Cost / Hours")
    view = compare(review, "Group")
    assert view.available["Total Cost / Total Hours"].values == {"A": 5, "B": None, "C": 3}
    assert "Cost per account" in view.unresolved
    assert "Rows / Distinct account" in view.unresolved
    assert "Total Hours / Total Cost" not in view.available
    assert view.available["Total Hours"].values["C"] == 7


def test_analyst_can_select_aligned_companions_and_inspect_decisions():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    data = b"Group,Cost\nB,3\nB,\nA,1"
    app.sidebar.file_uploader[0].set_value(("test.csv", data, "text/csv")).run()
    assert not app.exception
    control = app.multiselect[0]
    assert "Valid Cost" in control.options
    assert "Total Cost" not in control.options
    control.set_value(["Valid Cost", "Rows"]).run()
    assert not app.exception
    assert app.multiselect[0].value == ["Valid Cost", "Rows"]
    assert app.main.get("bidi_component")
    app.main.checkbox[0].set_value(True).run()
    assert any("Total Cost" in table.value.to_string() for table in app.dataframe)


def test_named_ids_offer_distinct_counts_until_reviewed_roles_change():
    review = analyse("lines.csv", b"Region,Order ID,Value\nNorth,01,2\nNorth,01,3\nSouth,02,4")
    view = compare(review, "Region")
    assert view.available["Distinct Order"].values == {"North": 1, "South": 1}
    assert view.available["Distinct Order"].peers == ()
    review.correct("Entity", ("Order ID",), None)
    assert "Distinct Order" not in compare(review, "Region").available
    review.correct("Role", ("Region",), "identifier")
    assert not compare(review, "Region").available


def test_coverage_and_independent_reasons():
    review = analyse("activity.csv", b"""Area,Date,Value
A,2025-01-01,3
A,2025-01-02,
A,2025-01-03,7
B,2025-01-01,0""")
    review.correct("Add across rows", ("Value",), "no")
    review.correct("Add across time", ("Value",), "no")
    view = compare(review, "Area")
    assert view.available["Valid Value / Rows"].values["A"] == pytest.approx(2 / 3)
    assert "Row additivity" in view.failed["Total Value"]
    assert "Date" in view.failed["Total Value"]
