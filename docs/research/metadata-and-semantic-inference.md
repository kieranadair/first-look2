# Metadata and validation for a structured data-sensemaking app

## Status and scope

Preliminary research for the whole-app wayfinding discussion. This is a proposed analytical contract and research agenda, not an agreed implementation or product specification. The app's pages and chart templates follow the framework supplied by the user; metadata and deterministic rules populate them, with models helping infer metadata. The loaded app is the reusable analytical artefact. It is not organised around generating charts from prompts or requiring a written insight log.

Official source repositories were inspected directly. Several hosted documentation domains were blocked by the environment; source links below identify the material actually inspected. No inference model, chart library, or test corpus was benchmarked. Few's framework is taken from the conversation and supplied photographs, not independently reconstructed from the complete book. The user subsequently identified Jev through Typesafe's documentation; an extension below examines official Typesafe sources and semantic modelling frameworks.

## Main finding

Column types and NOIR measurement levels are insufficient. The app needs three related layers:

1. **Structural schema:** how to parse the table, its fields, keys, missing-value encodings and constraints.
2. **Analytical semantics:** what one row represents, what each measure means, which operations preserve meaning, and how dimensions partition or overlap.
3. **Evidence and state:** what was observed, inferred, declared or corrected; what remains unknown; and which data, metadata, rules and transformations produced the current app.

Frictionless Table Schema and W3C CSVW supply useful foundations for the first layer and semantic annotations, but the application-specific analytical rules still need definition. This is an architectural inference from the standards, not a claim that either standard already automates chart selection. [S1–S3]

## Standards worth borrowing from

**Frictionless Table Schema:** field names, descriptions, logical types/formats, constraints, missing-value encodings, primary/foreign keys, categories, and semantic `rdfType` annotations. The inspected current specification includes more than the older v1 schema; pin the actual version supported by chosen tooling. Numeric parsing can remove currency/percentage text (`bareNumber`), but the specification explicitly leaves handling of that removed information to implementors: parsing a number is not establishing its unit. Preserve the original representation. [S1]

**W3C CSVW:** table groups, schemas, datatype descriptions, keys, null representations, list-valued cells, titles/languages, and URI-based links describing entities/properties/values. Useful for connecting columns to declared concepts and external identifiers. CSVW's list `ordered` property must not be mistaken for a full specification of an ordinal category scale. [S2–S3]

**Application extension:** describe analytical meaning explicitly and version it. Use the standards as interoperable building blocks rather than inventing equivalent physical-type fields; keep application-specific concepts such as additivity, reference populations and chart eligibility separately named.

## Proposed metadata inventory

The following is a design proposal derived from the user's chart repertoire and source capabilities.

| Scope | Information needed | Why it matters |
|---|---|---|
| Dataset | Description, source, owner/context, snapshot/version, licence, provenance, declared coverage | Reuse, interpretation and reproducibility |
| Observation | Row grain, observed entity, candidate/declared keys, repeated observations, event vs snapshot vs aggregate, sampling/weights | Avoid treating order lines as orders or snapshots as additive events |
| Field | Physical/logical type, parsing locale, semantic role, identifier vs measurement, label, description, missing/suppressed codes | Numeric IDs must not become quantitative measures |
| Measure | Quantity, unit, currency, scale, signedness, valid bounds, numerator/denominator, weighting, permitted aggregations, additive dimensions | Sales, balances, rates, margins and distinct counts require different operations |
| Dimension | Categories, order, cardinality, hierarchy, aliases, multi-membership, exclusivity, completeness, observed functional dependencies | Ranking, drill-down, percentages, overlap and redundant dimensions |
| Time | Event/time role, timezone, calendar, granularity, expected cadence, intervals, coverage, gaps, partial periods, cumulative vs incremental, fiscal definitions | Resampling, seasonality, forecasting and meaningful change comparisons |
| Geography | Place role and level, namespace/code system, parent jurisdiction, coordinates and CRS, boundary source/version, match confidence | Prevent matching ambiguous names or incompatible boundary vintages |
| Relationships | Key cardinality, join coverage, potential row duplication, common observation grain, derivation between measures | Prevent inflated aggregates and meaningless correlations |
| Distribution | Valid/missing/nonfinite counts, quantiles, range, signs/zeros, repeated values, support and sample size per group | Eligibility and configuration of distributions, logs, fits and dense views |
| Inference | Candidate value, source/method, evidence, confidence or uncertainty, alternatives, confirmation/override, dependencies | Review and correction without hiding model guesses |
| App state | Template/rule version, field bindings, aggregations, filters, brushing scope, transformations, seeds/model versions | Reconstruct the app as the durable artefact |

