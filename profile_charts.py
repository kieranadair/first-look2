import pandas as pd
import streamlit as st
from streamlit_echarts import st_echarts

from bars import control, safe_label
from metadata_review import Review
from profiles import Profiles, brush_update, brushed_count, filtered_profiles, profiles
from relationships import relationship_keys


BRUSH_EVENT = """
function (event) {
    const axis = Number(event.parallelAxisId.replace("profile-axis-", ""));
    const model = chart.getModel().getComponent("parallelAxis", axis);
    model.option.profileIntervals = event.intervals;
    return {axis, intervals: event.intervals};
}
"""

RESTORE_BRUSH = """
function () {
    chart.getModel().eachComponent("parallelAxis", function (model) {
        const intervals = model.option.profileIntervals || [];
        if (JSON.stringify(model.activeIntervals || []) !== JSON.stringify(intervals)) {
            chart.dispatchAction({type: "axisAreaSelect", parallelAxisId: model.id, intervals}, {silent: true});
        }
    });
}
"""


def choose_grain(review: Review, section: str) -> str | None:
    options = {f"By {key}": key for key in relationship_keys(review)}
    if options:
        selected = control(section, "profile-grain", st.selectbox, "Profile grain", "Source rows",
                           options=["Source rows", *options])
        return options.get(selected)
    return None


def attribute_label(view: Profiles, name: str) -> str:
    unit = view.attributes[name].unit
    return safe_label(f"{name} ({unit})" if unit else name)


def numeric_bounds(view: Profiles, name: str, *, zero: bool = False) -> tuple[float, float]:
    values = view.data[name].dropna()
    low, high = float(values.min()), float(values.max())
    if zero:
        low, high = min(0, low), max(0, high)
    if low == high:
        if zero:
            return 0.0, 1.0
        pad = abs(low) * 0.04 or 1.0
        low, high = low - pad, high + pad
    return low, high


@st.fragment
def show_table_lens(review: Review) -> None:
    key = choose_grain(review, "lens")
    view = profiles(review, key)
    if not view.lens_supported:
        st.info("A table lens needs at least two profiles and two quantitative attributes at the same grain.")
        return
    scope = ("table-lens", key)
    selected = control(scope, "lens-columns", st.multiselect, "Quantitative columns", view.numeric[:3],
                       options=view.numeric)
    if len(selected) < 2:
        st.info("Select at least two quantitative columns for the table lens.")
        return
    sort = control(scope, "lens-sort", st.selectbox, "Sort all profiles by", "Source order",
                   options=["Source order", *(f"By {name}" for name in selected)])
    frame = view.data[selected]
    if sort != "Source order":
        descending = control(scope, "lens-descending", st.toggle, "Largest first", True)
        frame = frame.sort_values(sort[3:], ascending=not descending, kind="stable")
    if len(selected) > 5:
        first = control(scope, "lens-column-page", st.selectbox, "Columns shown", 0,
                        options=list(range(0, len(selected), 5)),
                        format_func=lambda start: f"{start + 1}–{min(start + 5, len(selected))} of {len(selected)}")
        selected = selected[first:first + 5]
    dense = control(scope, "lens-dense", st.toggle, "Compact rows", False)
    size = 40 if dense else 20
    if len(frame) > size:
        first = control((*scope, size), "lens-row-page", st.selectbox, "Profiles shown", 0,
                        options=list(range(0, len(frame), size)),
                        format_func=lambda start: f"{start + 1}–{min(start + size, len(frame))} of {len(frame)}")
        frame = frame.iloc[first:first + size]
    st.caption(f"{view.grain} · {len(view.data):,} profiles. Each column has its own scale. "
               "Sorting moves the same profiles together across every column.")
    render_lens(view, frame, selected, scope, dense)
    if control(scope, "lens-values", st.checkbox, "Inspect table lens values", False):
        st.dataframe(frame.rename_axis(key or "Data row"), hide_index=False)


def render_lens(view: Profiles, frame: pd.DataFrame, columns: list[str], scope: tuple, dense: bool) -> None:
    labels = [safe_label(str(value)) for value in frame.index]
    grids, x_axes, y_axes, titles, series = [], [], [], [], []
    step = 72 / len(columns)
    for i, field in enumerate(columns):
        left = 24 + i * step
        grids.append({"left": f"{left}%", "width": f"{step - 3}%", "top": 52, "bottom": 32})
        low, high = numeric_bounds(view, field, zero=True)
        x_axes.append({"type": "value", "gridIndex": i, "min": low, "max": high, "axisLabel": {"hideOverlap": True}})
        y_axes.append({"type": "category", "gridIndex": i, "data": labels, "inverse": True,
                       "axisLine": {"onZero": False}, "axisTick": {"show": False},
                       "axisLabel": {"show": i == 0, "interval": 0, "width": 132, "overflow": "truncate"}})
        label = attribute_label(view, field)
        titles.append({"text": label, "left": f"{left}%", "top": 8,
                       "textStyle": {"fontSize": 12, "width": 150, "overflow": "truncate"}})
        series.append({"type": "bar", "name": label, "xAxisIndex": i, "yAxisIndex": i,
                       "itemStyle": {"color": "#206F67"}, "barMaxWidth": 10 if dense else 15,
                       "data": [float(value) if pd.notna(value) else None for value in frame[field]]})
    st_echarts({
        "animation": False, "grid": grids, "xAxis": x_axes, "yAxis": y_axes, "title": titles, "series": series,
        "tooltip": {"renderMode": "richText", "trigger": "axis", "axisPointer": {"axis": "y"}},
        "axisPointer": {"link": [{"yAxisIndex": "all"}]},
    }, key=f"profile-lens-{scope!r}", height=f"{88 + (15 if dense else 25) * len(frame)}px",
        replace_merge=["grid", "xAxis", "yAxis", "series", "title"])


