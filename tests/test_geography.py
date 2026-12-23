from pathlib import Path

from geography import geography
from metadata_review import analyse


BIKES = Path("data/samples/flat/wow_bike_sharing__free_bike_status.csv")


def test_filled_areas_require_country_identity_and_a_comparable_measure():
    review = analyse("countries.csv", b"Country,Rate,Total\nCAN,10,1000\nUSA,20,5000\nXXX,30,100")
    review.correct("Quantity kind", ("Rate",), "rate")
    assert not geography(review).areas
    review.correct("Place context", ("Country",), "ISO 3166-1 alpha-3")
    area = geography(review).areas["Country"]
    assert area.measures["Rate"].values == {"CAN": 10, "USA": 20}
    assert "Total" not in area.measures
    assert area.unmatched == {"XXX": 1}


def test_confirmed_points_support_size_and_colour_and_report_bad_locations():
    review = analyse("points.csv", b"Latitude,Longitude,Volume,Change\n39,-77,0,-5\n40,-78,10,8\n95,-77,20,9\n,-77,30,10")
    review.correct("CRS", ("Latitude", "Longitude"), "EPSG:4326")
    review.correct("Quantity kind", ("Volume",), "amount")
    points = geography(review).points["Latitude", "Longitude"]
    assert points.coordinates == {1: (-77, 39), 2: (-78, 40)}
    assert points.excluded == 2
    assert points.sized == {"Volume"}
    assert points.measures["Change"].values == {1: -5, 2: 8}


def test_bike_sharing_needs_spatial_reference_before_points_appear():
    review = analyse(BIKES.name, BIKES.read_bytes())
    unresolved = geography(review)
    assert not unresolved.points
    assert "Confirm the coordinate reference system" in " ".join(unresolved.reasons)
    review.amend("CRS", ("lat", "lon"), "EPSG:4326", "Model", "Coordinate header guess")
    review.refresh()
    assert not geography(review).points
    review.correct("CRS", ("lat", "lon"), "EPSG:4326")
    view = geography(review).points["lat", "lon"]
    assert view.coordinates[1] == (-77.119089484, 38.803388238)
    assert "current_range_meters" in view.measures
    assert "lat" not in view.measures
    review.correct("CRS", ("lat", "lon"), None)
    assert not geography(review).points


def test_bike_map_appears_after_correcting_coordinate_metadata():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.file_uploader[0].set_value((BIKES.name, BIKES.read_bytes(), "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation across space").run()
    assert not app.main.subheader
    assert any("Confirm the coordinate reference system" in text.value for text in app.main.text)

    app.sidebar.toggle[0].set_value(True).run()
    next(widget for widget in app.selectbox if widget.label == "Review").select("Space").run()
    app.selectbox(key="property").select("lat × lon · CRS").run()
    next(widget for widget in app.text_input if widget.label == "CRS").set_value("EPSG:4326")
    app.button[0].click().run()
    assert [heading.value for heading in app.main.subheader] == ["Point map · lat × lon"]
    next(widget for widget in app.selectbox if widget.label == "Encode points by").select("current_range_meters").run()
    next(widget for widget in app.checkbox if widget.label == "Inspect mapped rows").set_value(True).run()
    table = app.main.dataframe[-1].value.set_index("Source row")
    assert table.loc[1, "Value of current_range_meters"] == 10782.6048
    assert table.loc[1, "Longitude"] == -77.119089484
    assert not app.exception


def test_established_area_map_shows_values_and_unmatched_codes():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("../app.py", default_timeout=60).run()
    data = b"Country,Rate\nCAN,10\nUSA,20\nXXX,30"
    app.sidebar.file_uploader[0].set_value(("countries.csv", data, "text/csv")).run()
    app.sidebar.radio[0].set_value("Variation across space").run()
    app.sidebar.toggle[0].set_value(True).run()
    next(widget for widget in app.selectbox if widget.label == "Review").select("Space").run()
    app.selectbox(key="property").select("Country · Place context").run()
    next(widget for widget in app.text_input if widget.label == "Place context").set_value("ISO 3166-1 alpha-3")
    app.button[0].click().run()
    next(widget for widget in app.selectbox if widget.label == "Review").select("Values and operations").run()
    app.selectbox(key="property").select("Rate · Quantity kind").run()
    next(widget for widget in app.selectbox if widget.label == "Quantity kind").select("rate")
    app.button[0].click().run()
    assert [heading.value for heading in app.main.subheader] == ["Filled areas by Country"]
    next(widget for widget in app.checkbox if widget.label == "Inspect countries").set_value(True).run()
    unmatched, mapped = [table.value for table in app.main.dataframe[-2:]]
    assert unmatched["Unmatched code"].tolist() == ["XXX"]
    assert mapped.set_index("Country code")["Value of Rate"].to_dict() == {"CAN": 10, "USA": 20}
    assert not app.exception



def test_area_values_use_approved_grouped_calculations_and_common_periods():
    data = b"Country,Date,Rate,Score\nCAN,2024-01-01,10,2\nCAN,2024-01-01,,4\nUSA,2025-01-01,20,6"
    review = analyse("places.csv", data)
    review.correct("Role", ("Country",), "category")
    review.correct("Place context", ("Country",), "ISO 3166-1 alpha-3")
    review.correct("Quantity kind", ("Rate",), "rate")
    review.correct("Mean", ("Score", "Country"), "yes")
    area = geography(review).areas["Country"]
    assert "Rate" not in area.measures
    assert area.measures["Mean Score"].values == {"CAN": 3, "USA": 6}


def test_all_unmatched_country_codes_remain_inspectable():
    review = analyse("countries.csv", b"Country,Rate\nXXX,2\nXXX,4\n,5")
    review.correct("Place context", ("Country",), "ISO 3166-1 alpha-3")
    area = geography(review).areas["Country"]
    assert not area.measures
    assert area.missing == 1
    assert area.unmatched == {"XXX": 2}