Distinct count overlap deserves explicit treatment. Customers can appear in multiple product categories even when each source row has one category. An entity's membership pattern can be measured in the uploaded table, but that does not establish complete real-world coverage. A hierarchy inferred from observed dependencies is a candidate hierarchy, not automatically a business definition.

## What can be inferred and what cannot be proven from values alone

**Directly measurable on a specified snapshot:** parse success, missingness, distinct values, observed uniqueness, duplicate rows, sign/range, frequency counts, quantiles, observed dependencies, group sample sizes, empirical time gaps and join cardinality. Sampling must be recorded: uniqueness or absence of negative values on a sample does not establish it for the full dataset.

**Candidates requiring evidence/context:** identifier roles; date format when ambiguous; year-as-category versus time; potential hierarchies; geographic code systems; plausible units; likely measure and entity names. LLMs and specialised models can propose candidates using names, samples, profiles and documentation. Their outputs should satisfy a typed schema and retain supporting evidence. Schema validation checks the form of an answer, not its truth.

**Usually contextual/declared:** intended population; why data is missing; whether an absent day means zero activity or uncollected data; whether a dollar amount is USD/AUD or nominal/real; whether prices should be summed; whether weights are required; whether a profile is substantively meaningful. These can sometimes be recovered from source documentation or confirmed by an analyst, but cannot generally be proved by profiling.

The goal need not be a lengthy questionnaire. Infer the supported facts, show the metadata for review as planned, and expose unresolved semantics at the point where they affect analytical correctness. Whether an unresolved fact suppresses a view, selects a conservative alternative or triggers a question remains a product decision.

## Mapping metadata to the prepared views

| Chart family | Preconditions/configuration the rule must know |
|---|---|
| Ranked bars and part-to-whole | Valid dimension/aggregation; units; exclusivity; denominator and filter scope; negative/zero totals; natural order; display cardinality; reference line/band based on the plotted item values |
| Treemaps | Nonnegative valid area measure; category/entity grain; trustworthy hierarchy when present; separate colour measure and scale if signed; ensure area is not derived from a negative quantity |
| Pareto/decile contribution | Entity key; ranking measure; tie/bucket policy; contribution measure; negative contributions and denominator; distinguish disjoint deciles from cumulative top-10/top-20 shares |
| Slope charts | Comparable periods and aggregations; aligned categories; entrants/exits; missing vs zero; denominator changes; percentage vs absolute view |
| Rank/quantile, frequency, strip, box, Q–Q | Underlying observation grain; comparable units; sample sizes; weighting; quantile/bin conventions; outlier rule and exclusion scope; group definitions |
| Maps | Valid geographic link and boundary/coordinate provenance; aggregation level; extensive count versus normalised rate; missing/unmatched places; coverage and map usefulness |
| Trends, variability, cycles, indexed/horizon views | Time semantics/cadence; valid resampling; calendar and partial periods; index baseline and zero baseline handling; smoothing/lag; consistent comparisons; explicit gaps; suitable colour thresholds |
| Scatterplots and fits | Paired observations at a common grain; valid quantitative roles; missing pairs; units; transformations/domains; group sizes; derivations between variables; fit assumptions and influential observations |
| Categorical small multiples | Group definitions, order/cardinality, valid measure, comparison scales, sparse/empty combinations |
| Table lens | Shared row/entity alignment; suitable per-column scaling; sorting semantics; observed/missing distinctions |
| Parallel coordinates and clustering | Stable entity grain; selected profile features; per-axis scale; categorical treatment/order; missing-data strategy; feature weighting/scaling; distance/model assumptions; seed and stability assessment |