def filter_frame(view: Profiles, frame: pd.DataFrame, scope: tuple) -> pd.DataFrame:
    labels = {f"By {name}": name for name in view.attributes}
    selected = control(scope, "filter-attribute", st.selectbox, "Filter profiles", "All profiles",
                       options=["All profiles", *labels])
    name = labels.get(selected)
    if name is None:
        return frame
    levels = view.attributes[name].levels
    if levels is not None:
        chosen = control((*scope, name), "filter-levels", st.multiselect, "Keep levels", list(levels),
                         options=list(levels))
    else:
        values = view.data[name].dropna()
        low, high = float(values.min()), float(values.max())
        if low == high:
            chosen = (low, high)
        else:
            chosen = control((*scope, name, low, high), "filter-range", st.slider, "Keep values in range",
                             (low, high), min_value=low, max_value=high)
    return filtered_profiles(view, frame, name, chosen)


@st.fragment
def show_profiles(review: Review) -> None:
    key = choose_grain(review, "parallel")
    view = profiles(review, key)
    attributes = list(view.attributes)
    if len(attributes) < 2 or len(view.data) < 2:
        st.info("Parallel coordinates need at least two profiles and two compatible attributes.")
        return
    scope = ("parallel", key)
    categories = [name for name in attributes if name not in view.numeric]
    default = view.numeric[:2] + categories[:2] or attributes[:4]
    fields = control(scope, "parallel-axes", st.multiselect, "Profile axes", default, options=attributes)
    if view.withheld:
        with st.expander("Attributes withheld at this grain"):
            for name, reason in view.withheld.items():
                st.text(f"{name} · {reason}")
    if len(fields) < 2:
        st.info("Select at least two axes for the profile.")
        return
    complete = view.complete(fields)
    if len(complete) < 2:
        st.info("Fewer than two profiles have values on every selected axis.")
        return
    frame = filter_frame(view, complete, scope)
    st.caption(f"{view.grain} · {len(frame):,} shown of {len(complete):,} complete profiles "
               f"from {len(view.data):,} available. Filtering preserves the full axis ranges.")
    st.caption("Drag along an axis to highlight profiles while keeping peers visible. "
               "Choose All profiles to clear the local filter.")
    state = st.session_state.chart_choices
    brush_key = ("profile-brush", key, tuple(fields))
    reset_key = ("profile-reset", key, tuple(fields))
    if st.button("Clear brush", key=f"profile-clear-{st.session_state.analysis[0]}-{scope!r}"):
        state.pop(brush_key, None)
        state[reset_key] = state.get(reset_key, 0) + 1
    brushes = state.get(brush_key, {})
    if frame.empty:
        st.info("No complete profiles match the local filter.")
        return
    chart_key = (st.session_state.analysis[0], *scope, tuple(fields), state.get(reset_key, 0))
    event = render_parallel(view, frame, fields, brushes, chart_key)
    if (update := brush_update(event, len(fields))) is not None:
        dimension, intervals = update
        brushes = {**brushes, dimension: intervals}
        state[brush_key] = brushes
    if any(brushes.values()):
        st.caption(f"{brushed_count(view, frame, fields, brushes):,} of {len(frame):,} visible profiles highlighted.")


def render_parallel(view: Profiles, frame: pd.DataFrame, fields: list[str], brushes: dict[int, list[list[float]]],
                    key: tuple) -> object:
    axes = []
    for index, field in enumerate(fields):
        levels = view.attributes[field].levels
        axis = {"id": f"profile-axis-{index}", "dim": index, "name": attribute_label(view, field),
                "profileIntervals": brushes.get(index, []), "realtime": False,
                "nameTruncate": {"maxWidth": 112}, "axisLabel": {"hideOverlap": True}}
        if levels is None:
            low, high = numeric_bounds(view, field)
            axis.update({"type": "value", "min": low, "max": high})
        else:
            axis.update({"type": "category", "data": [safe_label(level) for level in levels]})
        axes.append(axis)
    values = [
        {"name": safe_label(str(identity)),
         "value": [safe_label(value) if isinstance(value, str) else float(value) for value in row]}
        for identity, *row in frame.itertuples(name=None)
    ]
    result = st_echarts({
        "animation": False, "parallel": {"top": 56, "bottom": 45, "left": 72, "right": 83},
        "parallelAxis": axes, "tooltip": {"renderMode": "richText"},
        "series": [{"type": "parallel", "data": values, "activeOpacity": 0.93, "inactiveOpacity": 0.045,
                    "lineStyle": {"color": "#206F67", "width": 1.4, "opacity": 0.22 if len(values) > 200 else 0.54}}],
    }, key=f"profile-parallel-{key!r}", height="460px", replace_merge=["series"],
        events={"axisareaselected": BRUSH_EVENT, "finished": RESTORE_BRUSH})
    return getattr(result, "chart_event", None)
