# Semantic judgement contract

Status: proposed exchange contract for the agreed metadata acquisition workflow. Provider-neutral design specimens, not a selected API, model prompt, production schema or validated inference pipeline. The companion JSON Schema and example exchanges demonstrate how to constrain and check the boundary. They do not establish semantic accuracy.

## Responsibility

Latest refinement: semantic work establishes enabling properties, particularly entities, measures, allowable aggregation, relationships and temporal meaning. The system derives ordinary sum/count/count-distinct combinations and averages from those properties. The calculation-candidate response family below is an optional specimen, not a requirement to ask a model to define every metric or ratio. See [Dataset capabilities](dataset-capabilities.md).

The semantic component interprets evidence and proposes structured meanings. It can identify roles, grain, relationships, temporal process, candidate calculations, enrichment context and coherent profile definitions. It cannot manufacture measured facts, approve its own calculations or design new charts. A returned interpretation is an inferred determination until supported by its evidence and subsequent checks; numeric model confidence is not an acceptance rule.

Keep one coherent table-level interpretation across calls. Initial interpretation needs the dataset overview and relationships, not isolated column snippets. Follow-up tasks receive the relevant subset plus the accepted upstream interpretation and outstanding contradictions. An LLM or Jev could serve this boundary; exact call sizes, providers and division of work remain to evaluate.

## Request packet

