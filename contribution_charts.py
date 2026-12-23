from math import isfinite

import streamlit as st
from streamlit_echarts import st_echarts

from bars import VISIBLE_BARS, control, safe_label
from comparisons import compare, entity_fields
from contributions import Contribution, contributions, item_fields
from investigation import group_labels
from metadata_review import Review


def names(data: Contribution) -> dict[str, str]:
    return dict(zip(data.values, group_labels(list(data.values))))


def share_bars(review: Review, field: str, data: Contribution, key: str) -> None:
    shares = data.shares
    labels = names(data)
    order = sorted(shares, key=shares.__getitem__, reverse=True)
    natural = review.order(field)
    if natural:
        order = [item for item in natural if item in shares] + [k for k in order if k not in natural]
    st.subheader(f"{data.label} by {field}")
    if len(order) > VISIBLE_BARS:
        first = control(key, "first", st.slider, "First visible item", 1,
                        min_value=1, max_value=len(order) - VISIBLE_BARS + 1)
        order = order[first - 1:first - 1 + VISIBLE_BARS]
    st_echarts(options={
        "animation": False,
        "grid": {"left": 0, "right": 65, "top": 10, "bottom": 4, "containLabel": True},
        "tooltip": {"trigger": "axis", "renderMode": "richText"},
        "xAxis": {"type": "value", "min": 0, "max": 100, "axisLabel": {"formatter": "{value}%"}},
        "yAxis": {"type": "category", "inverse": True, "axisLabel": {"interval": 0},
                  "data": [safe_label(labels[item]) for item in order]},
        "series": [{"type": "bar", "name": "Share of whole (%)", "barMaxWidth": 20,
                    "itemStyle": {"color": "#206F67"},
                    "label": {"show": True, "position": "right", "formatter": "{c}%"},
                    "data": [round(shares[item], 3) for item in order]}],
    }, height=f"{50 + len(order) * 35}px", key=f"share-{key}")
    with st.expander(f"Contribution values by {field}"):
        st.dataframe([{"Item": labels[k], "Value": data.values[k], "% of whole": shares[k]}
                      for k in order], hide_index=True)
    branches = {name: children for name, children in data.children.items()
                if any(k in children for k in order)}
    if not branches:
        return
    child = control(key, "child", st.selectbox, "Detail by", None, options=list(branches))
    eligible = {labels[k]: k for k in order if k in branches[child]}
    chosen = control(key, f"expand-{child}", st.selectbox, "Expand an item", None,
                     options=[None, *eligible], format_func=lambda v: "Select an item" if v is None else v)
    if chosen is not None:
        parent = eligible[chosen]
        st.caption(f"{chosen} · Children use the same original whole of {data.whole:,.10g} {data.unit}.")
        share_bars(review, child, branches[child][parent], f"{key}-{child}-{parent}")


def tile_colour(value: float, low: float, high: float) -> str:
    if low < 0 < high:
        neutral = (244, 242, 239)
        start, end = ((165, 77, 38), neutral) if value < 0 else (neutral, (19, 105, 95))
        fraction = 1 - value / low if value < 0 else value / high
    else:
        start, end = (224, 241, 236), (23, 103, 93)
        fraction = 0.5 if low == high else (value - low) / (high - low)
    rgb = [round(a + (b - a) * fraction) for a, b in zip(start, end)]
    return "#" + "".join(f"{channel:02x}" for channel in rgb)


def treemap_nodes(data: Contribution, field: str, path: tuple[str, ...],
                  colours: dict[str, dict[str, float]], extent: tuple[float, float]) -> list[dict]:
    labels = names(data)
    shares = data.shares
    nodes = []
    for item, value in data.values.items():
        node = {"name": safe_label(f"{labels[item]} · {shares[item]:.2f}%"), "value": value}
        if colours:
            colour = colours.get(field, {}).get(item)
            node["value"] = [value, colour]
            node["itemStyle"] = {"color": tile_colour(colour, *extent) if colour is not None else "#d5dad9"}
        if path:
            branch = data.children.get(path[0], {}).get(item)
            if branch:
                node["children"] = treemap_nodes(branch, path[0], path[1:], colours, extent)
        nodes.append(node)
    return nodes


