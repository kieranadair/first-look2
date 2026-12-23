import csv
import os
from pathlib import Path
from zipfile import BadZipFile

import streamlit as st

from bars import control, show_comparison
from category_change_charts import show_category_changes
from contribution_charts import show_contributions
from comparisons import compare, entity_fields
from distribution_charts import show_measures
from geography_charts import show_geography
from crossing_charts import show_crossings
from relationship_charts import show_relationships
from profile_charts import show_profiles, show_table_lens
from profiles import profiles
from relationships import relationship_keys
from temporal_charts import show_grouped_period_distributions
from time_comparison_charts import show_time_comparison
from time_charts import show_time
from interpretation import interpret
from metadata_review import FAMILIES, Review, analyse


SECTIONS = (
    "Variation within categories",
    "Variation within measures",
    "Variation across space",
    "Variation through time",
    "Quantitative relationships",
    "Categorical relationships",
    "Multiple perspectives and variables",
)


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
            item = None
            if name == "Absence" and (items := review.absence_items(scope)):
                item = st.selectbox("Apply absence to", [None, *items],
                                    format_func=lambda label: "All items" if label is None else f"Item {label}")
            if fact.choices:
                options = ["Unresolved", *fact.choices]
                value = st.selectbox(name, options, index=options.index(fact.value or "Unresolved"))
            elif name == "Order":
                levels = list(review.order(scope[0])) or list(review.data[scope[0]].dropna().unique())
                ordered = st.multiselect("Select levels in order, or clear to rank by count", levels, levels)

            else:
                value = st.text_input(name, value=fact.value or "")
            if st.form_submit_button("Apply correction"):
                try:
                    if name == "Order":
                        review.correct_order(scope[0], ordered)
                    else:
                        correction = None if value == "Unresolved" else value.strip() or None
                        if item is None:
                            review.correct(name, scope, correction)
                        else:
                            review.correct_item_absence(scope, item, correction)
                except ValueError as error:
                    st.error(str(error))
                else:
                    st.rerun()


def show_categories(review: Review) -> None:
    entities = entity_fields(review)
    modes = ["Comparisons", "Contributions and concentration"]
    if any(review.get("Role", field).value == "time" for field in review.data):
        modes.append("Compare changes over time")
    if entities:
        modes.append("Entity rankings")
    mode = control("categories", "mode", st.radio, "Explore", "Comparisons",
                   options=modes, horizontal=True)
    if mode == "Contributions and concentration":
        show_contributions(review)
        return
    if mode == "Compare changes over time":
        show_category_changes(review)
        return
    if mode == "Entity rankings":
        field = control("categories", "entity", st.selectbox, "Identify items by", None, options=entities)
        show_comparison(compare(review, field, by_entity=True))
        return
    groupings = review.groupings()
    if not groupings:
        st.info("No categories with at least two distinct groups were identified.")
        show_comparison(compare(review))
    else:
        st.caption(f"{len(review.data):,} source rows · Compare actual values on independent scales.")
        for grouping in groupings:
            st.divider()
            show_comparison(compare(review, grouping))


st.set_page_config(page_title="First Look", layout="wide")
with st.sidebar:
    st.title("First Look")
    description = st.text_area("What do you know about the data? (optional)")
    use_model = False
    if os.getenv("OPENAI_API_KEY"):
        use_model = st.checkbox("Ask OpenAI about unresolved meanings",
                                help="Sends the description, filename, field summaries, small category lists and gaps.")
    source = st.file_uploader("Prepared table", type=["csv", "xlsx"])
    show_review = st.toggle("Review metadata")
    st.divider()
    section = st.radio("Investigations", SECTIONS, key="investigation",
                       format_func=lambda name: f"{SECTIONS.index(name) + 1:02}  {name}")

st.title(section)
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
            review = analyse(source.name, source.getvalue(), description,
                             interpret if use_model else None, None if new_file else previous[2])
        st.session_state.analysis = (source.file_id, settings, review)
    except (ValueError, csv.Error, BadZipFile, KeyError):
        st.error("Check that the file contains one rectangular table with distinct column names.")
        st.stop()
else:
    review = previous[2]

if new_file:
    st.session_state.chart_choices = {}
    st.session_state.visit = st.session_state.get("visit", 0) + 1

scroll = Path(__file__).with_name("scroll.html").read_text()
st.html(scroll.replace("VISIT_ID", str(st.session_state.visit))
        .replace("SECTION_ID", str(SECTIONS.index(section))), unsafe_allow_javascript=True)
if review.notice:
    st.warning(review.notice)
if show_review:
    review_panel(review)

if section == SECTIONS[0]:
    show_categories(review)
elif section == SECTIONS[1]:
    show_measures(review)
    if (any(review.get("Role", field).value == "time" for field in review.data)
            and control("measure-variation", "periods", st.toggle, "Compare distributions across periods", False)):
        show_grouped_period_distributions(review)
elif section == SECTIONS[2]:
    show_geography(review)
elif section == SECTIONS[3]:
    show_time(review)
    if (any(review.get("Role", field).value == "time" for field in review.data)
            and control("time", "comparison", st.toggle, "Compare multiple time series", False)):
        show_time_comparison(review)
elif section == SECTIONS[4]:
    show_relationships(review)
    if (profiles(review).lens_supported or any(not review.data[key].is_unique for key in relationship_keys(review))):
        if control("relationships", "table-lens", st.toggle, "Show table lens", False):
            show_table_lens(review)
elif section == SECTIONS[5]:
    show_crossings(review)
else:
    show_profiles(review)
