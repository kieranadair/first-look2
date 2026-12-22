# Initial-analysis classification contract — discussion draft

Status: working information baseline recorded in [Define the metadata needed to populate Few’s framework](https://github.com/kieranadair/first-look2/issues/2#issuecomment-7936098050). Chart/data trials will refine it and determine where deterministic rules suffice versus where AI judgement helps. This is not a final implementation schema, selected inference pipeline, or validated automation system. See the [48-investigation matrix](research/chart-requirements-matrix.json), [source research](research/chart-metadata-requirements.md), and [worked cases](classification-worked-cases.md).

## What initial analysis produces

The system populates the whole contract automatically, with or without the analyst’s optional dataset description. The analyst reviews the completed interpretation and corrects errors. See the [agreed acquisition workflow](metadata-acquisition.md#agreed-workflow).

Latest simplification: establish the [dataset properties that generate the investigation](dataset-capabilities.md). No predefined business metric catalogue is required. Totals, counts, distinct counts, averages and meaningful ratios are generated from allowable operations and entity grain. Calculation records below describe the resulting expressions, semantics and lineage; they are not individually authored metric definitions or mandatory semantic-model tasks.

A description of the dataset that supports meaningful calculations, plus a traceable set of candidate bindings for Few’s prepared investigations. These are distinct outputs: a field’s meaning persists across views; a calculation’s support can change with grouping and filters. Few supplies coverage. Analyst briefing supplies context for interpretation, not a list of questions that limits coverage.

The records below describe information and relationships. They deliberately leave serialization, storage, inference providers and detailed review layout undecided. Most records should be generated automatically; this is not a form the analyst must fill out.

| Record | Minimum contents | Scope and consumers |
|---|---|---|
| Dataset | Identity of input; row count; source sheet; description; population/scope; event/snapshot/aggregate interpretation; candidate and intended row grain; source definitions/context; coverage limitations | One prepared flat table. Counts, distributions and entity construction depend on this. Auxiliary workbook sheets are not silently joined. |
| Field | Stable identity; original name; description; physical representation; logical parse; semantic roles; quantity/identifier/category/date/place meaning; source/derived status; natural category order if present | Roles can coexist: age is a measurement that can also support meaningful bins. Numeric storage alone is not a measurement role. |
| Parse interpretation | Encoding/locale; accepted representations; empty/source tokens; invalid and nonfinite values; original values and interpretation evidence | Field or conditional subset. Preserve literal `None` and identifiers before assigning missingness or measurement meaning. |
| Observation grain / entity | Row unit; entity key fields; intended identity; observed key uniqueness/completeness; entity repetition; sampling/weights; any source aggregation and repeated totals | A unique row key does not prove that a row is an order, customer or independent observation. Composite keys and context-dependent identities are supported. |
| Measurement | Quantity kind; unit; currency where relevant; meaningful zero/differences/ratios; stock/flow/rate/score interpretation; valid domain and resolution | Field or mapping by row/entity/location/period. Mixed units cannot become one annotation merely because they occupy one column. |
| Profile / support | Counts of rows/valid/missing/invalid/distinct values; signs/zeros/range/ties; category membership/frequencies; distribution/density summaries; support by relevant group/period | Measured on this snapshot and recomputable within a selected population. Descriptive evidence, not significance-based admission to Few’s framework. |
| Relationship | Participating fields/entities; relationship kind; direction/context; observed counterexamples; semantic interpretation | Functional dependency, hierarchy/drill path, membership overlap/partition, formula, duplicate-equivalence, paired values or compatible distributions. These are different relationship kinds. |
| Time description | Date role; point/interval meaning; parsed resolution; timezone interpretation; calendar/week/fiscal context; series identity; observed cadence/range/gaps; expected observation process; exposure/partial-period status | Per date role and series where necessary. Date precision, recording cadence and business process remain separate facts. |
| Geography | Place role/level/namespace; contextual identity; coordinates/geometry and CRS where supplied; parent context; match quality/unmatched cases | Geography may be categorical without a usable map. Reliable supplied geometry needs no external geocoding step. |
| Enrichment | Kind; applicable population and mapping; source/version; match/coverage; external values; business interpretation | Holidays/business days require jurisdiction and observance; boundaries require level/vintage; inflation requires monetary basis, relevant index and reference period. Enrichment is conditional on the investigation. |
| Calculation | Generated expression and reusable operation template; inputs; input grain/population; components/weights; group/time scope; operation prerequisites; result meaning/unit/grain; eligibility and evidence; derivation lineage | Generated automatically from dataset properties, without a predefined metric catalogue. Source fields and derived fields use the same downstream semantic contract. |
| Comparison / profile | Observation key and aligned fields for paired points; alternatively distribution populations/compatible units; or one coherent entity profile with field derivations | Scatter pairing is not Q-Q correspondence. Parallel-coordinate lines need deliberately constructed profiles. Clustering additionally needs a meaningful feature/distance representation. |
| Investigation binding | Stable matrix ID; fields/calculations; population and output grain; support; prerequisites; template-policy references; available operation/control prerequisites; reasons | A candidate prepared view. Layout/ranking follows eligibility and support; no model invents a fresh chart design for each dataset. |
| Determination / evidence | Subject and scope; proposed value; origin; evidence references and checks; competing interpretations/contradictions; analyst amendment if any; dependants | Applies to consequential facts in every record. A model description is interpretation, not a source declaration. A score is not proof. |

The scope of any claim must be representable: dataset, field, entity, group, series, location, period or an explicit subset. Where currency/calendar/unit depends on other columns, store the mapping and effective period rather than flattening it into a dataset-wide assertion.

### Time: absence, recording increment and allowable granularities

User clarification: establish whether missing records mean no activity or no observation. A store's complete sales records can support zero sales on a day with no transactions; occasional pond water-quality readings leave unobserved intervals, not zero water quality. This comes from the dataset's process and coverage, not date spacing alone, and can vary by series or span. This is core classification information for ordinary time views, not exceptional error handling.

Capture separately:

- Date/datetime role and actual precision; typical observed recording increment/cadence, including irregular recording.
- Use the existing temporal property `absence_meaning` for missing records. Apply zero to activity counts and totals for `zero_activity`. Leave a gap for `no_observation` or `unknown`. An absent record and an empty field in an existing record are distinct. A mean with no observations remains undefined.
- Contextually allowable chronological granularities and recurring groups, with the valid measure calculation at each. Daily sales may roll up to weekly/monthly totals; a monthly aggregate does not reveal daily observations. Fine timestamps do not make every fine-grained display meaningful.
- Consequences for scaffolding, gaps, connection of points, cycle summaries and heatmap cells. A generated date is a display scaffold, not an observation.

The initial analysis should determine these together so templates can populate sensible time views and controls. Detailed implementation and provider choices remain open.

### Practical breadth and construction defaults

User correction: curated analyst inputs will usually contain the selected ratio or its components, rather than every alternative. A quirk in one sample must not drive a new exception-handling workflow or block this planning stage. Ratios belong among the sums/counts/averages calculations when meaningful; other useful eligible views can coexist and the analyst can scroll to what helps. Possible construction-time AI/Jev defaults and view toggles remain options, not selected mechanisms. Preserve basic calculation meaning without demanding a product decision for each sample discrepancy.

## Calculation contract

Each reusable calculation needs:

1. **Purpose and inputs:** generated result label; source fields or other calculations; quantity meaning; observation/entity identity; input population and grain. A label does not require a separately authored business metric.
2. **Expression:** explicit operation and ordered stages. `SUM(Sales)/COUNTD(Order ID)` differs from mean row Sales. `last balance per account-period → sum accounts` differs from summing every balance observation.
3. **Applicability:** compatible units, membership, input granularity, components/weights, date roles and valid denominator/domain. State conditions under which the expression is meaningful.
4. **Grouping and time:** permitted dimensions/levels; time bucketing and selection semantics; treatment of repeated aggregates and changing membership. Do not authorize silent deduplication to force eligibility.
5. **Population and missingness:** which rows contribute to each component; pair/component completeness; denominator exclusions; treatment of zero, missing and partial exposure. Numerator and denominator need a compatible population, not necessarily identical row sets for every kind of business metric.
6. **Output:** meaning, unit, grain, format, zero/negative/domain behaviour and eligibility for subsequent calculations. Reassess aggregation after derivation; a sum’s result and a ratio’s result have different rollup rules.
7. **Evidence and result:** supporting determinations/checks; unmet prerequisites or violated conditions; actual support; downstream bindings. Unsupported on this input is different from intrinsically meaningless.

Eligibility should describe a rule and its scope, rather than enumerate every possible grouping combination. Evaluate applicable conditions when generating a binding or changing a view. Exact rule representation remains a later implementation choice.

### Initial operation families to describe

| Family | What must be distinguished | Framework use |
|---|---|---|
| Counts | Rows; valid values of a specified field; distinct entities; explicit treatment of missing keys and overlapping memberships | Category distribution, ratios, spatial/time totals, profile support |
| Totals | Additivity across dimensions versus across time; compatible units; repetition of source totals | Ranking, composition, category combinations, temporal measures |
| Centres / summaries | Mean of which observations; median/quantiles; weighted mean with known weights; summary of supplied group means versus recovery of an underlying overall mean | Counts/sums/averages and detailed-to-summary distribution flow |
| Ratios | Existing supplied ratio; recomputed component ratio; ratio of sums/counts; mean of row ratios; denominator population/zero policy | Useful derived averages/rates, contribution, comparisons |
| Snapshot selection | As-of role, entity, time order, multiple observations, missing coverage and meaning of first/last | Balances and state observations without temporal double-counting |
| Business derivation | Named compatible roles, formula, reference date/calendar if needed, resulting unit/grain | Elapsed delivery duration or tenure candidates, then ordinary Few investigations |
| Temporal comparison | Period values, common scope, partial periods, difference versus relative change versus index100, valid baseline | Endpoint/trajectory, indexing, growth, lead/lag |
| Enriched derivation | Mapping/coverage/source; appropriate calendar, boundaries or monetary index; output interpretation | Holidays, geography and inflation |

This is bounded by the existing investigation catalogue. It does not authorize arbitrary business formulas. Transformation, quantile, bin, window and comparison conventions remain explicit reusable calculation/template definitions rather than hidden library defaults.

## Composition and overlap

User-set rule: part-to-whole uses percentages; sums/counts/averages comparisons show the actual result of the respective calculation.

A composition binding additionally states the whole, membership and denominator. `COUNTD(Customer ID)` by Category can be a useful absolute count despite overlapping membership. Dividing each by all customers describes penetration, not a partition summing to 100%. Do not silently offer that as ordinary part-to-whole or normalize summed overlapping distinct counts and call the result a share of unique customers.

Signed measures remain useful for rankings, distributions, relationships and colour. Ordinary treemap area requires nonnegative additive leaf sizes. Examine signedness at the actual binding grain: negative rows do not prove that every grouped total is negative. Signed contribution/Pareto presentation remains an open template choice. Categorical contribution drill-down retains parent bars and the original whole-total denominator for both parents and children; do not normalize children to their parent total.

## From knowledge to a populated investigation

For each matrix row:

1. Resolve required knowledge and any conditions that activate optional enrichment.
2. Identify meaningful fields, observation populations and calculation candidates.
3. Evaluate semantic prerequisites, then compute support for the proposed grain/population.
4. Produce bindings and reasons: supported, conditionally supported pending named context, unsupported by this table, or contradicted by evidence. These are proposed internal distinctions, not selected review-screen badges or a requirement to block the whole app.
5. Apply the prepared template’s design policies and organize the eligible bindings broadly without redundancy. Statistical/model results can inform order and adaptations; ordinary patterns still belong.
6. On changes to metadata, grouping or interactions, revisit dependent calculations/support according to the investigation. Filtering is purposeful removal for clarity/inspection, not universal population selection or automatic percentage rebasing. Brushing retains context. Categorical drill-down adds detail while retaining original bars and the same whole-total denominator.

Actual interactions depend on this output. A drill control consumes a meaningful path; a temporal-grain control consumes permissible aggregation and coverage; a brush consumes stable observation/profile linkage; a bin control consumes measurement domain and preserved values. The presence of a renderer feature alone does not establish a valid data operation.

## Traceability to all 25 matrix knowledge keys

| Matrix keys | Contract records supplying them |
|---|---|
| `context` | Dataset and supplied source/business context |
| `parse` | Field and parse interpretation |
| `roles` | Field semantic roles |
| `grain` | Observation grain/entity; calculation input/output grain |
| `units` | Measurement and scoped mappings |
| `profile`, `population` | Profile/support, dataset scope, calculation population |
| `groups`, `hierarchy`, `overlap` | Relationship and scoped membership; field natural order |
| `operations`, `components` | Calculation; formula/weight relationships |
| `pairing`, `distribution_comparison` | Comparison/profile, with separate meanings |
| `time_role`, `calendar`, `coverage`, `series` | Time description and scoped support |
| `geography`, `enrichment_geo` | Geography; boundary/matching enrichment when required |
| `enrichment_calendar`, `enrichment_prices` | Scoped enrichment and derived calculations |
| `relationships` | Relationship and descriptive comparison evidence |
| `profiles` | Comparison/profile and entity-level calculations |
| `provenance` | Determination/evidence and lineage throughout |

The matrix remains the detailed list of all 48 consumers, including candidate investigations. This contract adds concrete record contents; it does not replace their required/conditional distinctions.

## Establishment and review

Acquisition is developed separately in [Establishing analytical metadata](metadata-acquisition.md), with a [25-key recipe inventory](research/metadata-acquisition-recipes.json) and [cross-dataset design trials](research/metadata-acquisition-trials.md). These distinguish measured evidence, manual semantic hypotheses and expected binding consequences; they do not constitute an automated inference system.

Python profiling/checks can establish observed properties and test interpretations. Source definitions and business context support intended semantics. LLM/Jev judgements can propose meanings and operation applicability using that evidence. Libraries can supply computation and external matching. These are candidate responsibilities, not a validated or selected pipeline.

The first screen should be populated with the resulting descriptions, roles, meanings, relationships, calculations and context; source observations and evidence should be inspectable, and interpretations amendable. Corrections must affect dependent bindings. The analyst should not be forced to understand serialization, fill every statistic, or design charts. Detailed visual layout is deferred.

Next, exercise this working baseline against the prepared charts and representative datasets. Label expected outputs, distinguish observed facts from assumed meanings, and inspect investigation prerequisites. Use results to refine the contract and determine where deterministic rules suffice versus where AI judgement helps. The current manual examples do not establish generalisability or inference accuracy.
