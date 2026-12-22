# Information needed to populate Few’s framework

## Status and evidence

This is a research-backed **proposed information contract**, derived backwards from the complete [investigation catalogue](../investigation-framework.md). It answers what initial analysis must know to choose, bind and calculate the prepared views. It does not choose an inference vendor, build an engine, settle every chart default or redesign the metadata review interface. The user has specified a polished interface prefilled with the complete automated analysis; interface refinement is deferred.

The companion [machine-readable matrix](chart-requirements-matrix.json) contains **48 stable investigation IDs across seven sections and 25 reusable knowledge keys**. Each row separates required knowledge, semantic eligibility, derivation, field bindings, template/view policy and supporting sources. Shared requirements and conditional enrichment requirements are explicit. The JSON is a proposed requirements artefact, not executable rules or evidence of tested generalisability.

Primary sources actually inspected: official Snowflake Labs semantic-model source, Tableau Document API, Looker SDK metadata, Microsoft Power BI visual capabilities schema, dbt semantic documentation, Vega-Lite documentation source, and author-maintained Draco, CompassQL, Sherlock and Sato research repositories. Current hosted Snowflake/Tableau/Microsoft/Looker documentation, author-hosted PDFs, VLDB and arXiv returned domain-policy HTTP 403; some guessed GitHub documentation paths returned 404. **The full academic papers and current native Snowflake editor were not reviewed.** Academic findings below are deliberately bounded to the author-maintained companion material and inspected source. No models were run or chart rules benchmarked.

## Main finding

The needed information is richer than a list of column types or one default aggregation per field. It comprises:

1. **What the table represents:** row/entity grain, observation process, business scope, existing aggregation and population.
2. **What the fields mean:** parsing, measurement/identifier/dimension roles, units, category order, dates and geography.
3. **What relationships hold:** entity memberships, hierarchy, overlap, compatible pairing, repeated totals, formulas and weights.
4. **What computations preserve that meaning:** validity at a particular grouping and time grain, with explicit denominators and output meaning.
5. **What the data supports:** actual ranges, signs, missingness, ties, density, per-group support, cadence and completeness.
6. **What external context can enrich it:** relevant calendars, geographic references and price indices, with matching and provenance.

This knowledge can be assembled once and reused throughout the framework. Certain support facts must also be recomputable after filters or changes of grain; “computed once” must not mean treating global support as valid for every filtered view. The required sources of knowledge differ, but this is one coherent initial analysis: measured evidence, contextual interpretation, automated judgements and corrections all populate the same contract.

## What to borrow from major data platforms

| Platform / inspected primary material | Classification or modelling concepts supported by source | Application here | Coverage limit of inspected material |
|---|---|---|---|
| **Snowflake Labs Cortex Analyst Semantic Model Generator** and protobuf [S1] | Field names/descriptions/synonyms, expressions and data types; dimensions/time dimensions/facts; separately defined metrics, keys and relationships. `default_aggregation` is deprecated in inspected schema. README states generator replaced by native Cortex Analyst Semantic View Generator in Snowsight. | Keep source facts distinct from analytical calculations; generate and expose completed metadata; retain expressions, evidence and meaningful labels. | Historical generator/schema, not a verified current native Semantic Views contract. Source README describes minimal generation and curation; it does not establish this app’s attainable accuracy. |
| **Tableau official Document API** [T1] | Separate field `datatype`, `role` (dimension/measure), analytical `type` (quantitative/ordinal/nominal), calculation, description, alias and default aggregation. | Do not collapse storage type, semantic role and operation into one label. A numeric category or ID is not automatically a quantitative axis. | API is an inspectable subset of workbook metadata, not an exhaustive account of current Tableau semantics or automatic classification. A default aggregate does not specify all valid computations. |
| **Looker official API 4 SDK** `LookmlModelExploreField` [L1] | Field category, type, numeric/time flags, primary-key status, expression, filters, drill fields and enumerations; available timeframes, fiscal-month offset, week-start day and timezone conversion metadata. | Capture meaningful field roles and supported operations/controls, not just types. Explicit business-calendar/time context belongs in the initial knowledge. | SDK exposes authored metadata. Presence in a contract is not evidence it can all be inferred correctly from values. Full LookML aggregation semantics not independently reviewed here. |
| **Microsoft Power BI visual capabilities schema** [P1] | Roles `Grouping`, `Measure`, `GroupingOrMeasure`; visual binding mappings, role cardinality ranges, hierarchy-related conditions and reduction strategies. | Give each prepared template a declared data contract: required roles, number of bindings, relationships and supported shape. | This is the **visual** contract, not the complete Power BI semantic model. It does not establish business additivity, source grain or observation meaning. |
| **dbt / MetricFlow semantic documentation** [D1] | Semantic entities/dimensions, measures/metrics, explicit aggregation, percentile parameters and non-additive dimensions. Bank balances illustrate why aggregation over time differs from aggregation across entities. Newer specification replaces legacy measures with simple metrics. | Model permitted operations as conditional on grouping/time dimensions and grain. Preserve ratio components, weights and time-selection rules. | An authored metrics model supplies valuable concepts; it does not by itself cover individual distributions, visual density, observation processes or all enrichment context. Pin a version before implementation. |

