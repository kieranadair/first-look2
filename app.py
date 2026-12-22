import os
import json
import csv
from zipfile import BadZipFile

import streamlit as st
from streamlit_echarts import st_echarts

from investigation import RowCounts
from metadata_review import FAMILIES, Review, analyse
from interpretation import interpret

VISIBLE_BARS = 16


def escape_echarts_js_marker(value: str) -> str:
    return value.replace("--x_x--0_0--", "--x_x--\u200b0_0--")


def show_counts(chart: RowCounts) -> None:
    st.subheader(f"Rows by {chart.field}")
    labels = [escape_echarts_js_marker(value) for value in chart.labels]
    long_list = len(labels) > VISIBLE_BARS
    options = {
        "grid": {"left": 0, "right": 90 if long_list else 60, "top": 6,
                 "bottom": 4, "containLabel": True},
        "tooltip": {"trigger": "axis", "renderMode": "richText"},
        "xAxis": {"type": "value", "minInterval": 1},
        "yAxis": {"type": "category", "inverse": True, "data": labels,
                  "axisLabel": {"interval": 0, "width": 180, "overflow": "truncate"}},
        "series": [{"type": "bar", "name": "Source rows", "barMaxWidth": 18,
                    "itemStyle": {"color": "#206F67"},
                    "label": {"show": True, "position": "right"},
                    "data": [count for _, count in chart.bars]}],
    }
    if long_list:
        options["dataZoom"] = [{"type": "slider", "yAxisIndex": 0, "right": 0,
                                "startValue": 0, "endValue": VISIBLE_BARS - 1,
                                "zoomLock": True}]
    height = 48 + 34 * min(len(labels), VISIBLE_BARS)
    st_echarts(options=options, height=f"{height}px")



def review_panel(review: Review) -> None:
    with st.container(border=True):
        st.markdown("**Dataset interpretation**")
        family = st.selectbox("Review", FAMILIES)
        rows = []
        editable = {}
        for (name, scope), fact in review.facts.items():
            if fact.family != family:
                continue
            subject = " × ".join(scope) or "Table"
            rows.append({"Scope": subject, "Property": name, "Value": fact.value,
                         "Status": fact.status, "Origin": fact.origin, "Evidence": fact.evidence})
            if fact.editable:
                editable[f"{subject} · {name}"] = (name, scope)
        if not rows:
            st.info("No applicable fields. Check roles under Observations and entities.")
            return
        st.dataframe(rows, hide_index=True, width="stretch")
        if not editable:
            st.caption("Measurements come directly from the uploaded table.")
            return
        selected = st.selectbox("Correct an interpretation", list(editable), key="property")
        name, scope = editable[selected]
        fact = review.get(name, *scope)
        with st.form(f"edit-{selected}"):
            if fact.choices:
                options = ["Unresolved", *fact.choices]
                value = st.selectbox(name, options, index=options.index(fact.value or "Unresolved"))
            elif name == "Order":
                levels = json.loads(fact.value) if fact.value else list(review.data[scope[0]].dropna().unique())
                ordered = st.multiselect("Select levels in order, or clear to rank by count", levels, levels)
                value = json.dumps(ordered) if ordered else ""
            else:
                value = st.text_input(name, value=fact.value or "")
            if st.form_submit_button("Apply correction"):
                try:
                    review.correct(name, scope, None if value == "Unresolved" else value.strip() or None)
                except ValueError as error:
                    st.error(str(error))
                else:
                    st.rerun()


st.set_page_config(page_title="First Look", layout="wide")
with st.sidebar:
    st.title("First Look")
    description = st.text_area("What do you know about the data? (optional)")
    use_model = False
    if os.getenv("OPENAI_API_KEY"):
        use_model = st.checkbox("Ask OpenAI about unresolved meanings",
                                help="Sends the description, filename, field summaries and gaps.")
    source = st.file_uploader("Prepared table", type=["csv", "xlsx"])
    show_review = st.toggle("Review metadata")
    st.divider()
    st.caption("INVESTIGATIONS")
    st.markdown("**01  Variation within categories**")

st.title("Variation within categories")
if source is None:
    st.session_state.pop("analysis", None)
    st.info("Open a CSV or Excel workbook in the sidebar to compare row counts by category.")
    st.stop()

previous = st.session_state.get("analysis")
settings = (description, use_model)
new_file = previous is None or previous[0] != source.file_id
if new_file or (previous[1] != settings and st.sidebar.button("Analyse with new context")):
    try:
        with st.spinner("Checking table structure and field meanings…"):
            review = analyse(source.name, source.getvalue(), description, interpret if use_model else None)
        if not new_file:
            for key, amendment in previous[2].amendments.items():
                if amendment.origin == "Analyst":
                    review.amendments[key] = amendment
            review.refresh()
        st.session_state.analysis = (source.file_id, settings, review)
    except (ValueError, csv.Error, BadZipFile, KeyError):
        st.error("Check that the file contains one rectangular table with distinct column names.")
        st.stop()
else:
    review = previous[2]

if review.notice:
    st.warning(review.notice)
if show_review:
    review_panel(review)

charts = review.charts()
if not charts:
    st.info("No categories with at least two distinct groups were identified.")
else:
    st.caption(f"{len(review.data):,} source rows · Each bar counts rows in one group.")
    for chart in charts:
        st.divider()
        show_counts(chart)
