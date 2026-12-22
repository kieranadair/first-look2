# Data sensemaking app: working conception

This document captures the user's direction during wayfinding. It is an outline, not an implementation specification or a completed planning map.

The shared decision map is [Map the Few-based data-sensemaking app](https://github.com/kieranadair/first-look2/issues/1). Its child issues hold the next decisions; this document records the originating product conception.

The detailed [investigation framework and chart catalogue](investigation-framework.md) preserves the supplied flow, chart purposes, behaviours, candidates and implications for metadata and validation. It is required input to those decisions; the summary below is not a substitute.

## Purpose

The analytical engine derives calculations from dataset properties, rather than requiring predefined named metrics. Aggregatable fields and countable entities generate meaningful totals, averages and ratios. Category cardinality, time behaviour, hierarchy and joint structure drive chart choices, transformations and controls. All passing coverage remains accessible; hierarchies and useful defaults can reduce the number of charts rendered upfront. See [dataset properties and operation derivation](dataset-capabilities.md).

User-directed coverage policy: all chart assignments passing their metadata-based build criteria are built and displayed. No relevance shortlist removes otherwise qualifying views. Related small multiples and companion views can be grouped without reducing that coverage. For this exercise, subagents can supply semantic judgements where automated scripts cannot; their interpretations retain evidence and provenance. See [build flags and coverage](chart-build-policy.md).

Give experienced analysts the "lay of the land" of a curated structured dataset before downstream dashboard building, reporting, signal investigation, or other analysis. Replace the repeated construction of an exploratory workbook with a reusable, expert-informed analytical environment. Understanding comes from exploring the data; chart construction is supporting work that can be automated.

Stephen Few's Now You See It supplies the starting framework. Extend it where modern methods improve sensemaking, testing generalisability across representative datasets. This is a practical workhorse, comparable in ambition to substantially extending automated profiling such as ydata, rather than an open-ended chart-generation chat or a fundamentals course.

## Experience

Target use is analyst work on laptop and desktop PCs. Mobile is not a current product requirement.

1. Upload a sensibly curated dataset. Optional purpose and familiarity context may help later steps.
2. A button initiates metadata generation using Python profiling, types, automated checks, LLM descriptions, and potentially typed decision models such as Typesafe/Jev.
3. The first screen offers a usable interface to review and amend generated metadata.
4. One thoughtfully laid out scrollable page per framework section is populated from preconfigured chart templates. Metadata and rules select applicable fields, aggregations, and views.
5. Data-aware controls support further operations directly on views. Chat has a limited role and is not required to explore.

Two analysts bringing the same dataset should receive roughly the same initial investigation; exact identity is unnecessary. Optional analyst context informs interpretation of the dataset’s structure and meaning, rather than narrowing coverage around analyst questions. Few supplies the map and the goal is thorough understanding of the unfamiliar dataset. The generated app supports this initial investigation before persistent reporting or question-driven analysis is built elsewhere. Repeat uploads, dataset refresh and carrying metadata between monthly versions are outside initial scope. Saving particular views is optional; a compulsory written findings journal is not part of the conception.

## Framework coverage

- Variation within categories: horizontal bars for ranking, counts/sums/averages and valid part-to-whole comparisons; treemaps for larger dimensions; Pareto/decile contribution views; slope charts for two-period change and time-series views of the intervening trajectory.
- Variation within measures: ranked values or quantiles, frequency polygons, strip plots with box-and-whisker overlays, grouped distributions, distributions across time, and Q-Q comparisons. Three-to-five-group time comparisons remain untested.
- Variation across space: filled maps and sized/coloured circles where geographic patterns matter. Geographic enrichment from place fields is a research candidate.
- Variation through time: trends, variability, covariation, indexed comparisons/rates of change, and cycles; moving averages, distribution views, horizon charts and cycle plots/heatmaps as applicable.
- Quantitative relationships: granular scatterplots, fitted lines/curves, group comparisons and small multiples; table lens views for scanning many variables.
- Categorical relationships: small-multiple bars and quantitative relationships split by categorical combinations.
- Multiple perspectives and variables: parallel coordinates, brushing, filtering, profile comparison/search, and clustering (k-means is one candidate).

## Interface direction selected through prototype review

Variant A, **Analytical Journal**, is the chosen baseline across the prototype. Its density is generally good; related small-multiple views should sometimes be grouped inside a shared container. Buttons are attractive and clearly labelled, but interactions still need substantial work and likely chart-specific controls. Metadata review feels good so far and should grow to expose more of the classification contract. This selects direction, not a final interaction design or application stack. See [review notes](prototype-review.md).

## Cross-cutting considerations

### Input and derived calculations

The initial input is a single prepared flat table from CSV or Excel. Cleaning, joining and constructing the table happen elsewhere. Database connectors are outside initial scope; the business equivalent of this input would be a structured view.

Input fields can already be derived. Metadata generation must identify their meaning and permissible use, as well as identify valid sums, counts, distinct counts, ratios such as sum/count, and temporal aggregations that the app can derive. Do not blindly average existing averages or sum percentages. Validity depends on semantics, grain and units as well as types; a monetary balance, for example, has different aggregation behaviour from a monetary transaction.

Further derived fields are in scope when they serve Few's investigations and can be specified generalisably from understood fields. Examples such as delivery duration or tenure are candidates, alongside ratios and aggregates. The boundary is the analytical framework and semantic validity, rather than every mathematically possible calculation. Derived results need their own meaning, units, grain, operation eligibility and lineage.

### Initial analysis supplies the knowledge for the whole framework

The user's latest clarification: determine view eligibility using both dataset facts and business context gathered in the first step. Temporal granularity and business metadata can determine whether heatmaps or horizon charts make sense. Work backwards from each investigation: establish the knowledge it requires, infer/enrich/review that knowledge during initial analysis, then use reusable rules to populate the analytical environment. Mere presence of a date or numeric column is insufficient. This principle applies throughout the catalogue, not only to time-series views.

The immediate work is to define that required information chart by chart, using industry semantic modelling and academic research, and challenge it with representative analyst datasets. The metadata review interface should be beautiful and fully populated with automated results, with Snowflake Cortex as a reference. Its detailed layout follows the information requirements.

### Coverage and relevance

Statistical and model methods operate behind the scenes, enriching the metadata used to follow Few’s flow. Useful splits or trends inform the charts shown and their groupings; they do not replace the framework with a findings feed. Exact methods remain to test on our charts and datasets.

Few's framework is the blueprint for coverage and the definition of the lay of the land: the data, its patterns, shape and holes. Metadata, statistical tests and models guide how each section is populated. The app is not a statistical-result-finding machine; a lack of noteworthy statistical results does not itself remove the purpose of a framework section.

Prefer broad, thorough coverage of meaningful, nonredundant views within sensible limits. Multiple derived measures—sales per order, sales per customer, units per order, orders per customer—can all appear sequentially. Automated construction reduces the cost of breadth, and analysts do not know in advance what they will find. Prioritise UI quality and organisation without imposing conservative chart counts. Hierarchies support expandable bars, filtering, drill-down and treemaps as one component of the overall classification framework; they are already in the research matrix and do not warrant a separate focus.

Interactions preserve useful context. Filtering removes data from view only when removal helps visual clarity and inspection of what remains; it is not a universal population-selection operation. Category-by-region comparisons belong in the categorical-relationships section. Categorical drill-down retains original category bars and adds subcategory detail, with both expressed as percentages of the same whole total. Brushing highlights while retaining context. Filters applied within a chart affect that chart and its explicitly linked companion views. Where broader filtering is useful it uses explicit controls; local selection does not silently filter unrelated views. Reference overlays describe the values in the current view. Aggregation validity depends on meaning, grain, units, overlapping memberships and hierarchy, beyond physical types or NOIR. Time views need aggregation controls, calendar context, missing-versus-zero treatment and potentially lead/lag alignment and inflation adjustment. Readability thresholds, selection priorities, chart proportions, curve fitting and statistical rules require testing rather than being treated as settled universal defaults.

The paper Data Has Entered The Chat contributes a vocabulary of follow-on operations: analytic tasks, editing, elaboration/enrichment and directives. These inform potential controls; they do not prescribe a chat interface. Prebuilt charts should embody best practice and be reused whenever their analytical situation occurs.

## Research and remaining work

### Technology preference

Streamlit is the preferred starting point for the final application, and Apache ECharts is the preferred chart library. React/TypeScript remains an option if it offers easier development or needed flexibility. Investigate existing data-app frameworks, maintained chart integrations, and reusable components before building custom infrastructure. Prototypes may use different stacks where useful; the final stack is not yet selected.

- Metadata standards, semantic layers, Typesafe/Jev, Snowflake, dbt/MetricFlow, skrub and inference validation: see docs/research/metadata-and-semantic-inference.md.
- Chart-by-chart information requirements, major-platform semantic contracts and academic project sources: [research synthesis](research/chart-metadata-requirements.md) and [48-investigation requirements matrix](research/chart-requirements-matrix.json). This is a proposed information contract, not a selected inference implementation.
- Tabular foundation models and statistical/Python tools for prioritising relevant views: see docs/research/tabular-models-and-relevance.md. No model or approach selected yet.
- Test on representative analyst datasets, including real-world examples, and assess analytical validity and useful coverage as well as rendering.
- Initial downloaded analyst corpus: [source report](research/sample-dataset-corpus.md) and [manifest](../data/samples/manifest.json), covering Real World Fake Data, Workout Wednesday and Tableau Superstore. Downloads and basic profiles are complete; chart-rule generalisability is not yet tested.
- Further wayfinding should identify unresolved product decisions before future grill-with-docs and prototype sessions. No implementation stack has been selected.