The transferable pattern is **typed facts + relationships + explicit computations + template contracts**. Copying one vendor’s schema wholesale would leave gaps relative to Few’s full framework. This is a comparison of inspected contracts, not a claim that those companies have no additional features.

## Academic work and visualization grammars

**Sherlock (Hulsebos et al., KDD 2019)** labels columns with semantic types such as name/address. Its author repository describes character statistics, word/paragraph embeddings and column statistics, with a 78-class original trained model. **Sato (Zhang et al., VLDB 2020)** extends semantic typing with table context, topic modelling and structured prediction across columns. The author README explicitly distinguishes contextual typing from single-column predictions. [A2]

These support using the whole table and source context to interpret fields, rather than relying only on dtype or names. Their inspected output is semantic labels, **not a complete grain/additivity/denominator/calendar contract**. We have not established their accuracy on contemporary curated business datasets, and choosing these older models is not implied. An LLM/Jev pipeline could supply related judgements against this richer contract; that remains to evaluate.

**Draco / Draco 2 (VIS 2018 / VIS 2023)** represents visualization design knowledge as constraints, with hard validity constraints and weighted preferences. Inspected schema facts include row count, primitive type, uniqueness, entropy, range, standard deviation and field relevance; task facts distinguish reading individual values from aggregate summaries. Source constraints check such things as incompatible scale/type combinations and nonpositive log domains. [A1]

This is a useful structural precedent: distinguish **eligibility constraints** from **ranking preferences**. But checking “numeric input” is not enough to permit summing a balance or percentage. Draco’s inspected primitive/statistical schema is not the business-semantic contract required here, and not every built-in rule should be treated as universal best practice without inspection.

**CompassQL / Voyager 2** separates specification constraints, candidate enumeration, grouping/nesting and ranking. Its inspected schema builds field profiles and transformed cardinalities, including bins/time units; it uses heuristics for low-cardinality integers and potential keys. [A3] This supports reusable schema evidence and an explicit separation of which views are valid from which appear first. Its heuristics should be tested against numeric IDs and ordinal codes rather than adopted as semantic truth.

**Vega-Lite’s formal grammar** separates nominal/ordinal/quantitative/temporal/GeoJSON encoding types, explicit aggregations and temporal transforms. Its aggregation documentation distinguishes input-row count, valid-value count and distinct count. Time-unit documentation distinguishes chronological year-month from recurring month and local time from UTC. [V1–V3] These are useful contract concepts even if the renderer is ECharts. They describe how an expression executes, not whether that expression makes business sense.

The source evidence therefore supports a layered design: semantic typing informs interpretation; analytical semantics establish meaningful calculations; template constraints establish required bindings; descriptive support and preferences guide layout/order. The complete Few information contract remains an application-specific synthesis.

## Proposed information contract

The stable machine keys below refer to information that initial analysis establishes or makes computable. They are not a requirement to show all raw statistics as editable metadata or to populate every optional annotation for every field.