def treemap(review: Review, grouping: str, data: Contribution, key: str) -> None:
    fields: list[str] = []
    items = {grouping: set(data.values)}
    layer = [data]
    while levels := sorted({name for parent in layer for name in parent.children}):
        field = control(key, f"level-{fields}", st.selectbox, "Show detail by", None, options=levels)
        fields.append(field)
        layer = [branch for parent in layer for branch in parent.children.get(field, {}).values()]
        items[field] = {item for branch in layer for item in branch.values}
    entities = set(entity_fields(review))
    labels: dict[tuple[str, tuple[str, ...], str], str] = {}
    scales: dict[tuple[str, tuple[str, ...], str], dict[str, dict[str, float]]] = {}
    for field, visible in items.items():
        for label, calc in compare(review, field, by_entity=field in entities).available.items():
            values_at_level = {item: value for item, value in calc.values.items()
                               if item in visible and value is not None and isfinite(value)}
            if label != data.label and values_at_level:
                signature = (calc.operation, calc.inputs, calc.unit)
                labels.setdefault(signature, label)
                scales.setdefault(signature, {})[field] = values_at_level
    colour = control(key, "tree-colour", st.selectbox, "Colour by", None,
                     options=[None, *labels], format_func=lambda spec: (
                         "Group" if spec is None else f"{labels[spec]} ({spec[0]}, {spec[2]})"
                         if list(labels.values()).count(labels[spec]) > 1 else labels[spec]
                     )) if labels else None
    colours = scales[colour] if colour is not None else {}
    extent = (0.0, 0.0)
    encoding = {}
    if colour is not None:
        values = [value for groups in colours.values() for value in groups.values()]
        low, high = min(values), max(values)
        if low < 0 < high:
            bound = max(-low, high)
            low, high = -bound, bound
        extent = (low, high)
        encoding = {"dimensions": [safe_label(data.label), safe_label(labels[colour])]}
        legend = "Brown is negative, green is positive." if low < 0 < high else "Darker green shows a higher value."
        st.caption(f"Colour · {labels[colour]} ({colour[2]}) · {low:,.4g} to {high:,.4g}. {legend} "
                   "Grey indicates an unavailable colour value.")
    st.caption("Area shows contribution. Percentages use the original whole.")
    st_echarts(options={
        "animation": False,
        "tooltip": {"renderMode": "richText"},
        "series": [{"type": "treemap", "name": safe_label(data.label),
                    "data": treemap_nodes(data, grouping, tuple(fields), colours, extent), "visibleMin": 0,
                    "width": "100%", "height": "90%", "roam": False,
                    "nodeClick": "zoomToNode", "upperLabel": {"show": True, "height": 26},
                    "itemStyle": {"gapWidth": 2, "borderWidth": 1},
                    "color": ["#206F67", "#446487", "#955433", "#737437", "#735980"],
                    **encoding}],
    }, height="610px", key=f"tree-{key}-{fields}-{colour}")


def pareto(data: Contribution, key: str) -> None:
    points = data.pareto()
    labels = names(data)
    st.caption("Bars show individual shares. The line accumulates shares from largest to smallest. Ties use item label order.")
    st_echarts(options={
        "animation": False,
        "grid": {"left": 50, "right": 60, "bottom": 90},
        "tooltip": {"trigger": "axis", "renderMode": "richText"},
        "legend": {"data": ["Share (%)", "Cumulative (%)"]},
        "xAxis": {"type": "category", "data": [safe_label(labels[k]) for k, _, _ in points],
                  "axisLabel": {"rotate": 30, "hideOverlap": True}},
        "yAxis": [{"type": "value", "min": 0, "axisLabel": {"formatter": "{value}%"}},
                  {"type": "value", "min": 0, "max": 100, "axisLabel": {"formatter": "{value}%"},
                   "splitLine": {"show": False}}],
        "series": [
            {"name": "Share (%)", "type": "bar", "itemStyle": {"color": "#206F67"},
             "data": [part for _, part, _ in points]},
            {"name": "Cumulative (%)", "type": "line", "yAxisIndex": 1, "showSymbol": False,
             "lineStyle": {"color": "#ad592f"}, "data": [total for _, _, total in points]},
        ],
    }, height="440px", key=f"pareto-{key}")
    with st.expander("Cumulative contributions"):
        st.dataframe([{"Item": labels[item], "Rank": rank, "% of items": rank / len(points) * 100,
                       "% of whole": share, "Cumulative %": cumulative}
                      for rank, (item, share, cumulative) in enumerate(points, 1)], hide_index=True)


@st.fragment
def show_contributions(review: Review) -> None:
    fields = item_fields(review)
    if not fields:
        st.info("Contributions need at least two groups or identified items.")
        return
    field = control("contributions", "field", st.selectbox, "Group by", None, options=fields)
    view = contributions(review, field)
    if view.available:
        name = control(field, "measure", st.selectbox, "Contribution", None, options=list(view.available))
        data = view.available[name]
        key = f"{field}-{name}"
        charts = ["Shares", "Pareto"]
        if data.children or len(data.values) > VISIBLE_BARS:
            charts.append("Treemap")
        mode = control(key, "view", st.radio, "View", "Shares", options=charts, horizontal=True)
        st.caption(f"Original whole · {data.whole:,.10g} {data.unit} · {data.population}")
        if mode == "Shares":
            share_bars(review, field, data, key)
        elif mode == "Treemap":
            treemap(review, field, data, key)
        else:
            pareto(data, key)
    if view.failed or view.unresolved:
        with st.expander("Why some shares are unavailable"):
            st.dataframe([{"Calculation": name, "Status": status, "Reason": reason}
                          for status, flags in (("Failed", view.failed), ("Unresolved", view.unresolved))
                          for name, reason in flags.items()], hide_index=True)
