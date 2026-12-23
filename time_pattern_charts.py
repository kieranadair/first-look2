import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from metadata_review import Review
from time_comparison import SeriesSpec
from time_patterns import (
    CalendarHeatmap, CyclePosition, Horizon, calendar_heatmap, horizon_profile, pattern_series, recurring_cycles,
)


HORIZON_COLORS = {
    1: ("#8BC5BD", "#438D85", "#155D56"),
    -1: ("#F0BD9D", "#C77954", "#943F2D"),
}


def page_options(labels: list[str], size: int) -> dict[str, list[str]]:
    pages = [labels[start:start + size] for start in range(0, len(labels), size)]
    return {f"{page[0]} to {page[-1]}" if len(page) > 1 else page[0]: page for page in pages}


def render_heatmap(heatmap: CalendarHeatmap, unit: str, scope: tuple) -> None:
    hourly = heatmap.grain == "hour"
    pages = page_options(heatmap.columns, 31 if hourly else 18)
    page = control(scope, "heatmap-range", st.selectbox, "Heatmap range", next(iter(pages)),
                   options=list(pages)) if len(pages) > 1 else next(iter(pages))
    columns = pages[page]
    labels = [f"{row:02d}:00" if hourly else str(row) for row in heatmap.rows]
    observed, gaps, outside = [], [], []
    for column in columns:
        for y, row in enumerate(heatmap.rows):
            point = heatmap.cell(column, row)
            if point.value is not None:
                observed.append([column, labels[y], point.value, point.status])
            elif point.status in ("No such calendar day", "Outside observed span"):
                outside.append([column, labels[y], 0, point.status])
            else:
                gaps.append([column, labels[y], 0, point.status])
    values = [point.value for point in heatmap.points.values() if point.value is not None]
    low, high = min(values), max(values)
    st.caption(f"{unit} per {heatmap.grain}. Blue-green encodes values, including zero. "
               "Gray marks missing values. White marks cells outside the observed span or calendar.")
    if hourly:
        st.caption("Hours use the recorded clock for unzoned timestamps and UTC for zoned timestamps.")
    series = [
        {"name": unit, "type": "heatmap", "data": observed,
         "dimensions": ["Period", "Position", unit, "Coverage"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2, 3]}},
        {"name": "Coverage gap", "type": "heatmap", "data": gaps,
         "itemStyle": {"color": "#D2D5D7"},
         "dimensions": ["Period", "Position", "Placeholder", "Coverage"],
         "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 3]}},
        {"name": "Outside domain", "type": "heatmap", "data": outside,
         "itemStyle": {"color": "#FFFFFF", "borderColor": "#E6E8E9", "borderWidth": 1},
         "dimensions": ["Period", "Position", "Placeholder", "Coverage"],
         "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 3]}},
    ]
    st_echarts({
        "animation": False, "grid": {"left": 62, "right": 20, "top": 14, "bottom": 88},
        "xAxis": {"type": "category", "data": columns, "axisLabel": {"hideOverlap": True}},
        "yAxis": {"type": "category", "data": labels, "inverse": True,
                  "name": "Hour" if hourly else "Day", "nameLocation": "middle", "nameGap": 48},
        "tooltip": {"renderMode": "richText", "trigger": "item"},
        "visualMap": {"type": "continuous", "dimension": 2, "seriesIndex": 0, "min": low,
                      "max": high if high > low else low + 1, "calculable": False,
                      "orient": "horizontal", "left": "center", "bottom": 8,
                      "inRange": {"color": ["#E0F1EA", "#78B6AA", "#155D56"]}},
        "series": series,
    }, key=f"heatmap-{scope!r}", height="490px", replace_merge=["series", "xAxis", "visualMap"])


def render_cycle(groups: list[CyclePosition], unit: str, scope: tuple) -> None:
    labels = [group.label for group in groups]
    start = control(scope, "cycle-start", st.selectbox, "Start cycle at", labels[0], options=labels)
    split = labels.index(start)
    groups = groups[split:] + groups[:split]
    st.markdown("**Average cycle**")
    st.caption(f"{unit}. Each usable period contributes equally to its position’s mean. Confirmed zeros count.")
    st_echarts({
        "animation": False, "grid": {"left": 62, "right": 24, "top": 14, "bottom": 42},
        "xAxis": {"type": "category", "data": [group.label for group in groups], "axisLabel": {"hideOverlap": True}},
        "yAxis": {"type": "value", "scale": True}, "tooltip": {"renderMode": "richText"},
        "series": [{"type": "line", "connectNulls": False, "itemStyle": {"color": "#206F67"},
                    "dimensions": ["Position", "Mean", "Usable periods"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
                    "data": [[group.label, group.average, group.count] for group in groups]}],
    }, key=f"average-cycle-{scope!r}", height="250px", replace_merge=["series", "xAxis"])
    st.markdown("**Progression within each position**")
    st.caption("Each group runs in date order. Gray lines mark group means, and gaps break the series.")
    points: list[list] = []
    references: list[list] = []
    sections: list[list[dict]] = []
    for group in groups:
        if not group.points:
            continue
        first = len(points)
        for point in group.points:
            position = len(points)
            points.append([position, point.value, point.date, point.status])
        sections.append([{"name": group.label, "xAxis": first - 0.5}, {"xAxis": len(points) - 0.5}])
        references.extend([[first - 0.4, group.average], [len(points) - 0.6, group.average],
                           [len(points) - 0.5, None]])
        points.append([len(points), None, "", ""])
    st_echarts({
        "animation": False, "grid": {"left": 62, "right": 24, "top": 34, "bottom": 40},
        "xAxis": {"type": "value", "min": -0.5, "max": len(points) - 1,
                  "axisLabel": {"show": False}, "axisTick": {"show": False}, "splitLine": {"show": False}},
        "yAxis": {"type": "value", "scale": True}, "tooltip": {"renderMode": "richText"},
        "dataZoom": [{"type": "slider", "filterMode": "none", "bottom": 4}],
        "series": [
            {"name": "Group mean", "type": "line", "connectNulls": False, "symbol": "none",
             "data": references, "silent": True, "lineStyle": {"type": "dashed", "color": "#6C7478"}},
            {"name": "Period value", "type": "line", "connectNulls": False, "symbolSize": 4,
             "data": points, "itemStyle": {"color": "#206F67"},
             "dimensions": ["Position", unit, "Date", "Coverage"], "encode": {"x": 0, "y": 1, "tooltip": [2, 1, 3]},
             "markArea": {"silent": True, "itemStyle": {"color": "rgba(27,85,77,0.06)", "borderColor": "#D2D5D7",
                                                        "borderWidth": 1},
                          "label": {"position": "top", "fontSize": 10}, "data": sections}},
        ],
    }, key=f"cycle-progression-{scope!r}", height="320px", replace_merge=["series"])


def render_horizon(profiles: dict[str, Horizon], scope: tuple, *, comparable: bool = False) -> None:
    first = next(iter(profiles.values()))
    dates = [point.period or point.date for point in first.view.points]
    pages = page_options(dates, 240)
    page = control(scope, "horizon-range", st.selectbox, "Horizon range", next(iter(pages)),
                   options=list(pages)) if len(pages) > 1 else next(iter(pages))
    periods = pages[page]
    labels = [period.replace("T", " ")[:16 if first.view.grain == "hour" else 10] for period in periods]
    visible = set(periods)
    full_width = max(profile.width for profile in profiles.values())
    grids, x_axes, y_axes, titles, series = [], [], [], [], []
    st.caption("Teal is above the series mean. Terracotta is below it. Three bands show increasing departures. "
               "Each period occupies one column, and missing periods leave gaps. Hover for the original value.")
    if len(profiles) > 1:
        st.caption("Band widths are shared across rows." if comparable else "Each row has its own band width.")
    for row, (name, profile) in enumerate(profiles.items()):
        if comparable:
            profile = Horizon(profile.baseline, full_width, profile.view)
        top = row * 104
        titles.append({"text": name, "subtext": f"Mean {profile.baseline:.4g} · bands of {profile.width:.4g} {profile.view.unit}",
                       "left": 32, "top": top, "itemGap": 1, "textStyle": {"fontSize": 13}})
        grids.append({"left": 32, "right": 30, "top": top + 36, "height": 63})
        x_axes.append({"type": "category", "gridIndex": row, "data": labels,
                       "axisLabel": {"show": row == len(profiles) - 1, "hideOverlap": True}})
        y_axes.append({"type": "value", "gridIndex": row, "min": 0, "max": profile.width, "show": False})
        points = [point for point in profile.view.points if (point.period or point.date) in visible]
        for sign, colors in HORIZON_COLORS.items():
            for band, color in enumerate(colors):
                series.append({
                    "name": name, "type": "bar", "xAxisIndex": row, "yAxisIndex": row, "z": band + 2,
                    "barGap": "-100%", "barCategoryGap": "0%", "itemStyle": {"color": color},
                    "tooltip": {"show": sign == 1 and band == 0},
                    "dimensions": ["Period", "Band height", "Value", "Deviation", "Source date", "Coverage"],
                    "encode": {"x": 0, "y": 1, "tooltip": [0, 2, 3, 4, 5]},
                    "data": [[(point.period or point.date).replace("T", " ")[:16 if profile.view.grain == "hour" else 10],
                              profile.band(point, sign, band),
                              point.value, point.value - profile.baseline if point.value is not None else None,
                              point.date, point.status] for point in points],
                })
    st_echarts({
        "animation": False, "useUTC": True, "grid": grids, "xAxis": x_axes, "yAxis": y_axes,
        "title": titles, "series": series, "tooltip": {"renderMode": "richText", "trigger": "axis"},
        "axisPointer": {"link": [{"xAxisIndex": "all"}]},
    }, key=f"horizon-{scope!r}", height=f"{len(profiles) * 104 + 35}px",
        replace_merge=["series", "grid", "xAxis", "yAxis", "title"])


def show_time_patterns(review: Review, date: str, grouping: str | None, item: str | None, spec: SeriesSpec,
                       label: str) -> None:
    view = pattern_series(review, date, grouping, item, spec.field, operation=spec.operation)
    scope: tuple = (date, grouping, item, spec)
    if len(view.grains) > 1:
        grain = control(scope, "pattern-grain", st.selectbox, "Pattern period", view.grains[0],
                        options=list(view.grains), format_func=str.capitalize)
        if grain != view.grain:
            view = pattern_series(review, date, grouping, item, spec.field, grain, operation=spec.operation)
    scope += (view.grain,)
    cycles = recurring_cycles(view)
    heatmap = calendar_heatmap(view)
    horizon = horizon_profile(view)
    choices = []
    if cycles:
        choices.append("Recurring cycle")
    if heatmap.columns:
        choices.append("Calendar heatmap")
    if horizon:
        choices.append("Horizon chart")
    if not choices:
        st.info(view.reason or "This grain has too few repeated positions or dated values for these views.")
        return
    choice = control(scope, "pattern-view", st.radio, "Time pattern", choices[0], options=choices, horizontal=True)
    if choice == "Recurring cycle":
        cycle = control(scope, "cycle-group", st.selectbox, "Recurring position", next(iter(cycles)), options=list(cycles))
        exposure = review.get("Exposure", date).value
        st.caption(f"Exposure · {exposure}" if exposure else
                   "Exposure duration is unconfirmed. The first and last periods may be partial.")
        render_cycle(cycles[cycle], view.unit, (*scope, cycle))
    elif choice == "Calendar heatmap":
        render_heatmap(heatmap, view.unit, scope)
    elif horizon:
        render_horizon({label: horizon}, scope)
