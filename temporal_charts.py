import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from metadata_review import Review
from temporal import PeriodDistributions, period_distributions
from time_series import item_fields, time_measures


def render_period_distributions(view: PeriodDistributions, scope: tuple) -> None:
    samples = [sample for group in view.groups.values() for sample in group.values()]
    low = min(sample.values[0] for sample in samples)
    high = max(sample.values[-1] for sample in samples)
    axis = {"type": "value", "scale": True}
    if low < high:
        axis.update({"min": low, "max": high})
    first = samples[0]
    st.caption(f"{first.field} · {first.unit} · {first.grain} observations. "
               "Boxes use inclusive quartiles and observed whiskers within 1.5 IQR. "
               "Medians connect across adjacent periods with at least four values each. "
               "Dots show observations outside whiskers or in periods without a box.")
    for label, group in view.groups.items():
        if len(view.groups) > 1:
            st.markdown(f"**{label}**")
        boxes: list[list] = []
        dots: list[list] = []
        medians: list[list] = []
        for period in view.periods:
            sample = group.get(period)
            box = sample.box if sample else None
            count = len(sample.observations) if sample else 0
            if box:
                boxes.append([period, *box, count])
            if sample:
                dots.extend([period, observation.value, observation.row] for observation in sample.observations
                            if box is None or box.outside(observation.value))
            medians.append([period, sample.quartiles[1] if sample and count >= 4 else None, count])
        series = [
            {"name": "Distribution", "type": "boxplot", "data": boxes,
             "dimensions": ["Period", "Low whisker", "Q1", "Median", "Q3", "High whisker", "Count"],
             "encode": {"x": 0, "y": [1, 2, 3, 4, 5], "tooltip": [0, 1, 2, 3, 4, 5, 6]},
             "itemStyle": {"color": "#DCEBE9", "borderColor": "#206F67"}},
            {"name": "Observation", "type": "scatter", "data": dots, "symbolSize": 5,
             "dimensions": ["Period", "Value", "Data row"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
             "itemStyle": {"color": "#206F67"}},
            {"name": "Median", "type": "line", "data": medians, "connectNulls": False,
             "dimensions": ["Period", "Median", "Count"], "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]},
             "itemStyle": {"color": "#A75029"}, "z": 5},
        ]
        st_echarts({
            "animation": False,
            "grid": {"left": 8, "right": 24, "top": 18, "bottom": 46, "containLabel": True},
            "xAxis": {"type": "category", "data": view.periods, "axisLabel": {"hideOverlap": True}},
            "yAxis": axis, "tooltip": {"renderMode": "richText"},
            "dataZoom": [{"type": "slider", "filterMode": "none"}] if len(view.periods) > 12 else [],
            "series": series,
        }, key=f"period-distribution-{(*scope, view.grain, label)!r}", height="320px")
    if control(scope, "samples", st.checkbox, "Inspect period samples", False):
        st.dataframe([
            {"Item": label, "Period": period,
             "Valid observations": len(group[period].observations) if period in group else 0}
            for label, group in view.groups.items() for period in view.periods
        ], hide_index=True)


def show_period_distributions(review: Review, date: str, field: str, *,
                              grouping: str | None = None, item: str | None = None,
                              preferred_grain: str | None = None, section: str) -> None:
    scope = (section, date, field, grouping, item, preferred_grain)
    view = period_distributions(review, date, field, grouping=grouping, item=item)
    if view.grains:
        default = preferred_grain if preferred_grain in view.grains else view.grains[0]
        grain = control(scope, "distribution-grain", st.selectbox, "Distribution period", default,
                        options=list(view.grains), format_func=str.capitalize) if len(view.grains) > 1 else default
        if grain != view.grain:
            view = period_distributions(review, date, field, grouping=grouping, item=item, grain=grain)
    if view.reason:
        st.info(view.reason)
        return
    render_period_distributions(view, scope)


@st.fragment
def show_grouped_period_distributions(review: Review) -> None:
    dates = [field for field in review.data if review.get("Role", field).value == "time"]
    date = control("measure-periods", "date", st.selectbox, "Date field", dates[0], options=dates)
    measures = time_measures(review, date)
    if not measures:
        st.info("Period distributions need a reviewed row-level measurement.")
        return
    field = control(date, "period-measure", st.selectbox, "Measure", measures[0], options=measures)
    groups = [group for group in item_fields(review) if review.data[group].nunique() >= 2]
    group = control(date, "distribution-group", st.selectbox, "Compare by", groups[0] if groups else None,
                    options=[None, *groups], format_func=lambda name: "Whole table" if name is None else name)
    show_period_distributions(review, date, field, grouping=group, section="measures")