K-means is one candidate, not a generic solution for all mixed-data profiles: its use requires a defensible numeric representation and scaling. Encoding a category as an integer does not make numerical distances meaningful. This is a methodological requirement to investigate, not a recommendation to select a clustering algorithm now.

Each eligibility rule should return a binding plus its reason and prerequisites. A useful distinction is **supported**, **unsupported**, and **uncertain**. Absent views can otherwise be confused with “nothing interesting exists.” Chart ordering within a page is a separate decision from semantic eligibility.

## Tools investigated

**skrub:** `TableReport` computes per-column types, summary statistics, distributions and optional associations; it exposes results programmatically as dictionaries/JSON/Markdown. In the inspected source, displayed row samples are distinct from the whole-table statistics. This is a promising profiling input for metadata review. [S4]

`TableVectorizer` converts mixed data to a numeric representation for models, with type/cardinality-based encoders and traceable processing attributes. Its defaults are ML-preparation choices, not the app's analytical meaning: for example, automatic conversion of numeric strings can erase the distinction between a numeric identifier and a measure. Preserve the source view and keep modelling transformations explicit. [S5]

`Joiner` supplies approximate matching against auxiliary tables; `AggJoiner` aggregates auxiliary records before joining. The former's inspected default accepts any distance unless configured otherwise. Geographic or business enrichment therefore needs a deliberate acceptance policy and provenance, rather than silent fuzzy assignment. [S6–S7]

**Pandera:** supports dataframe schemas/models, type declarations, field constraints and custom checks. It is a candidate for testing confirmed metadata contracts and derived-data invariants, not for proving semantic correctness. No library was installed or benchmarked. [S8]

**Natural Earth:** supplies public-domain, versioned boundary data at several map scales. It is a possible enrichment source, not a universal geocoder or a source of every local administrative boundary. Place namespaces, parent jurisdictions, unmatched records and boundary versions still matter. [S9]

## Test corpus and evaluation

Avoid selecting the rules and evaluating generality on exactly the same few polished tables. Use curated reference datasets with declared semantic expectations, then hold out whole domains/dataset families.

| Candidate | Coverage and use |
|---|---|
| Palmer Penguins, canonical project | Mixed categories/measurements, explicit units, missing values, multiple years; useful for distributions, paired measures and profiles. Project README documents 344 penguins and source/licensing context. [S10] |
| Vega datasets, pinned release | Wide range of visual test inputs, including geography, weather, economic and statistical examples; current README documents per-dataset provenance/licences and generation scripts. These are curated examples, not evidence alone of enterprise generality. [S11] |
| Archived NYT county COVID data | Real cumulative daily observations, FIPS identifiers, revisions, unknown geographies and geographic exceptions. Particularly useful for proving that count-like data cannot always be summed over time. Licence is restrictive relative to unrestricted app examples; inspect intended use before redistribution. [S12] |
| Real World Fake Data | User-requested candidate for typical analyst datasets; the guessed repository URL could not be verified. Obtain the actual collection link before claiming availability, provenance or licence. |
| Additional corpus gaps | Transaction/order-line data, balances/inventory snapshots, survey weights, ratios with denominators, irregular sensors, multi-currency data, non-Latin names, overlapping entity memberships and schema drift. Acquire documented sources for each; these were not yet downloaded/verified. |

Seaborn's dataset repository explicitly warns that it is not a general-purpose archive and some data differs from canonical sources. It is suitable for convenience checks when pinned, but canonical originals and data dictionaries are preferable for semantic ground truth. [S13]

Evaluate four things separately:

1. **Metadata:** labelled-field precision/recall, semantic error severity, calibration/abstention, and analyst correction effort. High-confidence incorrect additivity is worse than an unresolved label.
2. **Analytical correctness:** golden expected aggregates, distinct-count overlap, ratio weighting, preservation of missingness, temporal resampling and geographic match checks. Test that invalid views are withheld/explained as well as valid views appearing.
3. **Generalisability:** held-out datasets and controlled perturbations. Rename/reorder columns; duplicate rows; add a constant/ID; change units; introduce signed values, all-null groups, partial periods, unseen categories or overlapping memberships. Verify predictable changes rather than merely successful rendering.
4. **Sensemaking:** experienced analysts use the completed app to explain distributions and relationships, recognise limitations, investigate anomalies and revisit interpretations. Compare the structure's contribution using expert-reviewed evidence and user observation; chart count, build time and model accuracy alone do not measure the intended value.

