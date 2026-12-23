from itertools import combinations
from math import isfinite

import streamlit as st
from streamlit_echarts import st_echarts

from bars import control
from metadata_review import Review
from relationships import (
    PairedPoint, Relationship, entity_calculations, entity_relationship, group_points, linear_fit, local_smooth,
    quantitative_fields, relationship, relationship_keys, smooth_reason, transform, transformation_options,
)


def axis(values: list[float], label: str) -> dict:
    low, high = min(values), max(values)
    pad = (high - low) * 0.04 if low != high else abs(low) * 0.04 or 1.0
    return {"type": "value", "scale": True, "name": label, "nameLocation": "middle", "nameGap": 37,
            "axisLabel": {"hideOverlap": True},
            "min": low - pad if isfinite(low - pad) else low, "max": high + pad if isfinite(high + pad) else high}


def render_scatter(points: list[PairedPoint], x_axis: dict, y_axis: dict, key: str, *,
                   fits: list[dict] | None = None, highlighted: set[int | str] | None = None,
                   compact: bool = False) -> None:
    highlighted = highlighted or set()
    dense = len(points) >= 400 or len({(p.x, p.y) for p in points}) < len(points)
    rows = [[p.x, p.y, str(p.identity)] for p in points if p.identity not in highlighted]
    series = [{"name": "Observations", "type": "scatter", "data": rows,
               "symbolSize": 4 if dense else 7, "progressive": 1500,
               "itemStyle": {"color": "#206F67", "opacity": 0.32 if dense else 0.68},
               "dimensions": [x_axis["name"], y_axis["name"], "Observation"],
               "encode": {"x": 0, "y": 1, "tooltip": [0, 1, 2]}}]
    if highlighted:
        series.append({**series[0], "name": "Selected for omission",
                       "data": [[p.x, p.y, str(p.identity)] for p in points if p.identity in highlighted],
                       "symbol": "diamond", "symbolSize": 10, "z": 5,
                       "itemStyle": {"color": "#9F5936", "opacity": 1}})
    st_echarts({
        "animation": False, "grid": {"left": 64, "right": 28, "top": 42 if fits else 16, "bottom": 63},
        "xAxis": x_axis, "yAxis": y_axis, "tooltip": {"renderMode": "richText"},
        "legend": {"show": bool(fits), "type": "scroll", "selectedMode": False},
        "series": series + (fits or []),
    }, key=key, height="305px" if compact else "415px", replace_merge=["series", "legend", "xAxis", "yAxis"])


def fit_line(name: str, values: list[tuple[float, float]], color: str) -> dict:
    return {"name": name, "data": values, "type": "line", "symbol": "none", "z": 4,
            "lineStyle": {"color": color, "width": 2}, "itemStyle": {"color": color}}


