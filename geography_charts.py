from math import sqrt

import streamlit as st
from streamlit_echarts import Map, st_echarts

from bars import control
from geography import BOUNDARY_SOURCE, Areas, Points, country_boundaries, geography
from metadata_review import Review


MAP_NAME = "Natural Earth countries"
NEUTRAL = "#e8eceb"
BASE = {"map": MAP_NAME, "roam": True, "itemStyle": {"areaColor": NEUTRAL, "borderColor": "#98a6a1"}}


def colour_scale(values: list[float], dimension: int) -> dict:
    low, high = min(values), max(values)
    colours = ["#ebf5f2", "#13695f"]
    if low < 0 < high:
        extent = max(-low, high)
        low, high = -extent, extent
        colours = ["#a54d26", "#f4f2ef", "#13695f"]
    return {"min": low, "max": high, "dimension": dimension, "calculable": False,
            "inRange": {"color": colours}, "left": 12, "bottom": 12, "precision": 2}


def mapped_chart(options: dict, key: str) -> None:
    st_echarts({"animation": False, "tooltip": {"renderMode": "richText"}, **options},
               map=Map(MAP_NAME, country_boundaries()), height="440px", key=key)


@st.fragment
def show_areas(location: str, area: Areas) -> None:
    st.subheader(f"Filled areas by {location}" if area.measures else f"Country coverage for {location}")
    st.caption(f"{sum(area.unmatched.values()):,} rows with unmatched codes · {area.missing:,} with no country code")
    inspect = control(location, "area-geography-data", st.checkbox, "Inspect countries", False)
    if inspect and area.unmatched:
        st.dataframe({"Unmatched code": list(area.unmatched), "Rows": list(area.unmatched.values())},
                     hide_index=True)
    if not area.measures:
        return
    names = list(area.measures)
    choice = control(location, "area-measure", st.selectbox, "Colour areas by", names[0], options=names)
    measure = area.measures[choice]
    st.caption(f"{measure.unit} · {len(measure.values):,} countries with a value. Grey areas have no mapped value.")
    mapped_chart({
        "visualMap": colour_scale(list(measure.values.values()), 0),
        "series": [{"type": "map", "name": choice, **BASE,
                    "data": [{"name": code, "value": value} for code, value in measure.values.items()]}],
    }, f"area-map-{location}")
    if inspect:
        st.dataframe({"Country code": list(measure.values), f"Value of {choice}": list(measure.values.values())}, hide_index=True)


def viewport(coordinates: list[tuple[float, float]]) -> list[list[float]]:
    west, east = min(x for x, _ in coordinates), max(x for x, _ in coordinates)
    south, north = min(y for _, y in coordinates), max(y for _, y in coordinates)
    pad = max(east - west, north - south, 0.08) * 0.12
    return [[max(-180, west - pad), min(90, north + pad)], [min(180, east + pad), max(-90, south - pad)]]


@st.fragment
def show_points(scope: tuple[str, str], points: Points) -> None:
    st.subheader(f"Point map · {scope[0]} × {scope[1]}")
    choice = control(scope, "point-measure", st.selectbox, "Encode points by", None,
                     options=[None, *points.measures],
                     format_func=lambda name: f"Value of {name}" if name is not None else "Locations only")
    measure = points.measures[choice] if choice is not None else None
    values = measure.values if measure is not None else {}
    rows = sorted(values, key=values.__getitem__, reverse=True) if measure else list(points.coordinates)
    sized = choice in points.sized
    maximum = max(values.values(), default=0)
    dots = []
    for row in rows:
        coordinates = list(points.coordinates[row])
        if measure:
            coordinates.append(values[row])
        diameter = 28 * sqrt(values[row] / maximum) if sized and maximum else 7
        zero = sized and values[row] == 0
        dots.append({"name": f"Row {row}", "value": coordinates, "symbolSize": 4 if zero else diameter,
                     **({"symbol": "emptyCircle"} if zero else {})})

    shown = [points.coordinates[row] for row in rows]
    overlap = len(shown) - len(set(shown))
    st.caption(f"{len(rows):,} of {len(points.coordinates):,} located rows shown · "
               f"{points.excluded:,} rows with missing or invalid coordinates · "
               f"{overlap:,} extra observations at coincident locations")
    st.caption("Points use source coordinates. Coincident points overlap. Use the data table to inspect every row shown.")
    if sized:
        st.caption("Circle area is proportional to the value. Hollow markers indicate zero.")
    if measure:
        st.caption(f"Colour shows {choice} in {measure.unit}. Rows without that measurement are omitted.")
    options = {"geo": {**BASE, "boundingCoords": viewport(shown), "silent": False},
               "series": [{"type": "scatter", "coordinateSystem": "geo", "data": dots,
                           "name": choice or "Locations", "itemStyle": {"opacity": 0.72},
                           "dimensions": ["Longitude", "Latitude", choice or "Value"]}]}
    if measure:
        options["visualMap"] = colour_scale(list(values.values()), 2)
    mapped_chart(options, f"point-map-{scope!r}")
    if control(scope, "point-geography-data", st.checkbox, "Inspect mapped rows", False):
        table = {"Source row": rows, "Longitude": [points.coordinates[row][0] for row in rows],
                 "Latitude": [points.coordinates[row][1] for row in rows]}
        if measure:
            table[f"Value of {choice}"] = [values[row] for row in rows]
        st.dataframe(table, hide_index=True)


def show_geography(review: Review) -> None:
    result = geography(review)
    for reason in result.reasons:
        st.text(reason)
    if not result.areas and not result.points:
        st.info("No eligible maps. Use metadata review to establish countries or a coordinate pair.")
    else:
        st.caption(f"Boundaries from {BOUNDARY_SOURCE}.")
    for location, area in result.areas.items():
        show_areas(location, area)
    for scope, points in result.points.items():
        show_points(scope, points)
