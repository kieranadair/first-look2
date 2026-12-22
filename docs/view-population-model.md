# Populating the prepared analytical views — discussion draft

Status: working rule model recorded in [Define how metadata populates reusable analytical views](https://github.com/kieranadair/first-look2/issues/3#issuecomment-7936611338). The decision is resolved at the shared model level; detailed defaults and rules-versus-AI allocation still require chart/data trials. The [classification contract](classification-contract.md) is the working information baseline. No view engine, rendered prototype or AI selection benchmark exists. The user directs testing on our charts and datasets to determine whether deterministic rules or a mix with AI decision-making is useful.

## Construction model

Use [enabling dataset properties](dataset-capabilities.md) to generate operations and investigation assignments. There is no required predefined metric catalogue. Compatible sums/counts and entity grain generate meaningful averages and ratios; distribution/time/joint properties inform transformations and presentation. Hierarchies and defaults can reduce upfront rendering while retaining access to all passing assignments.

Latest user-directed inclusion policy: build and display **all** investigation bindings that pass their metadata-based criteria. There is no top-K or interestingness gate. Grouping, ordering and initial control settings organise that full eligible set; they do not justify omitting passing assignments. See [Chart build flags](chart-build-policy.md) and the [48-variant criteria registry](research/chart-build-criteria.json).

Each investigation in the [catalogue](investigation-framework.md) consumes the information identified by the [48-investigation matrix](research/chart-requirements-matrix.json). Prepare the chart design once, then populate it from dataset-specific assignments. Field selection can involve interpretation without asking a model to invent the visual design.

Three concepts need distinct responsibilities:

| Concept | Contents | Changes when |
|---|---|---|
| Prepared template | Investigation/purpose, required data roles, visual encodings, calculation conventions, layout adaptations and supported interactions | We improve the reusable design using evidence from chart/data trials |
| Dataset binding | Template identity; assigned fields and calculations; observation grain; groups/series; context; initial settings; available controls and supporting reasons | Initial construction selects meaningful assignments, or metadata/field selections change |
| Exploration state | Active filters, selected periods/grain, brush, drill level, bin width, comparison groups, transformation or window where supported | Analyst explores through direct controls |

These are proposed conceptual boundaries, not a storage architecture. The system should build a useful complete initial investigation, not ask the analyst to configure these records.

## Proposed construction sequence

1. **Establish dataset knowledge.** Use the working contract, including meaning, contextual operation eligibility and observed support. Candidate tools include Python, libraries, LLMs and Jev; tool allocation is open.
2. **Construct meaningful calculation candidates.** Include supplied measures, valid counts/totals/centres/ratios and framework-relevant derivations. Carry output units and grain into subsequent uses. Avoid an arbitrary cross-product of every numeric field and arithmetic operation.
3. **Assign candidates to investigations.** Use each template's required roles, observation grain and contextual prerequisites. For example, a distribution compares individual values at a declared grain; a contribution view needs a meaningful whole; a scatterplot needs meaningful paired measurements.
4. **Check support and choose an adaptation.** Compute actual group sizes, cardinalities, density, signedness, time resolution/coverage and so on. Support can change layout, controls or eligibility for a particular representation. It does not suppress ordinary valid distributions because they lack surprising results.
5. **Populate the section in Few's order.** Retain broad useful coverage and complementary views. Group related views thoughtfully. Do not reduce the page to one highest-scoring chart or ask analysts to select all fields before seeing results.
6. **Set initial choices and available controls.** Use the knowledge required for each operation. Deterministic or AI-assisted selection can be evaluated here as well as in assignment. Specific default algorithms and UI layouts remain open.
7. **Apply interactions according to their purpose.** Filtering removes data only when removal helps clarity/inspection. Brushing retains context; drill-down adds detail while retaining parents and, for categorical contribution views, the original whole-total denominator. Revisit affected results according to that investigation’s calculation semantics; do not automatically rebase every percentage/reference after hiding data.

Do not require a statistical finding to justify every chart. Equally, do not generate a new chart merely because an expression can execute. The test is meaningful coverage of Few's investigations on a curated dataset.

## Section-by-section application

| Section / matrix IDs | Bind and calculate | Prepared design / interactions |
|---|---|---|
| Categories C01–C06 | Dimension and meaningful measure/count; valid whole for composition; entity contribution; hierarchy if present; comparable endpoint/intermediate periods | Percentage part-to-whole; actual-value sums/counts/averages; natural order or ranking; peer reference/IQR; expandable levels; large-set treemap with valid size; concentration; slope-to-trajectory exploration |
| Measures D01–D10 | Meaningful numeric observation or declared entity aggregate; groups/populations; compatible distributions; actual support | Detailed quantile first, followed by informative summaries; adjustable bins; strips and boxes; shared scales/quantiles for comparisons; Q-Q/difference/companion views with explicit group order |
| Space G01–G02 | Meaningful geographic quantity; correct location identity/level; supplied or matched coordinates/boundaries; valid count/rate/amount | Prepared filled/point/circle designs with appropriate scale/legend; relevant place filters/levels. A geographic column alone is insufficient to manufacture a useful spatial comparison. |
| Time T01–T16 | Measure calculation, date role, process, series, cadence, absence semantics, allowed grains, coverage; additional context for enrichment | Trends/variability/distributions; relative comparisons; cycles; dense heatmaps/horizons; irregular dots; lead/lag and stacked measures; inflation. Controls depend on the specific binding, not merely a date field. |
| Quantitative relationships R01–R06 | Two meaningful paired quantities at a coherent observation/entity grain; group/profile fields; domain/density/support | Granular scatter first; eligible fits/transforms; grouping/faceting/density adaptations; table lens with aligned rows and independent column scales |
| Categorical relationships X01–X03 | Meaningful crossed dimensions and valid calculations; support for joint groups; paired values for faceted relationships | Small-multiple bars, aligned measures and faceted scatter; preserve comparison scales and distinguish hierarchy from independent crossing |
| Profiles M01–M05 | Stable item/entity profile with meaningful attributes and valid per-entity calculations; categorical meanings; support | Parallel coordinates with independent axes, brush/filter, candidate search/grouping. Clustering requires a suitable representation and remains a candidate rather than a mandatory construction step. |

This table is a rule-model index, not a substitute for the catalogue's detailed order, purpose and design requirements. Candidate investigations remain candidates.

## What to preserve versus remove

The user prefers more meaningful views within sensible limits. Preserve different observation grains, calculations and complementary investigations when they expose different aspects of the data. Sales per order and sales per customer are distinct, as are quantile and histogram views of the same observations.

Potential redundancy includes repeating the same binding/transformation with only a label change, or displaying both orientations of a symmetric comparison without additional purpose. Identical values alone are evidence to examine, not proof that two fields have identical business meaning. Exact grouping and default-selection policies need chart/data trials; no fixed chart-count cap is selected.

Many valid views may be present sequentially. Toggling or changing default assignments can be supported later without making manual configuration a prerequisite for the initial investigation.

## What the first trials should compare

Use the same prepared designs and labelled dataset knowledge while comparing alternative assignment methods. This helps distinguish a missing metadata requirement from a poor assignment, incorrect arithmetic or inadequate chart design.

| Decision being exercised | Observable result |
|---|---|
| Does the information contract suffice? | Can we state every input needed for each intended binding, including meaning and context? Add missing knowledge when exposed. |
| Can explicit rules assign fields/calculations? | Compare the generated assignment with a labelled expectation, including other acceptable assignments. |
| Where might AI judgement help? | Inspect decisions that need semantic interpretation or useful choice among several supported bindings. Test alternatives when inference access is available. |
| Does the prepared design work? | Inspect populated charts for readability, correct labels/scales, useful detail and expected interactions. Arithmetic success alone does not answer this. |
| Is Few's coverage preserved? | Inspect all seven sections and meaningful complementary views, including ordinary patterns; record why particular investigations do not apply. |

Representative cases already exist: Superstore for transactional groups/derived calculations; Hospital for measurements and fine time; Financials for contextual flow/balance operations; mortgage rates for non-additive rates; bike status for spatial snapshots; short/coarse temporal examples for supported granularity. These are starting trials, not a Superstore-specific product definition. The existing corpus's semantic labels need verification before being treated as ground truth.

The engine should not be declared deterministic or AI-driven merely from this design. Trials can reveal different allocations for semantic interpretation, candidate selection and construction defaults. No API/provider access or successful automated judgement is assumed.

## Interaction purpose and filter propagation — agreed principles

User refinement: a Category × Segment comparison may use Country as an optional filter, or show a separate graph per country when the number of countries makes that practical. Generalise this as assigning dimensions to the central comparison, separate panels, or optional filtering according to the investigation and readability. It is not a fixed special rule for Country and not a blanket ban on dimension filters. Cardinality informs the panel-versus-filter choice; no numerical cutoff or deterministic-versus-AI selection method is settled.

User clarified filtering's purpose: remove data from view where that helps visual clarity and inspection of the remainder. Crowded scatterplots and selected time spans are examples, not the limit of the rule. Filtering is not the default response to interest in a subset. Enable it when removal is useful, not automatically for every available dimension.

For sales contribution by category and region, populate the existing categorical-relationships investigation. Region filtering on a category contribution chart removes useful context. Highlighting a region's portion within category bars is a possible extension outside the supplied Few framework, not a committed chart requirement.

For categorical drill-down, retain the original bars with percentages of the whole, and add the selected parent's subcategory bars with percentages of the same whole total. Drill-down does not replace the overview or normalize children to their parent's total.

Where filtering is useful, a filter applied within a chart affects that chart and its explicitly linked companion views. Broader filtering uses explicit controls; local selection must not silently propagate to unrelated views. This earlier scope agreement does not imply universal section/app filter panels.

The assistant's proposed default to rebase all shares and peer references after filtering is withdrawn. The same-whole denominator is settled for this drill-down behaviour; other calculation/reference policies must follow the prepared investigation and are not settled by filter propagation. Brushing retains the surrounding data as context.

Other section-specific defaults already identified in the catalogue—quantile/bin conventions, signed contribution display, period/reference populations, horizon parameters and numerical layout thresholds—should be specified or tried when their prepared views are exercised. They are not a reason to restart the overall framework or add sample-specific exception workflows.