| Keys | Information to establish | Principal consumers |
|---|---|---|
| `context`, `grain` | Business population/scope; event, snapshot or aggregate table; row unit and entity keys; sampling/weights; repeated entity totals | Counts, distributions, scatter points, time aggregation, entity profiles |
| `parse`, `roles`, `units` | Parsing/missing encodings; semantic role and description; units/currency; meaningful zero/differences/ratios; identifiers distinct from measurements | Every binding, scale and calculation |
| `profile`, `population` | Complete and valid counts, categories, signs/zeros, ranges/ties, missingness, density and support, recomputable at relevant view grain | Density/layout, transformations, distributions, fits and comparison support |
| `groups`, `hierarchy`, `overlap` | Membership and natural order; parent-child levels; overlapping/exclusive entity sets; population coverage and changing membership | Shares/counts, treemaps, contribution, drill-down, category combinations |
| `operations`, `components` | Permissible calculation at input/output grain and grouping/time dimensions; formulas, numerator/denominator, weights and derivation | All aggregations, ratios, indexing, growth and weighted comparisons |
| `pairing`, `distribution_comparison`, `relationships` | For point views: common observation key and valid pairs. For distribution comparisons: compatible quantities/populations without row pairing. Functional/derived dependencies and descriptive associations | Scatter/table lens, distribution comparisons, covariation, redundancy screening |
| `time_role`, `calendar`, `coverage`, `series` | Date role/resolution and process; timezone/fiscal/week context; per-series cadence, gaps, completeness/partial periods; stable series membership | Trends, dots, cycles, heatmaps, horizon, lead/lag, endpoint comparisons |
| `enrichment_calendar` | Applicable jurisdiction/subdivision, holiday source/observance, business weekends and relevant date mapping | Optional holiday/business-day groups and shading; not required for ordinary month/weekday extraction |
| `geography`, `enrichment_geo` | Level/namespace and geographic purpose; reliable coordinates/boundaries, CRS, parent geography, vintage/matching evidence | Filled maps and point/circle maps |
| `enrichment_prices` | Nominal/real status, currency, relevant price index/geography, base period and coverage/revision provenance | Inflation-adjusted comparisons |
| `profiles` | Coherent entity/item profiles, field representation and categorical/scale meaning | Parallel coordinates, profile selection/search, candidate grouping |
| `provenance` | Original evidence, computed/inferred/declared/corrected origin, source/metadata versions and derived lineage | Every consequential judgement and reusable app state |

Knowledge must be scoped at the level where it holds: dataset, field, entity, location, series, period or row. One column can contain multiple currencies or measurement units; holiday jurisdiction can vary by location and historical calendar; an as-of date for balances differs from a transaction event date. Preserve mapping fields, relationships and effective periods rather than force one dataset-wide annotation. External geocoding is conditional: reliable supplied coordinates/geometry can satisfy map requirements directly.

### Operation validity must be a relationship

Avoid a blanket `sum_allowed: true` field annotation as the whole model. A proposed operation record needs, at least:

- **Input:** source field/expression, input observation grain, intended population and relevant entity key.
- **Operation:** sum, row count, valid count, distinct count, mean, weighted mean, quantile, first/last snapshot, ratio or other named derivation.
- **Scope:** grouping dimensions and time grain, required components/weights, deduplication or snapshot selection where semantically justified.
- **Output:** output grain, unit, meaning and permitted comparisons; distinction between additive totals and non-additive results.
- **Evidence:** prerequisites, observed checks, contextual interpretation and correction status.

Examples: sum transaction revenue by region-month; distinct customers by category with overlap retained; last balance per account-month then sum across accounts; ratio of summed conversions to summed eligible visits. A mean of already-averaged rows can describe a distribution of group means, but does **not** recover the overall underlying mean without the required weights. Avoid forbidding every such view and avoid silently changing its interpretation.

### Eligibility, support and prioritisation answer different questions

1. **Semantic eligibility:** does the operation/binding answer a meaningful question for these fields and this grain?
2. **Support:** are usable observations, resolution and coverage sufficient for the intended calculation or representation? Record actual support; choose thresholds later.
3. **Prioritisation/layout:** among eligible views, which ordering, grouping and density treatment makes the page useful? Cardinality and descriptive evidence guide this stage.
4. **View state:** which filters, periods, transformations, baselines and brush selections currently apply?

No association/significance threshold is proposed as a universal visibility gate. Unremarkable but valid distributions remain part of the lay of the land. Optional holiday enrichment should not withhold ordinary cycle plots; a missing geographic match may affect the map binding while leaving categorical exploration intact.

## Coverage of the complete investigation flow

The JSON carries full per-row details. This index makes coverage auditable without mistaking one summary row for an entire section.

| Section | Stable IDs and covered investigations | Characteristic knowledge dependencies |
|---|---|---|
| Categories | **C01–C06:** ranking/shares; aligned sums/counts/averages; treemap; Pareto/deciles; endpoint slope; intervening trajectory | Valid values at grouping grain; overlap/whole; hierarchy and signedness; period comparability |
| Measures | **D01–D10:** detailed quantile; histogram; frequency polygon/group shape; strip/box; grouped boxes; distributions through time; multiple quantile panels; Q-Q; percentile differences; matching-quantile strips | Meaningful observation unit; support; shared measure/units and groups; quantile/bin conventions; detail retained |
| Space | **G01–G02:** filled boundaries; sized/coloured circles/points | Spatial purpose, level/namespace, correct geometry/point matching, quantity/denominator |
| Time | **T01–T16:** trend; moving average; variability references; changing distributions; percentages; covariation; indexing; distinct growth-rate candidate; horizon; average cycle; detailed cycle; dense heatmap; irregular dots; lead/lag; stacked measures; inflation | Observation process plus valid temporal operation, cadence/coverage, calendar/series; conditional external enrichment |
| Quantitative relationships | **R01–R06:** granular scatter; linear fit; nonlinear smooth; transformed views; density/faceting; table lens | Same meaningful point/profile grain, missing pairs and units; domain/support; row alignment |
| Categorical relationships | **X01–X03:** crossed-category bars; aligned metrics; faceted relationships | Joint groups and support; overlap/redundant hierarchy; consistent metrics/axes |
| Multivariate profiles | **M01–M05:** parallel coordinates; brushing; filtering; profile search candidate; clustering candidate | Stable item identity, coherent profile construction and representation; selection population; meaningful similarity |

