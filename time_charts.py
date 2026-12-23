import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from metadata_review import Review
from temporal import moving_average, moving_window_limit, variability_references
from temporal_charts import show_period_distributions
from time_comparison import series_choices
from time_pattern_charts import show_time_patterns
from time_series import TimeSeries, chart_date, item_fields, item_labels, time_series


@st.fragment
def show_time(review: Review) -> None:
    dates = [name for name in review.data if review.get("Role", name).value == "time"]
    if not dates:
        st.info("No time field is established. Check field roles in metadata review.")
        return
    date = control("time", "date", st.selectbox, "Date field", dates[0], options=dates)
    grouping = control(date, "time-grouping", st.selectbox, "Identify items by", None,
                       options=[None, *item_fields(review)],
                       format_func=lambda name: "Whole table" if name is None else f"By {name}")
    item = None
    if grouping:
        options = item_labels(review, grouping)
        if not options:
            st.info("The item field has no observed identities.")
            return
        item = control((date, grouping), "time-item", st.selectbox, "Item", options[0], options=options)
    choices = series_choices(review, date, grouping)
    selected = control((date, grouping), "time-measure", st.selectbox, "Measure", next(iter(choices)),
                       options=list(choices))
    spec = choices[selected]
    view = time_series(review, date, grouping, item, spec.field, operation=spec.operation)
    if len(view.grains) > 1:
        grain = control((date, grouping, spec), "time-grain", st.selectbox, "Period", view.grains[0],
                        options=list(view.grains), format_func=str.capitalize)
        if grain != view.grain:
            view = time_series(review, date, grouping, item, spec.field, grain, operation=spec.operation)
    if view.reason:
        st.info(view.reason)
    if view.excluded:
        st.caption(f"{view.excluded:,} rows for this item have missing or unusable dates.")
    scope = (date, grouping, item, spec)
    show_observed_series(view, scope)
    if control(scope, "time-patterns", st.toggle, "Explore cycles and dense periods", False):
        show_time_patterns(review, date, grouping, item, spec, selected)
    if spec.field is not None and spec.operation != "distinct":
        st.subheader("Distributions by period")
        show_period_distributions(review, date, spec.field, grouping=grouping, item=item,
                                  preferred_grain=view.grain, section="time")


def show_observed_series(view: TimeSeries, scope: tuple) -> None:
    if view.mode == "none" and not view.points:
        return
    if view.grain:
        st.caption(f"{view.unit} · {view.grain.capitalize()} periods. Gaps break the line. "
                   "Open markers indicate confirmed zero activity. The first and last periods may be partial.")
    else:
        st.caption(f"{view.unit} · Recorded time positions. Times with an offset are displayed in UTC.")
    values = [[chart_date(point.date), point.value, point.status] for point in view.points]
    series: list[dict] = [{"name": "Actual values", "type": "line" if view.mode == "line" else "scatter",
               "data": values, "symbolSize": 7, "connectNulls": False, "showSymbol": True,
               "dimensions": ["Date", "Value", "Coverage"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
               "itemStyle": {"color": "#206F67"}}]
    zeros = [row for row in values if row[2] == "Zero activity"]
    if zeros:
        series.append({"type": "scatter", "data": zeros, "symbol": "emptyCircle", "symbolSize": 9, "z": 5,
                       "dimensions": ["Date", "Value", "Coverage"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
                       "itemStyle": {"color": "#206F67"}})
        series[0]["data"] = [{"value": row, "symbol": "none"} if row[2] == "Zero activity" else row for row in values]
    overlay_scope = (*scope, view.grain)
    limit = moving_window_limit(view)
    window = None
    if limit >= 2:
        window = control(overlay_scope, "moving-window", st.selectbox, "Moving average", None,
                         options=[None, *range(2, limit + 1)],
                         format_func=lambda length: f"Trailing {length} {view.grain}s" if length else "Off")
    elif view.grain:
        st.caption("A moving average needs at least two consecutive usable periods.")
    if window:
        smoothed = moving_average(view, window)
        series.append({"name": "Moving average", "type": "line", "connectNulls": False, "symbolSize": 5,
                       "data": [[chart_date(point.date), value] for point, value in zip(view.points, smoothed)],
                       "itemStyle": {"color": "#A75029"}})
        st.caption("Each moving average uses a full trailing window. A gap starts a new window.")
    references = variability_references(view)
    if references and control(overlay_scope, "variability", st.checkbox, "Show low, mean and high", False):
        labels: dict[float, list[str]] = {}
        for label, value in references.items():
            labels.setdefault(value, []).append(label)
        series[0]["markLine"] = {
            "silent": True, "symbol": "none", "label": {"formatter": "{b} · {c}"},
            "lineStyle": {"color": "#686D73", "type": "dashed"},
            "data": [{"name": " / ".join(names), "yAxis": value} for value, names in labels.items()],
        }
        st.caption("References use all usable values at the selected grain. Zooming keeps the reference span.")
    if view.mode != "none":
        st_echarts({
            "animation": False, "useUTC": True,
            "grid": {"left": 8, "right": 25, "top": 36 if window else 25, "bottom": 42, "containLabel": True},
            "legend": {"show": bool(window), "data": ["Actual values", "Moving average"], "selectedMode": False},
            "xAxis": {"type": "time"}, "yAxis": {"type": "value", "scale": True},
            "tooltip": {"renderMode": "richText"},
            "dataZoom": [{"type": "slider", "filterMode": "none"}], "series": series,
        }, height="390px", key=f"time-chart-{overlay_scope!r}", replace_merge=["series"])
    if control(scope, "time-data", st.checkbox, "Inspect period coverage", False):
        table = {"Date": [point.date for point in view.points], "Value": [point.value for point in view.points],
                 "Coverage": [point.status for point in view.points]}
        if view.grain:
            table["Period starting"] = [point.period or point.date for point in view.points]
        st.dataframe(table, hide_index=True)
