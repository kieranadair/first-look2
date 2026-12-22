# Establishing analytical metadata

Status: working proposal for [Define how initial analysis establishes analytical metadata](https://github.com/kieranadair/first-look2/issues/8). The [workflow decision](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313) is settled. The recipes remain design exercises. No charts or model calls are required for this exercise.

## Agreed workflow

Initial analysis fills the **entire classification contract** automatically. The analyst can optionally describe what they know about the dataset at upload. The same process runs when they skip this step.

- Use skrub and other Python libraries to profile the table. Automated tests establish measurable properties and check proposed interpretations against the data.
- Use the supplied context, available source metadata, Python libraries and automated checks first. Assign the LLM the remaining questions these sources cannot answer. Use targeted computations to check its interpretations wherever possible.
- Derive calculations and investigation eligibility from the resulting properties. Account for every applicable part of the contract. Make unresolved meanings visible when the evidence runs out.
- Present the complete result in an elegant, editable review interface. The analyst checks the interpretation and corrects errors. Recompute the affected calculations and views after corrections.

Use the existing [transactional](research/agent-semantic-transactional.json) and [contrasting](research/agent-semantic-contrasting.json) subagent assessments for this exercise. For example, Python measures how often Order ID repeats. The Superstore interpretation identifies a row as an order line and Order ID as the order entity key. Together they support separate line and order counts.

Defer provider setup, API keys, request contents and live calls to the application build. No live API trial is needed to settle this workflow.

## Target and boundaries

For the current exercise, user-authorised subagents supply semantic interpretations that scripts cannot cover, preserving evidence and unknowns. They contribute real agent judgements to the metadata; this is distinct from a deployed LLM/Jev integration or semantic accuracy benchmark. [Build policy](chart-build-policy.md): every assignment passing its chart criteria is displayed, with no relevance-based shortlist.

Support the seven-section investigation of one prepared, curated flat table. “Generalisable” means the same requirements, evidence methods and operation templates apply across datasets; it does not mean the contents of a table uniquely determine every business definition. Generate an initial interpretation automatically and make it amendable. Preserve the distinction between a measured snapshot fact, a supplied definition and an inferred meaning without turning the product into a questionnaire.

The executable dependency inventory is `research/metadata-acquisition-recipes.json`. It maps all 25 knowledge keys to the required and conditional consumers in the 48-investigation matrix. Machine readability here supports auditing; it is not a selected production schema.

## Acquisition sequence

The target is the [enabling dataset properties](dataset-capabilities.md). Acquire meaning and operation capabilities once, then derive ordinary totals/counts/averages/ratios through reusable rules. The sequence does not require model-authored definitions for every generated calculation.

1. Preserve the input and representations. Profile actual cells before destructive conversions, including identifier formatting, literal category tokens and ambiguous date representations.
2. Produce a deterministic evidence packet: structural and per-field profiles, representative values, category counts, observed time structure and source identity. Include missing, rare, boundary and common values; a first-row sample alone is inadequate. Preserve which checks use the complete table versus a sample.
3. Propose a coherent interpretation of the whole table: row meaning, entities, roles, units, date roles, potential hierarchies, components and repeated aggregates. A model receives related fields and evidence together, not isolated columns. Optional analyst context informs meaning rather than restricting Few coverage.
4. Turn hypotheses into targeted questions for computation: does a child map to one parent, does an order span groups, are dates consistent within entities, does a proposed formula match recorded values? Use bounded reusable checks, not unrestricted generated analysis. Retain mismatches as evidence; do not silently repair data.
5. Reconcile interpretations with checks. A data dependency supports an observed mapping; it does not prove a business hierarchy. A model cannot overwrite a contradictory measured fact with a confidence score. Preserve alternative interpretations where consequential and scope claims to the evidence.
6. Instantiate reusable calculations. Evaluate grain, components, units, memberships and time semantics to produce scoped operations and output meanings. A monetary flow and a monetary snapshot have different temporal rules. A ratio's output is not additive merely because its numerator is.
7. Obtain enrichment only when a proposed investigation needs it and identity/context supports it. Basic calendar extraction differs from holiday matching; supplied reliable geometry can avoid external geography enrichment. Preserve provider/version, match coverage and effective periods.
8. Evaluate investigation bindings. Record assigned fields, calculation stages, populations, grain, required knowledge, unresolved prerequisites, design-policy references and available interactions. Compute support at the actual binding grain. Keep semantic eligibility separate from layout priority and statistical interest.
9. Populate metadata review and re-evaluate dependants on correction. A corrected unit can change compatible comparisons; a corrected entity grain can change counts, distributions and profiles. Do not silently retain bindings based on superseded assumptions.

Semantic interpretation and targeted computation form a loop. A bounded retry policy and execution budgets remain implementation decisions; exhausted inference must retain its actual evidence state rather than manufacture certainty.

## Acquisition recipes

Every recipe also records its evidence scope, input dependencies, validation and consumers in the JSON inventory.

| Knowledge | Acquisition method and returned information | Important check or boundary |
|---|---|---|
| Context | Source text and optional analyst brief, interpreted alongside the table; description, population and process | Separate supplied definitions from model interpretations; table contents alone do not prove intended coverage |
| Parse | Enumerate plausible logical parses and report success/failure; preserve originals, locale and token policy | Do not erase leading zeros, literal `None`, units or ambiguous dates |
| Roles | Interpret names, values, profiles and relationships jointly; allow multiple roles per field | Numeric representation does not imply a quantitative measure; type validation does not establish meaning |
| Grain | Propose observation/entity meanings, then check uniqueness, repetition, composite keys and repeated totals | A unique key is not proof of the intended observation unit; do not deduplicate to force an interpretation |
| Units | Extract explicit units and propose quantity/currency/domain mappings from context | Check compatibility by location/entity/period; plausible numeric range alone does not establish units |
| Profile | Compute valid/missing/distinct counts, signs, ranges, ties and distribution summaries | Recompute for relevant groups/populations; retain sample-versus-complete scope |
| Groups | Compute memberships, frequencies and support; interpret ordinal/category order | Missing/unknown categories and zero/absent combinations remain distinguishable |
| Hierarchy | Propose related levels, check child-to-parent mappings with contextual keys | Observed dependency and intended drill path are separate; standalone dimensions remain eligible |
| Overlap | Count distinct entity memberships per group and intersections | Scope to entity, grouping and population; rows partitioning does not imply entity partitioning |
| Operations | Instantiate operation templates from established meanings and measured support | Check grain, additivity, units, population and result semantics; no blanket numeric `sum_allowed` |
| Components | Read declarations or propose bounded numerator/denominator/weight/derivation relationships and check values | Agreement supports a formula hypothesis, not its business definition; do not invent weights |
| Population | Combine source scope with measured inclusion/exclusion and support | Observed records do not prove completeness or representative sampling |
| Pairing | Check stable keys, aligned grain, pairwise completeness and unit compatibility where required | Joining or sorting cannot accidentally change which observations pair |
| Distribution comparison | Interpret compatible measurements/populations; compute each distribution's support separately | Q-Q comparisons do not require paired individuals; quantile estimation is template policy |
| Time role | Interpret date purpose, point/interval meaning and process; measure recorded precision | Midnight serialization is not intraday observation evidence |
| Calendar | Obtain timezone/fiscal/week definitions where needed; derive calendar coordinates | A timezone-free timestamp does not establish UTC; defaults must be explicit conventions |
| Coverage | Measure spans, gaps and increments per series; interpret expected cadence, absence and exposure | Zero activity versus no observation is a process determination, not a gap-length heuristic |
| Series | Interpret stable series identities, then measure membership, temporal overlap and units | A shared date column does not establish comparable series |
| Calendar enrichment | Select jurisdiction/business calendar from context; match versioned dates | Observed holidays and actual holidays differ; incomplete context affects this enrichment only |
| Geography | Interpret level/namespace/context; validate coordinates and contextual identities | Coordinate ranges do not prove CRS; place names may need parent context |
| Geographic enrichment | Match reliable identities to supplied/external boundaries or justified points | Keep unresolved locations and source vintage; never present a centroid as an observed location |
| Price enrichment | Establish nominal/real basis, relevant currency/index and base period; match index coverage | An index provider cannot decide the business relevance of an index from currency alone |
| Relationships | After semantic eligibility, compute descriptive association, redundancy and density evidence | Statistical scores guide adaptations, not admission to ordinary Few coverage; recognise component coupling |
| Profiles | Define entity-level field derivations, construct profiles, check identity and attribute consistency | Do not assign a single group to an entity with multiple memberships; clustering needs additional representation choices |
| Provenance | Capture method, input snapshot, evidence, interpretation, amendment and dependency lineage throughout | Confidence is not truth; stale metadata and binding dependencies must be detectable |

## Determination and binding records

The proposed semantic exchange boundary is specified in [Semantic judgement contract](semantic-judgement-contract.md), with a strict response-schema specimen, three manually authored exchanges covering seven judgement families, and executable shape/reference checks. These artifacts make inputs and outputs concrete without selecting or running a semantic provider.

A determination carries subject, value, scope, origin, evidence references and dependants. Origins include computed observation, supplied declaration, inferred interpretation and analyst amendment. Completion/support is separate: a model can return a well-formed judgement with incomplete supporting context. Store conflicting evidence rather than collapsing all methods into a confidence average.

A binding carries investigation ID, input fields, calculation expression/stages, observation and output grain, population/whole, group or series roles, prerequisites, measured support, policy references and controls. A semantic candidate can therefore remain useful to inspect even when external geometry or an inflation index has not yet been obtained. Unavailable enrichment does not suppress unrelated views.

Interaction availability is derived alongside the binding: meaningful parent/child paths enable drill; valid aggregation and temporal support enable grain changes; stable identities enable brushing; preserved individual observations enable bin changes. Template policies define action consequences. Categorical contribution drill retains the same whole; there is no universal filter-rebasing policy.

## What is and is not acquired from data

Quantile estimators, bin conventions, whisker definitions, horizon bands, normalisation definitions, layout thresholds and filter/reference policies are reusable design choices. Dataset evidence can inform their initial settings, but these choices are not hidden business facts waiting to be inferred. Keep them in template policy, linked from the binding.

Do not precompute every field combination. Discover candidates from semantic roles and bounded relationships, apply operation prerequisites, then compute support for candidate bindings. Cache by input/evidence scope and revisit dependencies when corrected. Exact budgets, provider allocation and thresholds remain open.

## Trials and next decisions

`research/metadata-acquisition-trials.json` contains fresh computations on seven existing corpus tables. The companion report distinguishes manual semantic hypotheses from computed evidence and enumerates representative binding consequences. This is a cross-dataset design trial, not an end-to-end classifier or exhaustive 48-view binding engine.

The trials should establish which recipes have deterministic components, identify the exact semantic input those computations consume, and expose missing recipe outputs. Later model access permits comparison of model interpretations against independently labelled expectations. For [decision #7](https://github.com/kieranadair/first-look2/issues/7#issuecomment-7945989282), the existing seven tables and reasoning about the eligibility rules suffice. Additional held-out families are outside this planning scope. No inference accuracy, acceptable correction rate, provider or latency target is selected by this document.

## Coverage by item on a shared calendar

For categorical time series, slope comparisons and linked trajectories, acquire coverage at the population, item key, time role, calendar grain and calculation in use. Retain the selected common boundaries, actual observation dates, defined values, missing item periods, missing whole periods and calculation failures separately. Check share denominators and contributor membership by period. Recompute these facts when item identity, period boundaries, grain, population or calculation changes.

Use the temporal meaning of absence once across these views. Leave the value null unless the metadata says zero activity. This decision belongs in ordinary metadata generation and review. It requires no separate investigation of each gap. See the [per-item exercise](research/investigation-blocker-review.md#per-item-coverage-for-time-series-and-slopes).