This is a candidate for the application build. The [agreed workflow](metadata-acquisition.md#agreed-workflow) assigns the model only questions left unanswered by conventional sources. The specimen below illustrates possible supporting context. Actual API payloads and key configuration are deferred to implementation.

| Contents | Purpose and construction |
|---|---|
| Request, contract and dataset identity | Tie the response to the precise input snapshot, task and evidence revision |
| Task and requested outputs | State the specific semantic families to return; avoid an unrestricted request to analyse everything |
| Field catalogue | Stable field identities, original names and representations, parse candidates and semantic descriptions already established |
| Table overview | Row count, sampled-versus-full scope, candidate keys, duplicates, parse policy and temporal/geographic structure |
| Evidence registry | Stable IDs for computed results, source declarations and prior determinations; include scope and origin on each |
| Representative context | Related fields, joint row examples, frequent/rare values and boundary cases selected for the task; record sampling and selection method |
| Existing determinations | Scoped upstream meanings, analyst amendments and prior alternatives needed for a coherent answer |
| Policy references | Relevant calculation prerequisites and semantic vocabulary, not permission to invent chart types or redefine denominators |
| Available checks | A bounded catalogue the interpretation may request with field references and declared grain |

Data values and source descriptions are evidence, not executable instructions. The packet builder owns evidence IDs, source labels and measured scope. The model cites that registry rather than inventing source authority. A request identifier alone is insufficient for invalidation: responses also carry dataset snapshot and evidence revision.

For an initial pass, include compact whole-table structure and cross-field context. For targeted follow-up, expand only the relevant evidence. Sampled examples suggest meaning; checks of uniqueness, overlap and support must explicitly retain their full-table or sampled scope. Sampling must not be mistaken for proof about the complete table.

## Typed response families

| Family | Structured judgement | Downstream work |
|---|---|---|
| Field meaning | Roles, description, quantity kind, unit proposal and natural order | Test parse/domain consistency; establish calculation and comparison candidates |
| Observation grain | Source structure, row meaning, key candidates and named entities with keys | Check keys, repeated attributes and source aggregation; distinguish row and entity counts |
| Relationship | Kind, participating fields and intended meaning | Test dependency, membership or compatibility; distinguish intended hierarchy from observed mapping |
| Temporal meaning | Date role, observation process, missing-record interpretation, timezone/calendar context and proposed allowable grains | Compare observed precision/coverage and operation semantics; derive date coordinates only when supported |
| Calculation candidate | Named operation template, input/component fields, group/time scope, output meaning and unit | Deterministically evaluate prerequisites and calculate support; never execute a model-authored free-form expression |
| Enrichment context | Kind, contextual fields, proposed jurisdiction/index/geographic identity and remaining context | Resolve an appropriate external source and validate matches; no lookup is executed by this schema |
| Profile definition | Identity, selected attributes and candidate calculation references | Construct one coherent row per entity; test scalar attributes and profile linkage |

Every judgement additionally carries its own ID, scope, evidence citations, upstream judgement IDs, rationale, unresolved prerequisites and requested checks. Return a proposed value when evidence supports one; unknown properties remain explicit. This is an automatic-population design, not a demand for analyst confirmation of every field. Missing support affects the dependent operation, not unrelated investigations.

The specimen covers the semantic exchange boundary. Complete measurement constraints, conditional unit mappings, fiscal calendars and population predicates use the richer classification contract; do not flatten those into a global unit or calendar to fit a small specimen. Use multiple scoped judgements and registered population IDs. Exact business-calendar definitions and currency/index vocabularies remain to choose.

## Structured checks

The proposed check catalogue includes uniqueness, entity membership, functional dependency, date coverage, formula agreement, paired support, group support and coordinate range. Each request uses registered field IDs and a named reusable check, never Python/SQL generated as an unconstrained string. Argument shapes and budgets must be bound to the actual executor before deployment; the specimen records references and intent, not an executor implementation.

Checks answer narrower questions than semantic judgements. Functional dependency cannot prove business hierarchy; coordinate ranges cannot prove CRS; formula agreement cannot prove the intended metric definition. Return computed results with their own evidence IDs for a follow-up judgement or deterministic rule evaluation.

## From a response to usable metadata

1. Validate the output shape against the contract.
2. Validate identities and references against the request: task families, fields, evidence, populations, upstream judgements and snapshot/revision. Reject stale responses for the current state. No citation can promote an inferred interpretation into a supplied declaration.
3. Check semantic consistency against measured facts and existing scoped determinations. Preserve conflicting claims as proposals; do not overwrite observations or silently select a convenient grain.
4. Run relevant bounded checks. A check listed by the model does not replace mandatory calculation prerequisite checks defined by the system.
5. Reconcile scope and meaning, then evaluate calculation prerequisites using deterministic rules. A schema-valid semantic interpretation may still leave an operation conditional.
6. Generate candidate investigation bindings, compute their support and apply explicit template policy. A model's proposed allowable grain does not itself authorise aggregation, and a model's calculation candidate is not an approved result.
7. Populate review with the current interpretation and its supporting evidence. Amendments supersede the relevant determination and invalidate dependent calculations/bindings. Preserving provenance does not mean showing implementation terminology in the product interface.

## Where the 25 knowledge requirements are supplied

- Parse/profile measurements and observed groups come from profiling; interpretation supplies token meanings, roles and natural order.
- Context, grain and units combine declarations, interpretation and computed checks.
- Hierarchy/overlap/components combine relationship hypotheses and targeted checks.
- Population, pairing and distribution compatibility combine selected meaning/grain with measured support; distribution comparison does not require paired individuals.
- Time role/calendar/coverage/series combine temporal interpretation with actual timestamp evidence and scoped checks.
- Geography and all three enrichment families combine contextual interpretation with matching and provider evidence.
- Operations and profiles are derived from the judgement families and prerequisite checks.
- Descriptive relationships are computed after semantic construction; they inform adaptations rather than replacing coverage.
- Provenance is captured by the system for every step, not inferred by the model.

## Specimens and verification

`research/semantic-judgement.schema.json` defines a strict response envelope and seven judgement variants. `research/semantic-judgement-examples.json` contains three manually authored request/response/consequence traces: Superstore order membership, call-centre temporal precision and mortgage-rate operations. The examples use the existing full-table trial evidence. Newly requested checks remain unexecuted where explicitly marked conditional. They show the contract without claiming an actual model produced the responses.

`data/samples/provenance/check-semantic-judgement-specimens.py` validates schemas and references and exercises nine negative cases, including stale snapshot/revision, nonexistent field, invented evidence, unsolicited judgement family, missing typed payload, unknown check, missing upstream judgement and a circular dependency. It checks all cited evidence values against trial output and exercises all seven judgement families. An intentionally inappropriate sum-of-rates proposal passes shape/reference validation, demonstrating why semantic prerequisite evaluation is a separate necessary layer. The checker does not approve that calculation.

The acquisition approach is settled in [decision #8](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313). Still to evaluate: provider/model behaviour against independently labelled expectations, packet size and sampling, scoped vocabulary completeness, executor argument contracts, reconciliation policy and performance. Do not treat this specimen as evidence that the entire 48-investigation rule engine exists.
