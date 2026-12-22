import streamlit as st
from streamlit_echarts import st_echarts

from comparisons import Comparison

VISIBLE_BARS = 16


def safe_label(value: str) -> str:
    return value.replace("--x_x--0_0--", "--x_x--\u200b0_0--")


def aligned_bars(view: Comparison, selected: list[str], order: list[str]) -> None:
    labels = [safe_label(value or "(empty cell)") for value in order]
    long_list = len(order) > VISIBLE_BARS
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
            "data": [calc.values[key] for key in order],
        }
        if calc.peers:
            q1, median, q3 = calc.peers
            series["markLine"] = {"silent": True, "symbol": "none", "label": {"show": False},
                                  "lineStyle": {"color": "#ad592f"}, "data": [{"xAxis": median}]}
            series["markArea"] = {"silent": True, "itemStyle": {"color": "rgba(32,111,103,0.13)"},
                                  "data": [[{"xAxis": q1}, {"xAxis": q3}]]}
        bars.append(series)
    options = {
        "title": titles, "grid": grids, "xAxis": horizontal, "yAxis": vertical, "series": bars,
        "axisPointer": {"link": [{"yAxisIndex": "all"}]},
        "tooltip": {"trigger": "axis", "renderMode": "richText", "axisPointer": {"axis": "y"}},
    }
    if long_list:
        options["dataZoom"] = [{"type": "slider", "yAxisIndex": list(range(len(selected))),
                                "right": 0, "startValue": 0, "endValue": VISIBLE_BARS - 1,
                                "zoomLock": True}]
    height = 100 + 34 * min(len(labels), VISIBLE_BARS)
    st_echarts(options=options, height=f"{height}px")


def details(view: Comparison, selected: list[str], order: list[str]) -> None:
    with st.expander("Values, denominators and eligibility"):
        st.text(f"Observation: {view.grain}  ·  Grouping: {view.grouping or 'Whole table'}")
        st.dataframe([{
            "Calculation": name, "Inputs": ", ".join(calc.inputs) or "Source rows",
            "Population": calc.population, "Unit": calc.unit, "Denominator": calc.denominator,
        } for name, calc in view.available.items()], hide_index=True)
        data: dict[str, list] = {"Group": [key or "(empty cell)" for key in order]}
        for name in selected:
            calc = view.available[name]
            data[name] = [calc.values[key] for key in order]
            if calc.divisors:
                data[f"{name} · denominator"] = [calc.divisors[key] for key in order]
        st.dataframe(data, hide_index=True)
        decisions = [{"Calculation": name, "Status": status, "Reason": reason}
                     for status, flags in (("Failed", view.failed), ("Unresolved", view.unresolved))
                     for name, reason in flags.items()]
        if decisions:
            st.dataframe(decisions, hide_index=True)


def show_comparison(view: Comparison) -> None:
    if view.grouping is None:
        st.dataframe([{"Calculation": name, "Value": calc.values["All rows"], "Unit": calc.unit}
                      for name, calc in view.available.items()], hide_index=True)
        details(view, list(view.available), ["All rows"])
        return
    st.subheader(f"Rows by {view.grouping}")
    labels = list(view.available)
    selected = ["Rows"]
    if len(labels) > 1:
        defaults = ["Rows"]
        for prefix in ("Total ", "Distinct ", "Mean ", "Valid "):
            candidate = next((k for k in labels if k.startswith(prefix) and " / " not in k), None)
            if candidate and len(defaults) < 3:
                defaults.append(candidate)
        selected = st.multiselect(f"Compare by {view.grouping}", labels, default=defaults,
                                  max_selections=3, help="The first calculation sets the rank unless levels have a natural order.") or ["Rows"]
    order = view.rank(selected[0])
    aligned_bars(view, selected, order)
    if any(view.available[k].peers for k in selected):
        st.caption("Dashed line · median across groups     Shading · middle 50% of group values")
    details(view, selected, order)
