from math import isfinite

import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from distributions import (
    Distribution, GroupedDistribution, Intervals, distributions, grouped_distributions,
)
from metadata_review import Review

INK = "#206F67"
ACCENT = "#A75029"


def render(view: Distribution, kind: str, x_axis: dict, y_axis: dict | list,
           series: list[dict], height: int = 320, *, legend: bool = False,
           square: bool = False) -> None:
    grid = ({"left": "center", "top": 15, "width": 240, "height": 240, "outerBoundsMode": "none"} if square else
            {"containLabel": True, "left": 8, "right": 20, "top": 38 if legend else 15, "bottom": 15})
    st_echarts(options={
        "animation": False, "grid": grid,
        "legend": {"show": legend, "type": "scroll", "selectedMode": False},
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
def show_distribution(view: Distribution, total: int, groupings: dict[str, GroupedDistribution]) -> None:
    st.subheader(view.field)
    if groupings:
        grouping = control(view.field, "distribution-group", st.selectbox, "Compare by", None,
                           options=[None, *groupings], format_func=lambda value: "Whole table" if value is None else f"By {value}")
        if grouping is not None:
            show_grouping(view, grouping, groupings[grouping])
            return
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
        show_distribution(view, len(review.data), grouped_distributions(review, view))


def value_axis(low: float, high: float) -> dict:
    if low == high:
        pad = abs(low) * 0.05 or 1
        low = low - pad if isfinite(low - pad) else low
        high = high + pad if isfinite(high + pad) else high
    return {"type": "value", "min": low, "max": high}


def quantile_panels(view: Distribution, grouped: GroupedDistribution) -> None:
    st.caption("Each point is a source observation. Ascending rank is shown as (rank − 0.5) / group size.")
    axis = value_axis(grouped.pooled.values[0], grouped.pooled.values[-1])
    columns = st.columns(2)
    for index, (name, group) in enumerate(grouped.groups.items()):
        with columns[index % 2]:
            st.text(f"{name} · n = {len(group.values):,}")
            render(view, f"group-ranks-{index}", {"type": "value", "min": 0, "max": 100,
                                                 "axisLabel": {"formatter": "{value}%"}},
                   axis, [{
                       "type": "scatter", "symbolSize": 5, "itemStyle": {"color": INK},
                       "data": grouped.ranked_points(name),
                       "dimensions": ["Rank position (%)", "Value", "Data row"],
                       "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
                       "markLine": {"silent": True, "symbol": "none", "label": {"show": False},
                                    "data": [{"yAxis": q} for q in sorted(set(group.quartiles))]},
                   }], height=235)


def group_polygons(view: Distribution, grouping: str, grouped: GroupedDistribution) -> None:
    count = grouped.pooled.default_bins
    if grouped.pooled.max_bins > 2:
        count = control((view.field, grouping), "group-bins", st.slider, "Shared equal-width intervals",
                        count, min_value=2, max_value=grouped.pooled.max_bins)
    intervals, frequencies = grouped.frequencies(count)
    midpoints = intervals.midpoints
    x_axis = value_axis(grouped.pooled.values[0], grouped.pooled.values[-1])
    y_axis = {"type": "value", "min": 0, "max": 100, "axisLabel": {"formatter": "{value}%"}}
    series = [{"type": "line", "name": f"{name} (n = {len(grouped.groups[name].values):,})",
               "data": list(zip(midpoints, values)), "dimensions": ["Midpoint", "Within-group %"]}
              for name, values in frequencies.items()]
    st.caption("Percent of each group in shared intervals. Intervals include their lower edge, "
               "and the last also includes its upper edge.")
    if len(series) <= 6:
        render(view, "group-polygons", x_axis, y_axis, series, legend=True)
    else:
        columns = st.columns(2)
        for index, line in enumerate(series):
            with columns[index % 2]:
                st.text(line["name"])
                render(view, f"group-polygon-{index}", x_axis, y_axis, [line], height=235)


def group_boxes(view: Distribution, grouped: GroupedDistribution) -> None:
    names, boxes, unsupported = [], [], []
    outside: list[list[float]] = []
    for name, group in grouped.groups.items():
        if (box := group.box) is None:
            unsupported.append(name)
            continue
        names.append(name)
        boxes.append(list(box))
        outside.extend([obs.value, len(names) - 1, obs.row]
                       for obs in group.observations if box.outside(obs.value))
    if unsupported:
        st.text("No box for " + ", ".join(unsupported) + ". A box needs at least four values "
                "and a nonzero interquartile range. See Detailed quantiles for these groups.")
    st.caption("Boxes cover Q1–Q3 with a median line. Whiskers end at observed values within "
               "1.5 × IQR of the quartiles. Orange points lie outside the whiskers.")
    render(view, "group-boxes", value_axis(grouped.pooled.values[0], grouped.pooled.values[-1]), {"type": "category", "data": names, "inverse": True}, [
        {"type": "boxplot", "data": boxes, "itemStyle": {"borderColor": INK}},
        {"type": "scatter", "data": outside, "itemStyle": {"color": ACCENT},
         "dimensions": ["Value", "Group", "Data row"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]}},
    ], height=max(200, 34 * len(names) + 70))


def compare_pair(view: Distribution, grouping: str, grouped: GroupedDistribution) -> None:
    eligible = grouped.pair_groups
    selectors = st.columns(2)
    with selectors[0]:
        first = control((view.field, grouping), "pair-first", st.selectbox, "First group (X)", eligible[0],
                        options=eligible)
    with selectors[1]:
        others = grouped.pair_partners(first)
        second = control((view.field, grouping), "pair-second", st.selectbox, "Second group (Y)", others[0],
                         options=others)

    points = grouped.matched_percentiles(first, second)
    st.caption(f"{first} · n = {len(grouped.groups[first].values):,}  |  "
               f"{second} · n = {len(grouped.groups[second].values):,}. "
               "Linear interpolation at shared percentiles. P0 and P100 are observed extremes.")
    axis = value_axis(min(points[0].first, points[0].second), max(points[-1].first, points[-1].second))
    low, high = axis["min"], axis["max"]
    qq, difference = st.columns(2)
    with qq:
        st.markdown("**Q–Q · first group on X, second on Y**")
        render(view, "group-qq", axis, axis, [
            {"type": "line", "silent": True, "symbol": "none", "data": [[low, low], [high, high]],
             "lineStyle": {"type": "dashed", "color": "#888"}},
            {"type": "scatter", "data": [[a, b, p] for p, a, b in points],
             "dimensions": ["First value", "Second value", "Percentile"],
             "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]}, "itemStyle": {"color": INK}},
        ], height=295, square=True)
    with difference:
        st.markdown("**Percentile difference · second minus first**")
        render(view, "group-difference", {"type": "value", "min": 0, "max": 100,
                                          "axisLabel": {"formatter": "{value}%"}},
               {"type": "value"}, [{
                   "type": "scatter", "data": [[point.percentile, point.difference] for point in points], "itemStyle": {"color": INK},
                   "dimensions": ["Percentile", "Difference"], "markLine": {"silent": True, "symbol": "none",
                   "label": {"show": False}, "data": [{"yAxis": 0}]},
               }], height=295)

    st.markdown("**Matching quantile strips**")
    st.caption("Each connector joins the same percentile in both groups.")
    connectors: list[list[float | None]] = []
    for percentile, a, b in points:
        connectors.extend([[a, 0, percentile], [b, 1, percentile], [None, None, None]])
    render(view, "group-strips", axis, {"type": "category", "data": [first, second]}, [
        {"type": "line", "silent": True, "symbol": "none", "data": connectors,
         "encode": {"x": 0, "y": 1}, "lineStyle": {"color": "#888", "opacity": 0.55, "width": 1}},
        {"type": "scatter", "data": [point for point in connectors if point[0] is not None],
         "dimensions": ["Value", "Group", "Percentile"], "encode": {"x": 0, "y": 1, "tooltip": [2, 0]},
         "label": {"show": True, "position": "top", "formatter": "P{@Percentile}"},
         "labelLayout": {"hideOverlap": True}, "itemStyle": {"color": INK}},
    ], height=175)
    if control((view.field, grouping), "group-pair-data", st.checkbox, "Inspect matching percentiles", False):
        st.dataframe({"Percentile": [p for p, _, _ in points], "First value": [a for _, a, _ in points],
                      "Second value": [b for _, _, b in points], "Second − first": [point.difference for point in points]},
                     hide_index=True)


def show_grouping(view: Distribution, grouping: str, grouped: GroupedDistribution) -> None:
    st.caption(f"{view.unit} · {view.grain} · {len(grouped.groups):,} groups with finite observations")
    charts = {"Detailed quantiles": lambda: quantile_panels(view, grouped)}
    if grouped.pooled.max_bins:
        charts["Frequency polygons"] = lambda: group_polygons(view, grouping, grouped)
    else:
        st.caption("Frequency polygons need a range that can be divided into distinct intervals.")
    if any(group.box for group in grouped.groups.values()):
        charts["Grouped boxes"] = lambda: group_boxes(view, grouped)
    else:
        st.caption("Boxes need at least four values and a nonzero interquartile range within a group.")
    if grouped.pair_groups:
        charts["Matching percentiles"] = lambda: compare_pair(view, grouping, grouped)
    else:
        st.caption("Matching percentiles need two groups with at least two observations each "
                   "and a finite combined range.")
    mode = control((view.field, grouping), "group-chart", st.radio, "Grouped view", "Detailed quantiles",
                   options=list(charts), horizontal=True)
    charts[mode]()
