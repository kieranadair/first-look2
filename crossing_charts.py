from itertools import combinations

import pandas as pd
import streamlit as st
from streamlit_echarts import st_echarts

from bars import control, safe_label
from comparisons import Calculation
from crossings import Cell, Crossing, compatible_dimensions, crossing, facet_points
from metadata_review import Review
from relationship_charts import axis, axis_label, render_scatter
from relationships import (
    Relationship, entity_calculations, entity_relationship, quantitative_fields, relationship, relationship_keys,
)


def window(items: list, size: int, scope: tuple, key: str, label: str) -> list:
    if len(items) <= size:
        return items
    page = control(scope, key, st.selectbox, label, 0, options=list(range(0, len(items), size)),
                   format_func=lambda start: f"{start + 1}–{min(start + size, len(items))} of {len(items)}")
    return items[page:page + size]


def bar_bounds(view: Crossing, calc: Calculation) -> tuple[float, float]:
    values = [value for cell in view.cells if (value := view.value(cell, calc)) is not None]
    low, high = min([0, *values]), max([0, *values])
    return low, high if high != low else 1


def draw_bars(view: Crossing, panel: Cell, categories: list[str], measures: list[str],
              bounds: dict[str, tuple[float, float]], scope: tuple) -> None:
    labels = [safe_label(view.labels[view.dimensions[0]][category]) for category in categories]
    grids, x_axes, y_axes, titles, series = [], [], [], [], []
    width = 75 / len(measures)
    for i, measure in enumerate(measures):
        calc = view.calculations.available[measure]
        left = 23 + i * width
        grids.append({"left": f"{left}%", "width": f"{width - 3}%", "top": 56, "bottom": 28})
        titles.append({"text": safe_label(measure), "subtext": safe_label(calc.unit), "left": f"{left}%",
                       "top": 4, "textStyle": {"fontSize": 12, "width": 130, "overflow": "truncate"}})
        low, high = bounds[measure]
        x_axes.append({"type": "value", "gridIndex": i, "min": low, "max": high, "axisLabel": {"hideOverlap": True}})
        y_axes.append({"type": "category", "gridIndex": i, "data": labels, "inverse": True,
                       "axisLine": {"onZero": False}, "axisTick": {"show": False},
                       "axisLabel": {"show": i == 0, "width": 92, "overflow": "truncate", "interval": 0}})
        series.append({"name": safe_label(measure), "type": "bar", "xAxisIndex": i, "yAxisIndex": i,
                       "barMaxWidth": 18, "itemStyle": {"color": "#206F67"},
                       "data": [view.value((category, *panel), calc) for category in categories]})
    st_echarts({
        "animation": False, "grid": grids, "xAxis": x_axes, "yAxis": y_axes, "title": titles, "series": series,
        "axisPointer": {"link": [{"yAxisIndex": "all"}]},
        "tooltip": {"trigger": "axis", "renderMode": "richText", "axisPointer": {"axis": "y"}},
    }, key=f"cross-bars-{(*scope, panel)!r}", height=f"{100 + 29 * len(categories)}px",
        replace_merge=["series", "grid", "xAxis", "yAxis", "title"])


def cell_label(view: Crossing, dimensions: tuple[str, ...], cell: Cell) -> str:
    return "  ·  ".join(f"{name} {view.labels[name][label]}" for name, label in zip(dimensions, cell))


@st.fragment
def show_crossings(review: Review) -> None:
    groups = review.groupings()
    if len(groups) < 2:
        st.info("Categorical combinations need two reviewed categories with observed levels.")
        return
    compatible = [name for name in groups if any(compatible_dimensions(review, name, other) for other in groups)]
    if not compatible:
        st.info("The reviewed categories belong to one hierarchy. Choose independent dimensions for a crossed comparison.")
        return
    category = control("crossings", "category", st.selectbox, "Category on bars", compatible[0], options=compatible)
    candidates = [name for name in groups if compatible_dimensions(review, category, name)]
    panel = control(category, "cross-panel", st.selectbox, "Panel dimension", candidates[0], options=candidates)
    context_choices = {f"By {name}": name for name in groups if name not in (category, panel)}
    selected_context = control((category, panel), "cross-context", st.selectbox, "Context dimension", "No context",
                               options=["No context", *context_choices]) if context_choices else "No context"
    context = context_choices.get(selected_context)
    view = crossing(review, category, panel, context)
    if view.reason:
        st.info(view.reason)
        return
    scope = view.dimensions
    active_panels = view.panels
    if context:
        selected_levels = control(scope, "context-levels", st.multiselect, "Show context levels", [],
                                  options=list(view.labels[context]), format_func=view.labels[context].__getitem__,
                                  placeholder="All levels")
        if selected_levels:
            active_panels = [key for key in active_panels if key[1] in selected_levels]
    categories = window(view.categories, 12, scope, "cross-category-window", "Categories shown")
    panels = window(active_panels, 6, scope, "cross-panel-window", "Bar panels shown")
    comparison = view.calculations
    measures = control(scope, "cross-measures", st.multiselect, "Aligned measures", ["Rows"],
                       options=list(comparison.available), max_selections=4) or ["Rows"]
    st.caption(f"{comparison.grain} · {len(view.row_cells):,} source rows across {len(view.cells):,} observed combinations. "
               "Each measure uses the same scale in every panel. Different measures have separate axes.")
    st.caption("Panels have observed rows. Inspect combinations to distinguish observed zero values from blank cells.")
    bounds = {measure: bar_bounds(view, comparison.available[measure]) for measure in measures}
    columns = st.columns(2 if len(measures) <= 2 else 1)
    for index, key in enumerate(panels):
        with columns[index % len(columns)]:
            st.text(cell_label(view, scope[1:], key))
            draw_bars(view, key, categories, measures, bounds, scope)
    if control(scope, "cross-values", st.checkbox, "Inspect combinations and calculations", False):
        show_details(review, view, categories, panels, measures)
    if len(quantitative_fields(review)) >= 2 or relationship_keys(review):
        if control(scope, "cross-facets", st.toggle, "Facet quantitative relationships", False):
            show_facets(review, view, categories, active_panels)


