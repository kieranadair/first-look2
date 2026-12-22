# Metadata requirements — working draft

Status: working requirements baseline for [Define the metadata needed to populate Few’s framework](https://github.com/kieranadair/first-look2/issues/2#issuecomment-7936098050), resolved at the information-model level. Chart/data testing must refine it and establish the useful division between deterministic rules and AI judgement. This is not a final executable schema, tool selection or validation result.

The next level of detail is now drafted in the [classification contract](classification-contract.md), with [manual worked cases](classification-worked-cases.md) for Superstore and contrasting corpus tables. These specify record contents, contextual calculations and downstream bindings; they are discussion proposals, not executed inference or chart rules.

The completed research pass supplies the detailed [information contract and source comparison](research/chart-metadata-requirements.md) and [machine-readable chart requirements matrix](research/chart-requirements-matrix.json): 48 investigation variants across seven sections, consuming 25 shared knowledge categories. Use those for chart-by-chart requirements; the inventory below is their high-level companion. Downloaded examples and limitations are preserved in the [corpus report](research/sample-dataset-corpus.md).

## Organising principle

Optional analyst briefing is evidence for understanding dataset structure and semantics. It does not define a question-driven investigation or narrow Few’s applicable coverage. The product establishes understanding before subsequent analysis and persistent reporting. Refresh/version-to-version metadata reuse is outside initial scope; do not design it as a recurring reporting system.

Initial analysis establishes knowledge needed across the entire investigation framework. Describe the table, fields, relationships and business context, then determine which calculations and investigations that knowledge supports. A physical type alone does not establish analytical meaning. Some knowledge is computed directly; some comes from source context, model interpretation or analyst correction.

Latest temporal clarification: determine whether an absent date record means zero activity (for example, a complete store-sales log) or no observation (for example, occasional pond water-quality measurements). Capture typical recording increment separately from date precision, and establish allowable chronological/recurring granularities and their valid calculations using dataset context. These drive scaffolding, gaps, time controls, cycle plots and heatmaps. An empty interval is not automatically zero; a coarse aggregate cannot disclose finer observations.

Latest scope correction: do not turn the social-media sample's inconsistent ratio into an exception-handling design decision. Curated inputs are likely to contain the chosen ratio or components, rather than every alternative. Meaningful ratios belong in the sums/counts/averages section; other useful views may coexist. Construction-time AI/Jev defaults and toggles are possible approaches, still undecided. Preserve broad useful coverage and avoid overcomplicating the framework around individual sample quirks.

### Clarified coverage requirements

User-confirmed representation rule: part-to-whole uses percentages; the sums/counts/averages investigation uses actual values with the appropriate calculation. Do not reopen this as duplicate absolute-versus-percentage chart generation. This does not mean applying SUM to counts, averages or existing rates.

The user prefers an incredibly thorough investigation, with more meaningful charts rather than conservative chart counts, within sensible limits. Sales per order, sales per customer, units per order and orders per customer can all be useful sequential views. Field meaning, relationships and permitted operations supply evidence for an LLM/decision model to select them. A derived calculation need not win a competition against every other valid calculation to deserve coverage. Remove redundancy, not breadth; the precise definition of redundancy remains to sharpen. Strong UI organisation remains important as coverage grows.

Hierarchy is one part of the overall classification framework, already represented in the research matrix alongside grain, units, roles, relationships and operation eligibility. The user clarified that it should not become a separate focus. Examples such as Country → State → City illustrate how levels, contextual identities, parent/child relationships and traversal paths support expandable bars, filtering/drill-down and treemaps. Latest clarification settles categorical contribution drill-down: keep the original bars and expose children with percentages of the same whole total, rather than rebasing to the parent. Filtering is reserved for useful removal for clarity/inspection; crossed-category comparisons belong in their existing framework section.

Existing ratios and potential ratios from valid sums and entity counts both belong in the information model. Meanings, components, entities, relationships and contextual operation eligibility must support decisions about allowable and non-allowable calculations. Python, supporting libraries, LLMs and Jev remain candidate means of establishing that information; availability and end-to-end inference have not been demonstrated. We are still defining the framework, not running an available LLM/Jev/library inference pipeline.

Derived-field scope is guided by Few's investigations, not an ambition to generate every imaginable calculation. Business derivations such as elapsed delivery time or tenure are candidates when field meaning supports them, they serve the framework, and they can be specified generalisably. Establish their input meanings/roles, formula, output meaning, units and grain, contextual permitted operations and lineage so subsequent chart rules can treat them consistently with supplied fields. Specific derivation templates remain to define; the user has not approved arbitrary domain-specific formula generation.

## Knowledge inventory

| Scope | Required knowledge | Downstream use |
|---|---|---|
| Table and business context | What a row represents; population and scope; purpose/familiarity if supplied; entities and candidate keys; existing aggregation; repeated totals; known coverage limits | Meaningful observation units for distributions, scatterplots, counts and profiles |
| Field meaning | Description; storage type; analytical role; nominal/ordinal/quantitative/temporal/spatial meaning; natural order; identifier status; source or derived status | Eligible fields, labels, sorting and controls throughout |
| Measurement | Units; commensurability; currency; stock/flow/rate meaning; ratio components and weights where available; derivation where known | Valid calculations and comparisons, inflation candidates, transformations |
| Observed profile | Row/nonmissing/distinct counts; nulls; invalid parses; duplicates; signs/zeros; ranges; distributions; category frequencies | Density/layout choices, distribution detail, supported transformations, visible holes |
| Entity and dimension relationships | Functional dependencies; hierarchy; overlapping membership; entity repetition across dimensions/time; candidate meaningful comparison groups | Correct distinct counts, shares, drill-down, category combinations and profile construction |
| Calculation eligibility | Operation, measure, grouping dimensions and time treatment; numerator/denominator; weighting; compatible units; output meaning | Sums/counts/averages/ratios, contribution views and temporal aggregation |
| Time and observation process | Date role; resolution; observed cadence per series; timezone; coverage/gaps; expected observation process; complete/partial periods; fiscal/business calendar | Trend/cycle views, irregular-observation dots, date scaffolds, meaningful aggregation and endpoint comparisons |
| Calendar enrichment | Applicable jurisdiction/subdivision; weekend/business-day definition; holiday calendar and observed-date convention; enrichment source | Calendar groups, shading, holiday-related investigation and dense temporal layouts |
| Monetary enrichment | Nominal/already adjusted status; currency; relevant geography/index; base period; index coverage and source | Clearly labelled inflation-adjusted comparisons with nominal values retained |
| Geography | Place meaning and level; geographic scope; coordinates/boundaries; matching evidence and unmatched records | Meaningful spatial comparisons and reliable map bindings |
| Comparison and profile support | Compatible observation grain, units and populations; group support; meaningful entity-level profile; redundant derived fields | Distribution comparisons, paired quantitative views, table lens, parallel coordinates and candidate clustering |

Calculation eligibility is contextual. A closing balance can support a sum across accounts at one time while requiring a different operation across time. A percentage with known components can support a weighted aggregate; a percentage alone does not supply those missing components. Distinct counts across overlapping categories are not a partition of the overall count.

## Establishment and provenance

User-confirmed statistical role: methods work behind the scenes to enrich metadata so Few’s flow is populated well. Useful splits/trends inform chart assignments and grouping. Retain their relevant fields, grain/population, support and provenance; no separate prominent findings experience is required. Exact methods and rules-versus-AI allocation remain for chart/data trials.

For each consequential determination, retain its value, evidence/source and origin (computed, source-declared, model-inferred or analyst-corrected). Record unresolved alternatives where material. An LLM-generated description remains an interpretation when supplied to a later decision model. Confidence scores require empirical evaluation; they are not proof of correctness.

Direct computations can establish observed keys, overlap, distributions and cadence on the supplied snapshot. Business context and documented definitions can establish intended grain, units, calendar and observation meaning. Models can interpret that evidence and propose typed judgements. Deterministic calculations and eligibility checks can then use those judgements. The division among specific tools remains undecided.

## Separate dataset knowledge from view definitions

User refinement: a Category × Segment comparison may use Country as an optional filter, or show a separate graph per country when the number of countries makes that practical. Generalise this as assigning dimensions to the central comparison, separate panels, or optional filtering according to the investigation and readability. It is not a fixed special rule for Country and not a blanket ban on dimension filters. Cardinality informs the panel-versus-filter choice; no numerical cutoff or deterministic-versus-AI selection method is settled. The metadata therefore supplies dimension meanings/relationships, group cardinalities and joint support; the view model uses these to choose comparison roles, panels and useful optional filters.

Do not treat every chart parameter as an intrinsic field property. The reusable templates/rules also need explicit definitions for:

- Quantile estimators, plotting positions, bin edges/closure and box-whisker conventions.
- Percentage/reference populations, comparison order and sign, and filtered-view calculation scope.
- Temporal aggregation, moving windows, indexing, lead/lag offsets and missing-period treatment.
- Horizon baselines/bands/scales, fitting/transform choices, and aligned versus independent axes.
- Bound fields, calculations, available controls and provenance of displayed derived values.

These definitions belong to the view/rule decision, informed by this metadata inventory. Dataset analysis supplies applicability and support; it should not independently invent a new chart design for each upload.

## Review interface: direction established; design deferred

The user wants a beautiful, fully populated interface showing what automated analysis established, with Snowflake Cortex as a reference. All generated information must be inspectable and amendable. Detailed interface design follows the information requirements; it is not the current decision to grill on.

The immediate task is to work backwards from every investigation and chart: identify the information required to determine whether to show it, what to bind, and how to calculate it. Compare industry semantic models and academic research, then exercise those requirements against representative analyst datasets. A field table or any other specific review layout has not been selected.

## Required output of this decision

For every investigation in the catalogue, preserve:

1. Its analytical question and prepared chart family.
2. The table-, field-, relationship- and context-level information it consumes.
3. Eligibility conditions, distinct from preferences for ordering or layout.
4. Valid field bindings, observation grain, calculation and denominator.
5. How each required fact can be established, including evidence and analyst corrections.
6. The reusable template policies and current exploration state it also needs.
7. Representative datasets and cases that can exercise those conditions.

This should yield a shared information model covering all seven sections, rather than a list of loosely defined column types. Research findings remain proposals until discussed; sample downloads establish a corpus, not proof that the rules generalise.

## Next validation work

Trace each catalogue investigation to these requirements and test the inventory on representative analyst datasets. Evaluate correctness and correction burden as well as coverage; do not claim generalisability from this conceptual inventory. Provider/library choices, thresholds and model performance remain unselected and untested.

## Worked dependency examples

These illustrate the level of specificity required from the research matrix; they are not final eligibility rules.

### Sales share versus customer share by category

Both might bind a category and produce bars, but require different knowledge. Sales contribution needs a valid sales calculation at the table's grain, compatible currency/units, and an explicit denominator. Customer contribution needs an entity key and distinct membership sets. A customer appearing in several categories makes each category's share of all customers meaningful as penetration, while those shares need not sum to 100%. The same visual template must not imply a partition merely because the bars are labelled percentages.

Required information therefore includes calculation identity, entity grain, membership overlap and denominator meaning. A numeric-field flag and category cardinality do not establish those facts.

### Hour-by-day heatmap

The presence of a timestamp and a number does not establish the view. It needs a meaningful observation process, supported temporal resolution, timezone/local calendar where relevant, enough observed coverage, a valid cell calculation, and a treatment of missing versus observed-zero cells. A collection of intermittent inspections differs from complete event records. Calendar groups and holidays require the applicable jurisdiction/business calendar. Cell density and display size influence presentation after semantic support is established.

Required information therefore spans the table, measure, time field, series membership and business context. Fine timestamps alone are insufficient; coarse dates cannot manufacture hourly observations.

### Quantile comparison versus scatterplot

A Q-Q comparison matches distribution positions across two groups and can compare different group sizes. A scatterplot pairs measurements on the same meaningful observation/entity. Both may display two numeric axes, but their data relationships differ. Q-Q needs compatible measure meaning/units, defined populations, group support and shared percentile calculations; a scatterplot needs valid paired values at a common grain. Neither should be selected merely because two numeric columns exist.

## Applying the requirements to the initial corpus

The [corpus report](research/sample-dataset-corpus.md) and [manifest](../data/samples/manifest.json) preserve actual downloads and direct profiles. The examples below connect those observations to the information model; they are not executed chart-selection results.

| Downloaded example | Observed property | Information the system must establish | Consequence for the framework |
|---|---|---|---|
| Superstore Orders | 9,994 rows, 5,009 orders; order membership overlaps across categories but not regions | Observation grain, entity identities and entity–dimension membership | Row counts, distinct-order counts and category/region contributions answer different questions |
| Superstore Orders | 1,871 negative-profit lines | Signedness at the chosen aggregation and denominator scope | Ranking remains useful; ordinary nonnegative composition cannot be assumed from the measure name |
| RWFD Financials | Assets/liabilities and sales/expenses coexist; proposed Month/Cost Center/Company combination is not unique | Actual row grain and contextual stock-versus-flow definitions | Temporal sum eligibility cannot be a blanket property of all monetary fields |
| RWFD Social Media | Candidate engagement ratio agrees on 1,168 supported rows and disagrees on 11 | Formula evidence, components, units and contradictory records | A rate needs a defined weighted aggregate and evidence; a plausible field description is insufficient |
| RWFD Hospital ER | 5,400 literal `None` referral values | Source tokens, missing-value semantics and category meaning | Automatic parsing must not erase potential categories before group comparisons |
| RWFD Call Center | `call_timestamp` has 31 distinct date strings | Parsed resolution and observation process, separately from field name | A timestamp-like name does not supply hour-of-day data for a heatmap |
| RWFD Supply Chain | Only one distinct order date in the primary sheet | Per-series coverage and supported time grains | Presence of a date does not establish a trend/cycle investigation |
| WoW Bike Sharing | Download is a spatial snapshot of bike status | Snapshot versus event/history grain, geographic roles and coordinate validity | Spatial/profile investigations are candidates; trip-duration and temporal change cannot be invented |
| WoW Denver Weather | Seven rows in the primary temperature sheet | Coverage, measurement units and available supporting context | Short-term observations do not establish annual seasonality |
| WoW Stocks | Sales equals Close on every row | Derivation/redundancy evidence and price-versus-volume semantics | Different labels alone do not justify duplicate relationship views or common time aggregation |

Raw HR also supplies an explicit boundary case with substantial empty/duplicate records. It should test profiling and assumption visibility, rather than silently redefine the app's prepared-input scope as a cleaning workflow. No source records have been repaired.
