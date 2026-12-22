import csv
from zipfile import BadZipFile

import streamlit as st
from streamlit_echarts import st_echarts

from investigation import RowCounts, investigate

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


st.set_page_config(page_title="First Look", layout="wide")
with st.sidebar:
    st.title("First Look")
    source = st.file_uploader("Prepared table", type=["csv", "xlsx"])
    st.divider()
    st.caption("INVESTIGATIONS")
    st.markdown("**01  Variation within categories**")

st.title("Variation within categories")
if source is None:
    st.info("Open a CSV or Excel workbook in the sidebar to compare row counts by category.")
    st.stop()

try:
    charts = investigate(source.name, source.getvalue())
except (ValueError, csv.Error, BadZipFile, KeyError):
    st.error("Check that the file contains one rectangular table with a header row.")
    st.stop()

if not charts:
    st.info("No categories with at least two distinct groups were identified.")
else:
    total = sum(count for _, count in charts[0].bars)
    st.caption(f"{total:,} source rows · Each bar counts rows in one group.")
    for chart in charts:
        st.divider()
        show_counts(chart)
