# Chart build flags and holistic coverage

## Agreed policy

The user directs that every chart which passes its metadata-based criteria is built and displayed. Subagents may supply semantic interpretations that automated scripts cannot obtain during this exercise. Scripts compute observable evidence; agents interpret meanings and relationships using that evidence and available context. Both contribute to the same metadata contract, with origins retained.

This replaces any interpretation of field selection, ranking or model relevance as permission to omit otherwise eligible investigations. Statistical evidence can inform useful grouping, initial settings and presentation. It does not create an interestingness threshold or a top-K chart shortlist.

## Unit of evaluation

Flags apply to an investigation binding: a prepared chart or companion view, assigned fields, calculation, population, grain, grouping/series and required policy. They are not one dataset-level switch per chart type or one permanent SUM flag per column.

The same bar template can pass for several dimensions or calculations. Each qualifying assignment is included. A measure can pass a distribution requirement while failing a sum requirement. An order count can pass absolute comparison by Category while failing ordinary percentage composition across that grouping.

The registry `research/chart-build-criteria.json` gives all 48 investigation variants explicit criteria and links their metadata inputs to the established matrix. It includes overlays and interactions as variants, not necessarily 48 standalone cards. Candidate investigations retain their candidate status; the inclusion policy does not approve an undefined clustering method or unresolved design convention.

## Flag evaluation

Each activated required flag has a result of true, false or unresolved, plus scope and evidence/interpretation references. These are internal evaluation states, not a selected review-screen badge system.

- **True:** the requirement is met for this binding.
- **False:** available evidence/accepted semantics show it is not met.
- **Unresolved:** the necessary determination, supporting check or template policy has not yet been established. Attempt the relevant acquisition recipe, including semantic subagent work where useful. Do not invent certainty or declare the entire dataset unusable.

`build = true` exactly when every activated required flag is true. Optional enrichment and optional controls activate their own prerequisites; their absence does not fail unrelated base charts. An unresolved design policy is work on our template, distinct from missing dataset metadata.

For this exercise, agent interpretations can supply the semantic values used to evaluate flags when supported by evidence. They need not become source declarations or wait for blanket analyst approval. Contradictory observed facts still require reconciliation. Record why the agent adopted a meaning and what would change it.

## Common requirements

Every binding must have assigned semantic roles, a declared population and grain, a meaningful calculation, sufficient measured support for the prepared representation, and explicit policies needed to preserve its meaning. The full required metadata inventory is a dependency map, not a rule that every possible property of each knowledge key must be filled before any chart can pass. For example, the units requirement for an ordinal score distribution is not a demand for a monetary currency.

The registry's flags are operational criteria to specify and exercise. Several refer to support/layout/design policies whose exact numeric parameters remain open. A JSON list of criteria is not an implemented evaluator or proof that all flags can already be computed.

## Consequences for candidate construction and display

Generate every eligible combination within Few’s framework. Showing all of them is welcome. Group related charts for scanning and use drill-down or selectors when they aid inspection. Chart count alone is no reason to hide comparisons. Calculation candidates are generated from dataset capabilities, not a hand-authored named-metric catalogue; see [Dataset properties](dataset-capabilities.md).

1. Generate meaningful bindings across the full catalogue using roles, entity relationships and operation templates. Do not stop after one sample chart per section.
2. Evaluate all applicable flags at the proposed binding grain and population. Signedness, group support and overlap can change with that scope.
3. Include all passing assignments. Remove only exact duplicate bindings, not complementary perspectives. Treat alternate encodings and optional overlays as prepared related views/controls according to the investigation design.
4. Group comparisons and small multiples into coherent containers with shared controls where appropriate. Layout organisation does not remove passing views. Implementation may render on demand for performance without silently hiding eligible content.
5. Keep failures and unresolved prerequisites traceable internally, so absence means a known eligibility reason rather than an unexplained recommendation decision.
6. Re-evaluate dependent flags after a metadata amendment or purposeful interaction. Preserve the settled contribution drill denominator, brushing context and investigation-specific reference rules.

## Examples of independent criteria

| Assignment | Relevant flag | Consequence |
|---|---|---|
| Distinct orders by category, actual counts | Distinct entity definition and group membership are meaningful | Can qualify despite overlapping membership |
| Those counts as ordinary order composition | Groups partition the stated whole | Fails where orders span categories; no automatic renormalisation |
| Rate observations in a quantile plot | Meaningful measurement and observation grain | Can qualify without an additive rate total |
| Sum of interest rates as an ordinary total | Operation preserves quantity meaning | Fails under the interest-rate interpretation |
| Hour-by-date heatmap from a date-only field | Both temporal coordinates exist at supported resolution | Fails; daily views remain independently eligible |
| Point map from supplied coordinates | Spatial meaning, coordinate reference and location interpretation are established | No mandatory external geocoding if supplied information suffices |
| Time series plus holiday context | Appropriate jurisdiction/calendar matching exists | The overlay can remain unresolved while the base series qualifies |

## Current evidence

An [executable investigation inventory](research/investigation-inventory-report.md) now exercises the flag specification across seven datasets. All catalogue variants receive coverage records, with passing, failing and unresolved assignments retained. See that report for the explicit provisional policies, tested support distinctions and remaining generation/method gaps; it is not a complete production evaluator or visual approval.

Two delegated semantic assessments cover the seven trial datasets in `research/agent-semantic-transactional.json` and `research/agent-semantic-contrasting.json`. These are actual subagent interpretations from this exercise, not outputs of an implemented external LLM/Jev pipeline, independent expert labels or semantic accuracy benchmarks. Their evidence and remaining unknowns should feed flag evaluation, not disappear into untraceable booleans.

The assessments contain 49 scoped interpretations. The transactional assessment also records 15 fresh full-table checks. Parent review checked references across both artifacts and independently reproduced order/customer attribute dependencies, the product-label multiplicity and the financial row-population checks. The earlier semantic specimen's order-date consistency request is therefore answered by this later evidence; the historical specimen itself is not an executed provider trace. An inferred compatible within-table monetary basis can support ordinary amount views while unknown currency identity remains local to labels or enrichment that requires it.

The acquisition approach is settled in [decision #8](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313). The all-passing-bindings inclusion policy above is user-directed; provider selection, complete flag execution and detailed template policies are not resolved by it.

## Category time series and slope comparisons

Apply the metadata’s meaning of absence before checking support. Use common endpoint dates for all items. Connect two comparable endpoint values even if the intervening series has gaps. Preserve those gaps in the trajectory. Show a one-sided value without drawing a slope or changing its date.

For a share of the period total, count every eligible contributor in that period’s whole, including items without a pair. The set of drawable slopes never changes the denominator. A zero contribution can have a zero share when the whole is valid and positive.
