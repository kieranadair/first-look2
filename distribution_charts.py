import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from distributions import Distribution, Intervals, distributions
from metadata_review import Review

INK = "#206F67"
ACCENT = "#A75029"


def render(view: Distribution, kind: str, x_axis: dict, y_axis: dict | list,
           series: list[dict], height: int = 320) -> None:
    st_echarts(options={
        "animation": False, "grid": {"containLabel": True, "left": 8, "right": 20,
                                     "top": 15, "bottom": 15},
        "tooltip": {"renderMode": "richText"},
        "xAxis": x_axis, "yAxis": y_axis, "series": series,
    }, height=f"{height}px", key=f"distribution-{kind}-{view.field}", replace_merge=["series", "yAxis"])


def quantile_plot(view: Distribution) -> None:
    st.markdown("**Quantiles · value by ascending rank**")
    points = [[rank, obs.value, obs.row] for rank, obs in enumerate(view.observations, 1)]
    guides = [{"yAxis": q} for q in sorted(set(view.quartiles))]
    render(view, "rank", {"type": "value", "scale": True, "minInterval": 1},
           {"type": "value", "scale": True}, [{
               "type": "scatter", "symbolSize": 5, "itemStyle": {"color": INK},
               "dimensions": ["Rank", "Value", "Data row"], "data": points,
               "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
               "markLine": {"silent": True, "symbol": "none", "label": {"show": False},
                            "lineStyle": {"color": ACCENT}, "data": guides},
           }])


def interval_plot(view: Distribution) -> Intervals:
    mode = control(view.field, "distribution-shape", st.radio, "Interval summary", "Histogram",
                   options=["Histogram", "Frequency polygon"], horizontal=True)
    count = view.default_bins
    if view.max_bins > 2:
        count = control(view.field, "distribution-bins", st.slider, "Equal-width intervals",
                        count, min_value=2, max_value=view.max_bins)
    bins = view.intervals(count)
    midpoints = [f"{x:.8g}" for x in bins.midpoints]
    if len(set(midpoints)) < count:
        midpoints = [str(x) for x in bins.midpoints]
    histogram = mode == "Histogram"
    render(view, "shape", {"type": "category", "data": midpoints, "boundaryGap": True,
                           "axisLabel": {"hideOverlap": True}},
           {"type": "value", "minInterval": 1, "min": 0}, [{
               "type": "bar" if histogram else "line", "name": "Count",
               "data": bins.counts, "barWidth": "100%", "itemStyle": {"color": INK},
           }], height=252)
    width = bins.edges[1] - bins.edges[0]
    st.caption(f"Counts at interval midpoints · width {width:.6g}. Each interval includes "
               "its lower edge. Only the last includes its upper edge.")
    return bins


def strip_plot(view: Distribution) -> None:
    st.markdown("**Individual observations**")
    box = view.box
    overlay = box and control(view.field, "distribution-box", st.toggle, "Show box and whiskers", False)
    hide = False
    series = []
    if overlay and box:
        st.caption(f"Whiskers end at observed values {box.low:g} and {box.high:g} within 1.5 × IQR "
                   "of the quartiles. Orange points lie outside these limits.")
        if box.outside(view.values[0]) or box.outside(view.values[-1]):
            hide = control(view.field, "distribution-outliers", st.toggle, "Hide outside points on this strip", False)
        series.append({"type": "boxplot", "yAxisIndex": 1, "data": [list(box)],
                       "itemStyle": {"color": "rgba(32,111,103,0.12)", "borderColor": INK}})
    elif not box:
        st.caption("A box needs at least four observations and a nonzero interquartile range.")

    points, outside = [], []
    for obs in view.observations:
        point = [obs.value, (obs.row * 0.61803398875) % 1, obs.row]
        if overlay and box and box.outside(obs.value):
            if not hide:
                outside.append(point)
        else:
            points.append(point)
    for data, color in [(points, INK), (outside, ACCENT)]:
        if data:
            series.append({"type": "scatter", "symbolSize": 5, "z": 4,
                           "itemStyle": {"color": color}, "data": data,
                           "dimensions": ["Value", "Offset", "Data row"],
                           "encode": {"x": 0, "y": 1, "tooltip": [0, 2]}})
    render(view, "strip", {"type": "value", "scale": True}, [
        {"type": "value", "show": False, "min": 0, "max": 1},
        {"type": "category", "show": False, "data": [""]},
    ], series, height=158)
    st.caption(f"{len(points) + len(outside):,} of {len(view.observations):,} observations shown. "
               "Horizontal position shows the measured value. Vertical offsets separate overlapping points.")


@st.fragment
def show_distribution(view: Distribution, total: int) -> None:
    st.subheader(view.field)
    n = len(view.values)
    st.caption(f"{view.unit} · {view.grain} · {n:,} of {total:,} rows with finite values")
    bins = None
    if view.max_bins:
        detail, summary = st.columns(2)
        with detail:
            quantile_plot(view)
        with summary:
            bins = interval_plot(view)
    else:
        quantile_plot(view)
        st.caption("The observed range is too narrow to divide into distinct intervals.")
    q1, median, q3 = view.quartiles
    st.caption(f"Q1 {q1:.6g} · Median {median:.6g} · Q3 {q3:.6g} · Linear interpolation. "
               "Equal observations keep source order.")
    strip_plot(view)
    if control(view.field, "distribution-data", st.checkbox, "Inspect ranks and intervals", False):
        st.dataframe({"Rank": list(range(1, n + 1)), "Value": view.values,
                      "Data row": [item.row for item in view.observations]}, hide_index=True)
        if bins:
            st.dataframe({"Lower": bins.edges[:-1], "Upper": bins.edges[1:],
                          "Midpoint": bins.midpoints, "Count": bins.counts}, hide_index=True)


def show_measures(review: Review) -> None:
    views = distributions(review)
    aggregation = review.get("Source aggregation").value
    if aggregation:
        st.text(f"Source aggregation · {aggregation}")
    for field in review.data:
        if review.get("Role", field).value == "number" and review.get("Repeated aggregate", field).value == "yes":
            st.text(f"{field} · Repeated aggregate, excluded from row-level distributions.")
    if not views:
        st.info("No eligible row-level measurements. Check field roles in Review metadata.")
    for view in views.values():
        st.divider()
        show_distribution(view, len(review.data))
