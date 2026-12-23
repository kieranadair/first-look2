from datetime import datetime

import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from category_changes import CategoryChanges, category_changes, share_eligible
from comparisons import entity_fields, operation_scope
from metadata_review import Review
from time_comparison import SeriesSpec, TimeComparison, compare_time, inflation_adjustment
from time_pattern_charts import render_horizon
from time_patterns import horizon_profile
from time_series import TimeSeries, chart_date, item_fields, item_labels, time_measures


PALETTE = ("#206F67", "#A75029", "#495DA6", "#81558E", "#9B791C", "#566F3E")


def plot_series(views: dict[str, TimeSeries], key: str, *, shared: bool = False, index: bool = False) -> None:
    visible = {name: view for name, view in views.items() if view.mode != "none"}
    if not visible:
        return
    domain = [chart_date(point.date) for view in visible.values() for point in view.points]
    first, last = min(domain, key=datetime.fromisoformat), max(domain, key=datetime.fromisoformat)
    panels = 1 if shared else len(visible)
    height = 270 if panels == 1 else 162
    grids, titles, axes, scales, series = [], [], [], [], []
    for panel in range(panels):
        top = 36 + panel * height
        grids.append({"left": 92, "right": 26, "top": top, "height": height - 44})
        axes.append({"type": "time", "gridIndex": panel, "min": first, "max": last,
                     "axisLabel": {"show": panel == panels - 1, "hideOverlap": True}})
        scales.append({"type": "value", "gridIndex": panel, "scale": True})
    for position, (name, view) in enumerate(visible.items()):
        panel = 0 if shared else position
        if not shared:
            titles.append({"text": name, "subtext": view.unit, "left": 92, "top": panel * height,
                           "itemGap": 1, "textStyle": {"fontSize": 13}})
        rows = []
        for point in view.points:
            value = [chart_date(point.date), point.value, point.status, point.source_date or point.date]
            rows.append({"value": value, "symbol": "emptyCircle"} if point.status == "Zero activity" else value)
        series.append({"name": name, "type": "line" if view.mode == "line" else "scatter",
                       "xAxisIndex": panel, "yAxisIndex": panel, "connectNulls": False,
                       "symbolSize": 5, "itemStyle": {"color": PALETTE[position % len(PALETTE)]}, "data": rows,
                       "dimensions": ["Chart date", "Value", "Coverage", "Source date"],
                       "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2, 3]}})
    if index:
        series[0]["markLine"] = {"silent": True, "symbol": "none",
                                 "label": {"formatter": "100"}, "data": [{"yAxis": 100}]}
    st_echarts({
        "animation": False, "useUTC": True, "grid": grids, "title": titles,
        "legend": {"show": shared, "type": "scroll", "selectedMode": False},
        "tooltip": {"renderMode": "richText"}, "xAxis": axes, "yAxis": scales,
        "dataZoom": [{"type": "slider", "xAxisIndex": list(range(panels)), "filterMode": "none", "bottom": 5}],
        "series": series,
    }, key=key, height=f"{panels * height + 54}px", replace_merge=["series", "xAxis", "yAxis", "grid", "title"])


def series_choices(review: Review, date: str, grouping: str | None) -> dict[str, SeriesSpec]:
    measures = time_measures(review, date)
    choices = {f"Value of {field}": SeriesSpec(field) for field in measures}
    choices["Row count"] = SeriesSpec(None)
    for field in entity_fields(review):
        if field != grouping:
            choices[f"Distinct count of {field}"] = SeriesSpec(field, operation="distinct")
    for field in measures:
        if review.get("Mean", *operation_scope(review, field, grouping)).value == "yes":
            choices[f"Mean of {field}"] = SeriesSpec(field, operation="mean")
    return choices


@st.fragment
def show_time_comparison(review: Review) -> None:
    dates = [name for name in review.data if review.get("Role", name).value == "time"]
    if not dates:
        return
    st.subheader("Compare time series")
    date = control("time-comparison", "date", st.selectbox, "Comparison date field", dates[0], options=dates)
    groups = [field for field in item_fields(review) if review.data[field].nunique() >= 2]
    compare_items = bool(groups) and control(date, "compare", st.radio, "Compare", "Measures",
                                             options=["Measures", "Items"], horizontal=True) == "Items"
    grouping = control((date, compare_items), "group", st.selectbox, "Comparison grouping",
                       groups[0] if compare_items else None, options=groups if compare_items else [None, *groups],
                       format_func=lambda name: name or "Whole table") if groups else None
    choices = series_choices(review, date, grouping)
    if compare_items and grouping:
        measure = control((date, grouping), "comparison-measure", st.selectbox, "Comparison measure",
                          next(iter(choices)), options=list(choices))
        selected = choose_items(review, date, grouping, multiple=True)
        spec = choices[measure]
        specs = {name: SeriesSpec(spec.field, name, spec.operation) for name in selected}
    else:
        item = choose_items(review, date, grouping, multiple=False) if grouping else None
        selected = control((date, grouping, item), "series", st.multiselect, "Measures to compare", list(choices)[:2],
                           options=list(choices))
        specs = {name: SeriesSpec(choices[name].field, item, choices[name].operation) for name in selected}
    if not specs:
        return
    comparison = compare_time(review, date, specs, grouping=grouping)
    if len(comparison.grains) > 1:
        grain = control((date, grouping, tuple(specs.items())), "compare-grain", st.selectbox, "Comparison period",
                        comparison.grains[0], options=list(comparison.grains), format_func=str.capitalize)
        if grain != comparison.grain:
            comparison = compare_time(review, date, specs, grouping=grouping, grain=grain)
    for name, view in comparison.series.items():
        if view.reason:
            st.caption(f"{name} · {view.reason}")
    scope = (date, grouping, tuple(specs.items()), comparison.grain)
    shared = comparison.shared_scale and control(scope, "common-scale", st.checkbox, "Use a shared value scale", False)
    if shared:
        st.caption(next(view.unit for view in comparison.series.values() if view.mode != "none"))
    elif len(specs) > 1:
        st.caption("Panels share a time scale. Each value scale is independent.")
    plot_series(comparison.series, f"compare-time-{scope!r}", shared=shared)
    extra_scope: tuple = scope
    if compare_items:
        spec = next(iter(specs.values()))
        extra_scope = (date, grouping, spec.field, spec.operation, comparison.grain)
    show_additional_comparisons(review, date, grouping, compare_items, specs, comparison, extra_scope)


def choose_items(review: Review, date: str, group: str, *, multiple: bool):
    options = item_labels(review, group)
    if multiple:
        return control((date, group), "comparison-items", st.multiselect, "Items to compare", options[:2], options=options)
    return control((date, group), "comparison-item", st.selectbox, "Comparison item", options[0], options=options)


def show_additional_comparisons(review: Review, date: str, grouping: str | None, compare_items: bool,
                                specs: dict[str, SeriesSpec], comparison: TimeComparison, scope: tuple) -> None:
    options = ["None"]
    if comparison.baselines:
        options.append("Index to 100")
    elif len(specs) > 1:
        st.caption("Indexing needs comparable quantities and a shared date with positive baseline values.")
    has_shift = any(comparison.shifts(name, other) for name in specs for other in specs if name != other)
    if has_shift:
        options.append("Lead or lag")
    horizons = {name: profile for name, view in comparison.series.items() if comparison.grain == view.grain
                and (profile := horizon_profile(view)) is not None}
    if len(horizons) >= 2:
        options.append("Horizon charts")
    price_checks = {name: inflation_adjustment(review, date, spec, comparison.series[name], grouping=grouping)
                    for name, spec in specs.items()}
    adjustments = {name: result for name, result in price_checks.items() if result.baselines}
    if adjustments:
        options.append("Constant prices")
    else:
        reason = next((result.reason for result in price_checks.values() if result.reason), "")
        if reason:
            st.caption(f"Constant prices · {reason}")
    share_spec = None
    if compare_items and grouping and comparison.grain:
        spec = next(iter(specs.values()))
        if share_eligible(review, date, grouping, spec.field, spec.operation):
            share_spec = spec
            options.append("Share of period whole")
    if len(options) == 1:
        return
    mode = control(scope, "extra", st.selectbox, "Additional comparison", options[0], options=options)
    if mode == "Index to 100":
        date = control(scope, "index-date", st.selectbox, "Baseline date", comparison.baselines[0],
                       options=comparison.baselines, format_func=display_date)
        st.caption(f"Each series equals 100 on {display_date(date)}. Values are levels relative to that date.")
        plot_series(comparison.indexed(date), f"indexed-{scope!r}", shared=True, index=True)
    elif mode == "Lead or lag":
        references = [name for name in specs if any(comparison.shifts(name, other) for other in specs if name != other)]
        reference = control(scope, "reference", st.selectbox, "Reference series", references[0], options=references)
        partners = {other: offsets for other in specs if other != reference
                    and (offsets := comparison.shifts(reference, other))}
        moved = control((*scope, reference), "moved", st.selectbox, "Series to shift", next(iter(partners)),
                        options=list(partners))
        offsets = partners[moved]
        shift = control((*scope, reference, moved), "shift", st.selectbox, "Calendar shift",
                        min(offsets, key=abs), options=offsets, format_func=lambda n: shift_label(n, comparison.grain))
        st.caption(f"{moved} moves {shift_label(shift, comparison.grain)} on the comparison axis. "
                   "This view aligns period starts. Hover for source dates. Offsets have at least three paired periods.")
        plot_series(comparison.shifted(reference, moved, shift), f"shifted-{(scope, reference, moved)!r}")
    elif mode == "Constant prices":
        name = control(scope, "inflation-series", st.selectbox, "Monetary series", next(iter(adjustments)),
                       options=list(adjustments))
        adjustment = adjustments[name]
        reference = control((*scope, name), "price-reference", st.selectbox, "Reference price period",
                            adjustment.baselines[0], options=adjustment.baselines, format_func=display_date)
        st.caption(f"{name} · {adjustment.nominal.unit} at {display_date(reference)} prices. "
                   f"Index: {adjustment.index_field} · {adjustment.source}. Missing index periods leave gaps.")
        plot_series({"Nominal": adjustment.nominal, "Constant prices": adjustment.adjusted(reference)},
                    f"real-{(scope, name)!r}", shared=True)
    elif mode == "Horizon charts":
        render_horizon(horizons, scope, comparable=comparison.shared_scale)
    elif mode == "Share of period whole" and grouping and share_spec:
        shares = category_changes(review, date, grouping, share_spec.field, comparison.grain,
                                  operation=share_spec.operation)
        show_period_shares(shares, list(specs), scope)


def show_period_shares(shares: CategoryChanges, items: list[str], scope: tuple) -> None:
    views = {}
    for item in items:
        if item in shares.items:
            points = shares.points(item, shares.periods, shares=True)
            usable = sum(point.value is not None for point in points)
            views[item] = TimeSeries("line" if usable >= 2 else "dots" if usable else "none", "",
                                     points, unit="% of period whole")
    if not any(view.mode != "none" for view in views.values()):
        reason = shares.reason or next(iter(shares.share_reasons.values()), "The selected items have no usable shares.")
        st.info(reason)
    st.caption("% of all recorded eligible contributions in each period, including confirmed zero activity. "
               "Showing fewer items leaves the whole intact.")
    plot_series(views, f"shares-{scope!r}", shared=True)
    if control(scope, "whole-data", st.checkbox, "Inspect period wholes", False):
        st.dataframe([{"Period": period, "Whole": shares.wholes.get(period),
                       "Share eligibility": shares.share_reasons.get(period, "Supported")} for period in shares.periods],
                     hide_index=True)


def display_date(date: str) -> str:
    return date[:10] if date.endswith("T00:00:00") else date.replace("T", " ")


def shift_label(offset: int, grain: str | None) -> str:
    unit = grain or "period"
    return f"{abs(offset)} {unit}{'s' if abs(offset) != 1 else ''} {'earlier' if offset < 0 else 'later'}"
