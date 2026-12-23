import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from category_changes import CategoryChanges, category_changes
from metadata_review import Review
from time_series import item_fields, time_measures


def render(view: CategoryChanges, items: list[str], periods: list[str], shares: bool,
           key: str, zoom: bool = False) -> None:
    options = {
        "animation": False,
        "grid": {"left": 12, "right": 18, "top": 38, "bottom": 44 if zoom else 22, "containLabel": True},
        "legend": {"type": "scroll", "selectedMode": False},
        "tooltip": {"renderMode": "richText"},
        "xAxis": {"type": "category", "data": [display_period(p, view.grain) for p in periods],
                  "axisLabel": {"hideOverlap": True}},
        "yAxis": {"type": "value", "scale": True, **({"axisLabel": {"formatter": "{value}%"}} if shares else {})},
        "series": [{"name": item, "type": "line", "showSymbol": True, "symbol": "circle", "symbolSize": 7,
                    "connectNulls": False,
                    "data": [{"value": point.value, "symbol": "emptyCircle"} if point.status == "Zero activity"
                             else point.value for point in view.points(item, periods, shares=shares)]}
                   for item in items],
    }
    if zoom:
        options["dataZoom"] = [{"type": "slider", "filterMode": "none"}]
    st_echarts(options, key=key, height="370px")


def display_period(period: str, grain: str | None) -> str:
    if grain == "hour":
        return period[:16].replace("T", " ")
    if grain == "month":
        return period[:7]
    if grain == "year":
        return period[:4]
    return period[:10]


@st.fragment
def show_category_changes(review: Review) -> None:
    dates = [name for name in review.data if review.get("Role", name).value == "time"]
    groups = [name for name in item_fields(review) if review.data[name].nunique() >= 2]
    if not dates or not groups:
        st.info("Comparing changes needs a time field and at least two identified items.")
        return
    date = control("category-changes", "date", st.selectbox, "Date field", dates[0], options=dates)
    group = control(date, "change-group", st.selectbox, "Identify items by", groups[0], options=groups)
    measures = time_measures(review, date)
    field = control((date, group), "change-measure", st.selectbox, "Measure", None,
                    options=[None, *measures], format_func=lambda name: "Row count" if name is None else f"Value of {name}")
    view = category_changes(review, date, group, field)
    scope = (date, group, field)
    if len(view.grains) > 1:
        grain = control(scope, "change-grain", st.selectbox, "Period", view.grains[0],
                        options=list(view.grains), format_func=str.capitalize)
        if grain != view.grain:
            view = category_changes(review, date, group, field, grain)
    if view.reason:
        st.info(view.reason)
    if len(view.periods) < 2:
        if view.periods:
            st.info("Choose a grain with at least two common periods.")
        return

    endpoints = st.columns(2)
    with endpoints[0]:
        start = control((*scope, view.grain), "change-start", st.selectbox, "Start period", view.periods[0],
                        options=view.periods[:-1], format_func=lambda value: display_period(value, view.grain))
    with endpoints[1]:
        later = view.periods[view.periods.index(start) + 1:]
        end = control((*scope, view.grain), "change-end", st.selectbox, "End period", later[-1],
                      options=later, format_func=lambda value: display_period(value, view.grain))
    periods = view.periods[view.periods.index(start):view.periods.index(end) + 1]
    modes = ["Actual values"]
    if any(period in view.wholes for period in periods):
        modes.append("Share of period whole")
    mode = control(scope, "change-mode", st.radio, "Display", modes[0], options=modes, horizontal=True)
    shares = mode == "Share of period whole"
    st.caption("% of period whole" if shares else view.unit)
    if len(modes) == 1:
        st.caption("Shares are unavailable in this range. See period coverage for the reasons.")

    items = list(view.items)
    visible = control(scope, "change-items", st.multiselect, "Show only items", [], options=items,
                      placeholder="All items")
    items = visible or items
    suffix = repr((*scope, view.grain, start, end, mode))
    st.subheader("Change between endpoints")
    st.caption("Each line joins values for the same item at the two selected periods. A lone dot marks one usable endpoint.")
    render(view, items, [start, end], shares, f"category-slope-{suffix}")
    st.subheader("Trajectory between endpoints")
    st.caption("Gaps break the trajectory. Open markers indicate zero activity.")
    render(view, items, periods, shares, f"category-trajectory-{suffix}", zoom=len(periods) > 12)
    st.caption("Shares include all eligible contributors at each period. The item filter preserves that whole. "
               "Source boundary periods may be partial.")
    if control(scope, "change-data", st.checkbox, "Inspect coverage and period wholes", False):
        st.dataframe([
            {"Period": display_period(period, view.grain), "Period whole": view.wholes.get(period),
             "Share eligibility": view.share_reasons.get(period, "Supported")}
            for period in periods
        ], hide_index=True)
        st.dataframe([
            {"Item": item, "Period": display_period(period, view.grain), "Actual value": point.value,
             "Coverage": point.status, "Share (%)": share.value}
            for item in items
            for period, point, share in zip(periods, view.points(item, periods),
                                             view.points(item, periods, shares=True))
        ], hide_index=True)