@st.fragment
def show_relationships(review: Review) -> None:
    sources = quantitative_fields(review)
    grains = {f"By {key}": key for key in relationship_keys(review)}
    grain = control("relationships", "point-grain", st.selectbox, "Point grain", "Source measurements",
                    options=["Source measurements", *grains]) if grains else "Source measurements"
    entity = grains.get(grain)
    calculations = entity_calculations(review, entity) if entity else {}
    fields = list(calculations) if entity else sources
    if len(fields) < 2:
        st.info("Quantitative relationships need at least two supported measurements or calculations at this grain.")
        return

    def pair(a: str, b: str) -> Relationship:
        return entity_relationship(review, entity, calculations[a], calculations[b]) if entity else relationship(review, a, b)

    default_x, default_y = next(((a, b) for a, b in combinations(fields, 2) if pair(a, b).points),
                                (fields[0], fields[1]))
    col_x, col_y = st.columns(2)
    with col_x:
        x = control(grain, "x", st.selectbox, "Horizontal measure", default_x, options=fields)
    with col_y:
        y_fields = [name for name in fields if name != x]
        y = control((grain, x), "y", st.selectbox, "Vertical measure", default_y if x == default_x else y_fields[0],
                    options=y_fields)
    view = pair(x, y)
    if view.reason:
        st.info(view.reason)
        return
    scope = (x, y, view.key, grain)
    identity = view.key or "Data row"
    point_label = view.key or review.get("Row meaning").value or "Source row"
    st.caption(f"{len(view.points):,} of {view.population:,} observations have both values · {point_label}")
    if entity:
        st.caption("Entity calculations use complete inputs for each paired value.")
        shared_inputs = sorted(set(calculations[x].inputs) & set(calculations[y].inputs))
        if shared_inputs:
            st.caption(f"Both calculations use {', '.join(shared_inputs)}.")
    x_opts, x_reasons = transformation_options([point.x for point in view.points])
    y_opts, y_reasons = transformation_options([point.y for point in view.points])
    x_mode = control(scope, "x-transform", st.selectbox, "Horizontal scale", "Original", options=x_opts)
    y_mode = control(scope, "y-transform", st.selectbox, "Vertical scale", "Original", options=y_opts)
    for name, reasons in ((x, x_reasons), (y, y_reasons)):
        if reasons:
            st.caption(f"{name} · {' '.join(reasons)}")
    fitted_scope = (*scope, x_mode, y_mode)
    points = transform(view.points, x_mode, y_mode)
    x_label = axis_label(x, calculations[x].unit if entity else review.get("Unit", x).value, x_mode)
    y_label = axis_label(y, calculations[y].unit if entity else review.get("Unit", y).value, y_mode)
    fits, omitted = relationship_fits(points, fitted_scope, identity)
    xs = [p.x for p in points] + [x_value for fit in fits for x_value, _ in fit["data"]]
    ys = [p.y for p in points] + [y_value for fit in fits for _, y_value in fit["data"]]
    render_scatter(points, axis(xs, x_label), axis(ys, y_label), f"relationship-{fitted_scope!r}",
                   fits=fits, highlighted=omitted)
    if entity:
        if control(scope, "paired-rows", st.checkbox, "Inspect paired calculations", False):
            st.dataframe([{identity: p.identity, x: p.x, y: p.y} for p in view.points], hide_index=True)
    elif control(scope, "paired-rows", st.checkbox, "Inspect original paired values", False):
        observations = review.data[[x, y]]
        if view.key:
            observations = observations.groupby(review.data[view.key], sort=False).first()
        else:
            observations = observations.set_axis(observations.index + 1)
        st.dataframe(observations.loc[[p.identity for p in view.points]].rename_axis(identity), hide_index=False)

    groups = review.groupings()
    if not groups:
        return
    group_labels = {f"By {name}": name for name in groups}
    selected = control(scope, "facet", st.selectbox, "Group panels by", "Off", options=["Off", *group_labels])
    grouping = group_labels.get(selected)
    if grouping is None:
        return
    panels, reason = group_points(review, view, grouping)
    if reason:
        st.info(reason)
        return
    if len(panels) < 2:
        st.info("The paired observations cover only one group.")
        return
    st.caption("Group panels use common scales and the paired observations shown above.")
    common_x, common_y = axis([p.x for p in points], x_label), axis([p.y for p in points], y_label)
    page_size = 8
    panel_items = list(panels.items())
    if len(panel_items) > page_size:
        page = control((*scope, grouping), "group-page", st.selectbox, "Group panels shown", 0,
                       options=list(range(0, len(panel_items), page_size)),
                       format_func=lambda start: f"{start + 1}–{min(start + page_size, len(panel_items))} of {len(panel_items)}")
        panel_items = panel_items[page:page + page_size]
    columns = st.columns(2)
    for index, (label, group) in enumerate(panel_items):
        with columns[index % 2]:
            st.text(f"{label or 'Missing group'} · {len(group):,} paired observations")
            render_scatter(transform(group, x_mode, y_mode), common_x, common_y,
                           f"relationship-group-{(*fitted_scope, grouping, label)!r}", compact=True)


def axis_label(name: str, unit: str | None, mode: str) -> str:
    label = f"{name} ({unit})" if unit else name
    return label if mode == "Original" else f"{mode} of {label}"


def relationship_fits(points: list[PairedPoint], scope: tuple, identity: str) -> tuple[list[dict], set[int | str]]:
    fits = []
    omitted: set[int | str] = set()
    linear = linear_fit(points)
    if linear.reason:
        st.caption(linear.reason)
        st.caption("Influence comparison requires a supported baseline fit.")
    else:
        show_linear = control(scope, "linear", st.checkbox, "Show linear fit", False)
        if linear.influence and control(scope, "influence", st.checkbox, "Compare influence", False):
            ranked = sorted(linear.influence, key=linear.influence.__getitem__, reverse=True)
            omitted = set(control(scope, "fit-omissions", st.multiselect, "Omit from second fit", [],
                                  options=ranked,
                                  format_func=lambda key: f"{identity} {key} · Cook’s D {linear.influence[key]:.3g}"))
            if omitted:
                comparison = linear_fit([point for point in points if point.identity not in omitted])
                if comparison.line:
                    fits.append(fit_line("Fit with selected observations omitted", comparison.line, "#9F5936"))
                else:
                    st.caption(f"Second fit unavailable. {comparison.reason}")
            st.caption("Cook’s distance orders the choices. Omitted observations remain visible as diamonds.")
            show_linear = True
        elif not linear.influence:
            st.caption("Influence comparison needs at least four pairs and measurable residual variation.")
        if show_linear:
            fits.insert(0, fit_line("Least squares · all pairs", linear.line, "#2D4C70"))
    smooth_problem = smooth_reason(points)
    if smooth_problem:
        st.caption(smooth_problem)
    elif control(scope, "smooth", st.checkbox, "Show local smooth", False):
        span = control(scope, "smooth-span", st.selectbox, "Smooth span", 50, options=[25, 50, 75, 100],
                       format_func=lambda value: f"{value}% of distinct horizontal values")
        smooth = local_smooth(points, span / 100)
        if smooth:
            fits.append(fit_line("Local linear · tricube weights", smooth, "#765386"))
        else:
            st.caption("The smooth exceeds the numeric range.")
    return fits, omitted