### Cross-cutting template policies are not hidden column metadata

A reusable template/rule definition must separately specify the following, using dataset knowledge to choose supported settings:

- **Percentages:** exact whole, filter/reference scope and signed/zero-denominator treatment. “Percent of total” alone is incomplete.
- **References:** whether categorical mean/IQR summarise current plotted group values or another fixed population. This differs from source-row mean and from within-group distribution quartiles.
- **Distributions:** quantile estimator versus observation plotting position, bin edges/closure, shared bins, normalization denominator, whisker/outlier convention. A Q-Q plot compares matching distribution positions; it does not require paired people.
- **Time:** selected resolution/aggregation, calendar extraction versus chronology, missing/zero policy, moving window, baseline and endpoint periods, horizon bands/overflow, lag direction/unit and display-time lineage.
- **Comparison:** common versus independent scales, zero/equality references, units, sample support and group ordering.
- **Interaction:** filters versus brushing, scope of recomputation, reversible exclusions, selected transformations and persisted view state.

For example, a horizon baseline is a view definition; the dataset needs meaningful values/units, valid time aggregation and support for that definition. Band thresholds are template policy. A heatmap cell needs meaningful temporal coordinates and a valid calculation, not merely two extractable date parts. Default renderer timezone/week conventions should not silently define business meaning.

## Establishing the information automatically

This is an evidence-routing proposal, not a library decision:

| Stage | Concrete outputs | Limits / next consumer |
|---|---|---|
| Parse and profile | Logical parse candidates; counts/ranges/signs, category sets, keys/dependencies, duplicate/repeated values, per-series date intervals and missingness | Exact observed snapshot evidence; does not alone establish intended business meaning |
| Interpret table and fields | Description/roles/grain/unit candidates, event/snapshot/aggregate meaning, date/business/calendar/geography interpretation | Use names, representative values, full-data profiles, available dictionary/context and cross-column evidence; generated descriptions remain interpretations |
| Test relationships and operations | Membership overlap, formula consistency, aggregation candidates at stated grain, support by group/time and compatible pairings | Numerical agreement supports but does not prove intended formula; retain evidence and alternatives |
| Establish enrichment context | Calendar/holiday mapping, geographic matches, relevant index/base mapping | Separate contextual selection from exact external lookup/matching; preserve unmatched coverage/source versions |
| Derive template bindings | Applicable stable chart ID, fields/expressions, calculations, output units/grain, support and available controls | Eligibility before ordering/layout; policy held in reusable templates; preserve reasons and dependencies |

The contract should distinguish measured observations from interpretations without requiring analysts to manually populate every item. The product objective remains a fully populated automated result that can be corrected. Correctness and correction burden must be evaluated rather than assumed from a confident model response.

## Worked local evidence: Superstore overlap

The accompanying dataset task supplied `data/samples/flat/tableau_superstore__orders.csv`. The parent’s independent pandas check found 9,994 lines, 5,009 distinct orders, 793 distinct customers and 1,871 negative-profit lines. Of the observed orders, 1,717 span categories and none span regions. Of customers, 772 span categories and 766 span regions. Summed category-level distinct customers equal 2,182; summed regional distinct customers equal 2,501; both exceed the overall 793.

This is a useful **observed example**, not an inference about all future Superstore/business data. It demonstrates why `overlap` is scoped to the entity and grouping: region-based order counts can partition this snapshot while region-based customer counts do not. It also demonstrates why signed profit can remain a valid ranking quantity while ordinary treemap area/share rules need separate conditions. Dataset acquisition metadata and exact source provenance are maintained by the corpus task; this report does not independently re-audit them.

## What remains to establish