Useful metamorphic invariants include row-order invariance; consistent unit conversion; correct weighted recombination of group averages; distinct-count reconciliation under overlap; consistent filter application; and stable metadata/rule bindings across reloads. These are test proposals, not results.

## Decisions research does not settle

- Which metadata judgements are obligatory before first use, and what happens when they remain uncertain?
- How accurate are Jev's typed judgements on our particular metadata tasks, and what evidence should each receive?
- How much contextual information is available beyond the uploaded file, and may it be sent to an external model?
- How should eligible views be prioritised when there are many fields/combinations?
- Which interactions recompute denominators, reference overlays, fits and clusters, and which preserve a comparison baseline?
- What persists with the app so the same data/metadata/rule state can be recovered?
- What breadth of datasets constitutes an acceptable initial generality claim?

## Sources inspected

- **S1:** [Frictionless Table Schema source](https://github.com/frictionlessdata/specs/blob/da3526c4ed19563620d6a5e33ea55db6234cc411/content/docs/standard/table-schema.mdx). Inspected physical/logical types, parsing, keys, constraints, categories, missing values and semantic annotations.
- **S2:** [W3C CSVW metadata source](https://github.com/w3c/csvw/blob/b3f461db0e86a68c019bc1f912e86f3555907e34/metadata/index.html).
- **S3:** [W3C CSVW properties source](https://github.com/w3c/csvw/blob/b3f461db0e86a68c019bc1f912e86f3555907e34/metadata/properties.html).
- **S4:** [skrub TableReport source](https://github.com/skrub-data/skrub/blob/da65d76d5605395df4fbb23694e0174fb7b9d669/skrub/_reporting/_table_report.py), especially class documentation.
- **S5:** [skrub TableVectorizer source](https://github.com/skrub-data/skrub/blob/da65d76d5605395df4fbb23694e0174fb7b9d669/skrub/_table_vectorizer.py).
- **S6:** [skrub Joiner source](https://github.com/skrub-data/skrub/blob/da65d76d5605395df4fbb23694e0174fb7b9d669/skrub/_joiner.py).
- **S7:** [skrub AggJoiner source](https://github.com/skrub-data/skrub/blob/da65d76d5605395df4fbb23694e0174fb7b9d669/skrub/_agg_joiner.py).
- **S8:** [Pandera official README](https://github.com/unionai-oss/pandera/blob/main/README.md).
- **S9:** [Natural Earth official README](https://github.com/nvkelso/natural-earth-vector/blob/master/README.md).
- **S10:** [Palmer Penguins project README](https://github.com/allisonhorst/palmerpenguins/blob/main/README.md).
- **S11:** [Vega Datasets official README](https://github.com/vega/vega-datasets/blob/main/README.md).
- **S12:** [NYT COVID data documentation](https://github.com/nytimes/covid-19-data/blob/master/README.md), including data structure, geographic exceptions, revisions and licence.
- **S13:** [Seaborn data repository README](https://github.com/mwaskom/seaborn-data/blob/master/README.md).

Local source snapshots and checked-out official repositories are under `/workspace/scratch/meta-sources/`. Source versions labelled `main`/`master` above were retrieved during this research and may change; no claim is made about installed-release API compatibility.

## Extension: one-button metadata inference, Jev and semantic layers

### Clarified product intent

The user expects one action to infer a complete metadata description using Python profiles, LLM-generated field descriptions and a decision model, followed by a usable review/correction interface. This is a feasible architecture to evaluate: **complete generated determinations** need not mean **every determination independently verified**. The research question is which evidence and model/rule combinations make those determinations accurate enough across dataset families. No particular fallback interface or suppression policy is selected by this report. The user's phrase “Best practices” for allowed modifications still needs clarification.

Start backwards from the chart contract above: for each binding/aggregation decision, list the facts needed, which can be calculated, which need interpretation, and which source evidence may settle them. This is more concrete than asking a model to describe every column without a target use.

### What Typesafe/Jev actually supplies

The user provided `https://docs.typesafe.ai/introduction`. Direct access, as well as Snowflake/dbt hosted documentation, returned HTTP 403 under the environment's domain policy. To avoid treating secondary descriptions as authoritative, official Typesafe SDK and skills source repositories were inspected instead. The live introduction and current rate/context limits were not verified. [S14–S15]

The Python SDK demonstrates `client.system_one(state=..., questions=...)`, where a `Choice` includes instructions and named criteria. The response exposes the selected choice. The official guidance describes Jev as a System One model answering typed questions over supplied state, including text, images and application data: **Choice**, **Noul** (probability of a statement), **Score** (described levels), and **Box** (image location). [S14–S15]

Most relevant to this app, Typesafe recommends **judgements from the model, decisions in code**. Code should do arithmetic, exact lookups, dates and policy; the model answers atomic interpretive questions. Related questions can share state, but their answers do not see one another: a dependent judgement needs its evidence included or a subsequent stage. The guidance says Choice always picks an option, and suggests a companion Noul to establish whether anything fits; separate Nouls suit properties that may simultaneously be true. [S15]

This supports the user's proposed division of labour:

1. Python computes field/group profiles, observed keys and dependencies, data coverage, candidate aggregations and consistency checks.
2. An LLM drafts descriptions from representative values, names, profiles and any data dictionary; generated descriptions remain labelled as generated evidence, avoiding circular confirmation.
3. Jev answers bounded questions about that evidence: e.g. whether an integer field represents an identifier; whether documented values are balances at a date; whether a reported percentage has a recoverable numerator/denominator; which described entity grain fits the table.
4. Deterministic rules combine those judgements with measured facts to populate the metadata contract and chart bindings.
5. The review interface exposes the resulting metadata for correction; corrections update downstream rule decisions and persist with the app.

This is a candidate research architecture, not a selected pipeline. Jev is not shown in these sources generating arbitrary free-form field descriptions or deriving exact full-data statistics; those roles are better assigned to the LLM and Python respectively. The evidence does not establish actual performance on our domain yet.

Typesafe describes probabilities as calibrated, but its own guidance distinguishes **confidence** (how concentrated an answer distribution is) from how likely the selected answer is to be correct. Evaluation should examine option probabilities, error rates and calibration on labelled metadata cases; a high concentration score is not independent evidence of semantic truth. No API calls or benchmarks were run. [S15]

### Snowflake interfaces: a relevant precedent, with version boundaries

Snowflake Labs' official **Semantic Model Generator** is a Streamlit-based tool for generating and curating Cortex Analyst semantic models. Its README now explicitly says that the Streamlit generator has been replaced by the native **Cortex Analyst Semantic View Generator in Snowsight**, linking to `https://docs.snowflake.com/en/user-guide/views-semantic/ui`. The older tool is therefore useful as inspectable source and a design precedent, not the recommended current product entry point. [S16]

The source illustrates metadata generated from table definitions/comments and sample values, automatic LLM description suggestions, an editing/curation step, and partner metadata imported from dbt semantic models and Looker Explore. The README says callable generation produces a **minimal** semantic model and that high accuracy generally requires hands-on curation. That establishes a real generation-plus-review precedent, but is not a benchmark or proof that this app must impose the same manual workflow. [S16]

Its semantic schema contains names, descriptions, synonyms, expressions, data types, dimensions, time dimensions, facts/measures and metrics. The schema's aggregation enum includes sum, average, median, minimum, maximum, count and count-distinct. Notably, `default_aggregation` is already marked deprecated in the inspected protobuf, so the older README's YAML examples should not be copied as the current native Semantic Views contract. Current hosted Semantic Views syntax and editor behaviour still require primary-doc inspection. [S16–S17]

The transferable idea is richer than “assign a default aggregate”: represent source facts and separately defined metrics/expressions. One field can support multiple legitimate questions, e.g. total transaction value and mean transaction value, without choosing one operation as universally correct.

### dbt/MetricFlow: useful aggregation semantics

Official dbt documentation defines semantic models with entities, dimensions, aggregation-time dimensions and metrics. It describes both legacy measures and a newer specification in which simple metrics replace measures; any integration must pin the supported version. Its metric functions include **sum, average, count, count_distinct, min, max, median and percentile**. Ratio metrics explicitly identify numerator and denominator. [S18–S20]

The particularly relevant feature is **non-additive dimensions**. The docs give bank balances and recurring revenue as examples where summing across time gives the wrong answer, with configurations for selecting the appropriate time window and groupings. Entities also specify join/grain relationships. This directly addresses the chart-required question “which operation is valid over this dimension at this grain?”, beyond NOIR or generic numeric types. [S18–S19]

Adopt these modelling concepts for research; this does not imply adopting dbt, requiring a warehouse or imposing a metrics-first experience on the app. A sensemaking system also needs observation-level distributions, geography, missingness, transformations and interaction semantics that a business metrics layer does not alone define.

### Concrete inferability tests

| Case | Available evidence and what can be determined | Remaining distinction to evaluate |
|---|---|---|
| Order-line table | Repeated order IDs, unique line IDs, customer/product associations; Python can test observed grain and overlap | Source context establishes whether a revenue field is line revenue or a repeated order total; both can look numeric and plausible |
| Daily account balance | Entity/date key and a field description explicitly saying closing balance | Sum across accounts may be meaningful at a date; sum across dates generally is not. Metadata should represent validity by dimension/time operation, rather than one scalar aggregate |
| Conversion percentage | Observed percentage values and perhaps conversions/visits columns | If components exist, aggregate as sum(conversions)/sum(visits); an unweighted mean of row percentages answers a different question. If components are absent, a model can propose meaning but cannot recover exact missing weights from percentages alone |
| Distinct customers by category | Python can compute each set and their intersection on the available snapshot | Category counts need not partition total customers; this can be checked directly, without asking an LLM to guess |
| Quantity across products | Names, descriptions, units and item types can inform whether values are commensurable | Identical integer storage does not make 100 pens and one printer a comparable physical quantity; a simple total can be mathematically correct and analytically weak |
| Time gap | Python can detect a missing date in an otherwise regular sequence | The file alone may not distinguish no activity, collection failure, closure or suppression; source documentation can make that determination possible |

These examples neither refute automated inference nor assume all semantic questions are unanswerable. They locate the evidence each inference needs. A generated “closing balance” description from an LLM should not be passed to a second model as if it were a verified source declaration. Preserve the distinction between original evidence and generated interpretation, then test how well the combined system performs.

### Additional primary sources inspected

- **S14:** [Typesafe Python SDK README](https://github.com/typesafe-ai/typesafe-sdk-python/blob/023fdc925d740a6ab4a7a31488b75c90e6bd289e/README.md).
- **S15:** [Typesafe official integration guidance](https://github.com/typesafe-ai/skills/blob/302eea662c54bca6730873fe245bec1d69ebc23d/skills/typesafe-ai/SKILL.md), especially typed questions, state design, judgements versus decisions, null cases and confidence.
- **S16:** [Snowflake Labs semantic-model-generator README](https://github.com/Snowflake-Labs/semantic-model-generator/blob/55c1cef02e4c4861ccd08215ae914298c71e8928/README.md), including replacement notice, generation, curation and examples.
- **S17:** [Snowflake Labs semantic model protobuf](https://github.com/Snowflake-Labs/semantic-model-generator/blob/55c1cef02e4c4861ccd08215ae914298c71e8928/semantic_model_generator/protos/semantic_model.proto).
- **S18:** [dbt measures documentation source](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/measures.md), particularly non-additive dimensions.
- **S19:** [dbt semantic models documentation source](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/semantic-models.md).
- **S20:** [dbt current metric specification migration source](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/latest-metrics-spec.md) and [simple metrics](https://github.com/dbt-labs/docs.getdbt.com/blob/6f783757b70a97fc75f3325d046bbd1f575d423b/website/docs/docs/build/simple.md).
