import streamlit as st
from streamlit_echarts import st_echarts

from comparisons import Comparison
from investigation import group_labels

VISIBLE_BARS = 16


def safe_label(value: str) -> str:
    return value.replace("--x_x--0_0--", "--x_x--\u200b0_0--")


def filtered_groups(view: Comparison, order: list[str]) -> dict[str, str]:
    display = dict(zip(order, group_labels(order)))
    if len(order) > VISIBLE_BARS:
        chosen = control(view.grouping, "filter", st.multiselect, f"Show only · {view.grouping}",
                         [], options=list(display.values()), placeholder="All groups")
        if chosen:
            return {key: label for key, label in display.items() if label in chosen}
    return display


def aligned_bars(view: Comparison, selected: list[str], display: dict[str, str], expanded: bool) -> None:
    order = list(display)
    capacity = VISIBLE_BARS * 2 if expanded else VISIBLE_BARS
    start = 0
    if len(order) > capacity:
        start = control(view.grouping, "window", st.slider, "First visible item",
                        1, min_value=1, max_value=len(order) - capacity + 1) - 1
    visible = order[start:start + capacity]
    labels = [safe_label(display[key]) for key in visible]
    grids, titles, horizontal, vertical, bars = [], [], [], [], []
    step = 78 / len(selected)
    for i, label in enumerate(selected):
        calc = view.available[label]
        left = 18 + i * step
        grids.append({"left": f"{left}%", "width": f"{step - 5}%", "top": 65, "bottom": 32})
        titles.append({"text": safe_label(label), "subtext": safe_label(calc.unit),
                       "textStyle": {"fontSize": 13, "fontWeight": 500},
                       "left": f"{left}%", "top": 4})
        horizontal.append({"type": "value", "gridIndex": i, "axisLabel": {"hideOverlap": True}})
        vertical.append({"type": "category", "gridIndex": i, "inverse": True, "data": labels,
                         "axisLine": {"onZero": False}, "axisTick": {"show": False},
                         "axisLabel": {"show": i == 0, "interval": 0, "width": 140, "overflow": "truncate"}})
        series = {
            "type": "bar", "name": safe_label(label), "barMaxWidth": 18,
            "xAxisIndex": i, "yAxisIndex": i, "itemStyle": {"color": "#206F67"},
            "data": [calc.values[key] for key in visible],
        }
        if calc.peers:
            q1, median, q3 = calc.peers
            series["markLine"] = {"silent": True, "symbol": "none", "label": {"show": False},
                                  "lineStyle": {"color": "#ad592f"}, "data": [{"xAxis": median}]}
            series["markArea"] = {"silent": True, "itemStyle": {"color": "rgba(32,111,103,0.13)"},
                                  "data": [[{"xAxis": q1}, {"xAxis": q3}]]}
        bars.append(series)
    options: dict = {
        "title": titles, "grid": grids, "xAxis": horizontal, "yAxis": vertical, "series": bars,
        "axisPointer": {"link": [{"yAxisIndex": "all"}]},
        "tooltip": {"trigger": "axis", "renderMode": "richText", "axisPointer": {"axis": "y"}},
    }
    options["animation"] = False
    height = 100 + (52 if expanded else 34) * min(len(labels), capacity)
    st_echarts(options=options, height=f"{height}px", key=f"bars-{view.grouping}-{selected!r}")


def control(group, name, widget, label, default, **kwargs):
    key = f"{st.session_state.analysis[0]}:{name}:{group}"
    saved = st.session_state.chart_choices
    value = saved.get(key, default)
    if widget == st.multiselect:
        value = [item for item in value if item in kwargs["options"]]
        kwargs["default"] = value
    elif widget in (st.radio, st.selectbox):
        options = kwargs["options"]
        kwargs["index"] = options.index(value) if value in options else 0
    elif widget == st.slider:
        low, high = kwargs["min_value"], kwargs["max_value"]
        kwargs["value"] = (tuple(max(low, min(endpoint, high)) for endpoint in value) if isinstance(value, tuple)
                           else max(low, min(value, high)))
    else:
        kwargs["value"] = value
    saved[key] = widget(label, key=key, **kwargs)
    return saved[key]


def details(view: Comparison, selected: list[str], display: dict[str, str]) -> None:
    if control(view.grouping, "details", st.checkbox, "Values, denominators and eligibility", False):
        st.text(f"Observation: {view.grain}  ·  Grouping: {view.grouping or 'Whole table'}")
        st.dataframe([{
            "Calculation": name, "Operation": calc.operation, "Inputs": ", ".join(calc.inputs) or "Source rows",
            "Population": calc.population, "Unit": calc.unit, "Denominator": calc.denominator,
        } for name, calc in view.available.items()], hide_index=True)
        data: dict[str, list] = {"Group": list(display.values())}
        for name in selected:
            calc = view.available[name]
            data[name] = [calc.values[key] for key in display]
            if calc.divisors:
                data[f"{name} · denominator"] = [calc.divisors[key] for key in display]
        st.dataframe(data, hide_index=True)
        decisions = [{"Calculation": name, "Status": status, "Reason": reason}
                     for status, flags in (("Failed", view.failed), ("Unresolved", view.unresolved))
                     for name, reason in flags.items()]
        if decisions:
            st.dataframe(decisions, hide_index=True)


@st.fragment
def show_comparison(view: Comparison) -> None:
    if view.grouping is None:
        st.dataframe([{"Calculation": name, "Value": calc.values["All rows"], "Unit": calc.unit}
                      for name, calc in view.available.items()], hide_index=True)
        details(view, list(view.available), {"All rows": "All rows"})
        return
    heading = st.empty()
    labels = list(view.available)
    selected = ["Rows"]
    if len(labels) > 1:
        selected = control(view.grouping, "compare", st.multiselect, f"Compare by {view.grouping}",
                           view.defaults, options=labels, max_selections=4,
                           help="The first calculation sets rank unless levels have a natural order.") or ["Rows"]
    heading.subheader(f"{'Rows' if selected[0] == 'Rows' else 'Comparisons'} by {view.grouping}")
    order = view.rank(selected[0])
    expanded = control(view.grouping, "expanded", st.toggle, "Expand chart", False)
    display = filtered_groups(view, order)
    aligned_bars(view, selected, display, expanded)
    if any(view.available[k].peers for k in selected):
        st.caption("Dashed line · median     Shading · middle 50%     Both use all groups, including hidden ones.")
    details(view, selected, display)