The conceptual inventory is now traceable to every supplied investigation. The next substantive work is to instantiate it against the representative corpus: label expected meanings/calculations, see which knowledge can be computed/inferred/enriched, and identify actual gaps. A few polished tables cannot validate all 48 bindings. In particular, test snapshot balances, repeated aggregate totals, weighted rates, overlapping sets, mixed units, irregular observations, calendar jurisdictions, temporal exposure/partial periods and incompatible geographic levels.

The research does not settle numeric layout thresholds, inference accuracy, statistical ranking thresholds, providers, latency, acceptable error rates or detailed interaction defaults. It also does not prove the inventory exhaustive for every possible dataset. It provides a concrete, auditable starting contract rather than another broad checklist of types.

## Sources inspected

Source IDs also appear in the JSON. A row’s sources inform constituent concepts; the full proposed rule is our synthesis from the user’s catalogue, not a claim that a vendor specifies that exact Few chart.

- **F0:** [Local investigation framework](../investigation-framework.md): user-supplied purposes, sequence, chart behaviour and candidate/open distinctions.
- **S1:** [Snowflake official generator README](https://github.com/Snowflake-Labs/semantic-model-generator/blob/main/README.md) and [protobuf](https://github.com/Snowflake-Labs/semantic-model-generator/blob/main/semantic_model_generator/protos/semantic_model.proto). Replacement notice, minimal-generation/curation statements and field/metric definitions inspected. **Historical schema, not current native editor verification.**
- **T1:** [Tableau official Field source](https://github.com/tableau/document-api-python/blob/master/tableaudocumentapi/field.py), especially `_ATTRIBUTES`, `_METADATA_ATTRIBUTES` and `default_aggregation`.
- **L1:** [Looker official API 4 model source](https://github.com/looker-open-source/sdk-codegen/blob/main/python/looker_sdk/sdk/api40/models.py), especially `LookmlModelExploreField` and `Category`.
- **P1:** [Microsoft official Power BI visual capabilities schema](https://github.com/microsoft/powerbi-visuals-api/blob/main/schema.capabilities.json), especially `dataRole.kind`, `dataViewMapping.roleCondition` and binding/reduction definitions.
- **D1:** [dbt measures/non-additive dimensions](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/measures.md), [semantic models](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/semantic-models.md) and [latest-metric migration](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/latest-metrics-spec.md). Source snapshots preserved from preceding metadata research; non-additivity and percentile sections reread here.
- **V1:** [Vega-Lite aggregation documentation source](https://github.com/vega/vega-lite/blob/main/site/docs/transform/aggregate.md).
- **V2:** [Vega-Lite encoding types source](https://github.com/vega/vega-lite/blob/main/site/docs/encoding/type.md).
- **V3:** [Vega-Lite time unit source](https://github.com/vega/vega-lite/blob/main/site/docs/transform/timeunit.md).
- **A1:** [Draco2 author README](https://github.com/cmudig/draco2/blob/main/README.md), [schema facts](https://github.com/cmudig/draco2/blob/main/docs/facts/schema.md), [task facts](https://github.com/cmudig/draco2/blob/main/docs/facts/task.md), [hard constraints](https://github.com/cmudig/draco2/blob/main/draco/asp/hard.lp), [soft constraints](https://github.com/cmudig/draco2/blob/main/draco/asp/soft.lp). Papers linked there: Draco (VIS 2018) and Draco 2 (VIS 2023); full PDFs not accessible here.
- **A2:** [Sherlock author README](https://github.com/mitmedialab/sherlock-project/blob/master/README.md), citing *Sherlock: A Deep Learning Approach to Semantic Data Type Detection* (KDD 2019), and [Sato author README](https://github.com/megagonlabs/sato/blob/master/README.md), citing *Sato: Contextual Semantic Type Detection in Tables*, PVLDB 13(12), 1835–1848, DOI [10.14778/3407790.3407793](https://doi.org/10.14778/3407790.3407793). Full papers not accessible here.
- **A3:** [CompassQL author README](https://github.com/vega/compassql/blob/master/README.md), [schema implementation](https://github.com/vega/compassql/blob/master/src/schema.ts) and [Voyager author README](https://github.com/vega/voyager/blob/master/README.md). Query components, profiles and heuristics inspected. Linked CompassQL/Voyager2 full papers not accessible here.
- **R0:** [Preserved statistical/model research](tabular-models-and-relevance.md), particularly clustering representation, support and evaluation qualifications.

Most newly fetched GitHub files use moving `main`/`master` refs; local inspected snapshots, manifests and failed-fetch records are under `/workspace/scratch/chart-metadata-sources/`. Pin exact release/commit versions before implementing against any API. The local snapshots establish what was inspected; they are not an archival promise or deployed dependency selection.