def show_details(review: Review, view: Crossing, categories: list[str], panels: list[Cell], measures: list[str]) -> None:
    comparison = view.calculations
    st.dataframe([{"Calculation": name, "Unit": calc.unit, "Inputs": ", ".join(calc.inputs) or "Source rows",
                   "Population": calc.population, "Denominator": calc.denominator}
                  for name in measures for calc in [comparison.available[name]]], hide_index=True)
    groups = pd.Series([view.cells[cell] for cell in view.row_cells], index=review.data.index)
    support = {name: review.data[list(calc.inputs)].notna().all(axis=1).groupby(groups).sum()
               for name in measures for calc in [comparison.available[name]] if calc.inputs}
    data = []
    for panel in panels:
        for category in categories:
            cell = (category, *panel)
            row: dict[str, str | float | None] = {
                f"Group · {name}": view.labels[name][label] for name, label in zip(view.dimensions, cell)
            }
            row["Cell coverage"] = view.status(cell)
            row["Source rows"] = view.value(cell, comparison.available["Rows"])
            for name in measures:
                calc = comparison.available[name]
                row[name] = view.value(cell, calc)
                if name in support:
                    row[f"{name} · rows with inputs"] = support[name].get(view.cells.get(cell, ""))
                if calc.divisors:
                    row[f"{name} · denominator"] = calc.divisors.get(view.cells.get(cell, ""))
            data.append(row)
    st.dataframe(data, hide_index=True)
    decisions = [{"Calculation": name, "Status": status, "Reason": reason}
                 for status, entries in (("Withheld", comparison.failed), ("Unresolved", comparison.unresolved))
                 for name, reason in entries.items()]
    if decisions:
        st.dataframe(decisions, hide_index=True)


def show_facets(review: Review, view: Crossing, categories: list[str], panels: list[Cell]) -> None:
    scope = view.dimensions
    grains = {f"By {key}": key for key in relationship_keys(review)}
    grain = control(scope, "facet-grain", st.selectbox, "Facet point grain", "Source measurements",
                    options=["Source measurements", *grains]) if grains else "Source measurements"
    entity = grains.get(grain)
    calculations = entity_calculations(review, entity) if entity else {}
    fields = list(calculations) if entity else quantitative_fields(review)
    if len(fields) < 2:
        st.info("Facets need two supported quantitative measurements at the same grain.")
        return
    def paired(a: str, b: str) -> Relationship:
        return entity_relationship(review, entity, calculations[a], calculations[b]) if entity else relationship(review, a, b)

    default_x, default_y = next(((a, b) for a, b in combinations(fields, 2) if paired(a, b).points),
                                (fields[0], fields[1]))
    x = control((*scope, grain), "facet-x", st.selectbox, "Horizontal facet measure", default_x, options=fields)
    options = [name for name in fields if name != x]
    y = control((*scope, grain, x), "facet-y", st.selectbox, "Vertical facet measure",
                default_y if x == default_x else options[0], options=options)
    pair = paired(x, y)
    facets = facet_points(review, view, pair)
    if facets.reason:
        st.info(facets.reason)
        return
    x_axis = axis([p.x for p in pair.points], axis_label(x, calculations[x].unit if entity else review.get("Unit", x).value, "Original"))
    y_axis = axis([p.y for p in pair.points], axis_label(y, calculations[y].unit if entity else review.get("Unit", y).value, "Original"))
    point_grain = pair.key or review.get("Row meaning").value or "Source row"
    st.caption(f"{point_grain} · {len(pair.points):,} paired observations across the full comparison. "
               "Facets share both axes and show the count with both values.")
    keys = [(category, *panel) for panel in panels for category in categories]
    cells = window(keys, 8, (*scope, grain, x, y), "cross-scatter-window", "Scatter facets shown")
    columns = st.columns(2)
    for index, cell in enumerate(cells):
        with columns[index % 2]:
            points = facets.points.get(cell, [])
            st.text(f"{cell_label(view, scope, cell)} · {len(points):,} of {facets.population.get(cell, 0):,} paired")
            if points:
                render_scatter(points, x_axis, y_axis, f"cross-scatter-{(*scope, grain, x, y, cell)!r}", compact=True)
            else:
                reason = view.status(cell)
                st.caption("No paired measurements in this combination." if reason == "Observed" else reason)
