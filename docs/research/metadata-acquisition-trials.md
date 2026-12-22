# Metadata acquisition: cross-dataset design trials

Status: seven full-table computation trials plus manually specified semantic hypotheses and expected investigation consequences. No automated semantic inference, model calls, chart generation or classifier benchmark. The observations below were recomputed by `data/samples/provenance/metadata-acquisition-trial.py`; raw results, source hashes and field profiles are in `metadata-acquisition-trials.json`. Representative expected assignments are in `metadata-acquisition-bindings.json`.

## Method and scope

Examined 98,860 rows across seven existing corpus tables. Empty strings alone count as missing, preserving literal category tokens. Candidate date fields, entity fields and relationship checks were supplied manually to the reusable script. The script does not claim to discover their business meanings. It profiles all fields, tests supplied date representations and computes supplied relationship checks without deleting or repairing records.

These cases are development examples, not held-out validation or an exhaustive population of all 48 investigations. An expected consequence can be conditional on a semantic hypothesis; that is deliberately different from declaring a binding valid on observed evidence alone. Internal assessment terms in the JSON are working design labels, not selected user-interface statuses.

## Fresh observations and consequences

| Dataset | Computed observation | Semantic hypothesis or information still needed | Consequence for investigations |
|---|---|---|---|
| Superstore, 9,994 rows | 5,009 orders; 1,717 span categories, none span regions. Customer-to-region mapping is many-valued for 766 of 793 customers. Subcategory maps to Category for all 17 observed subcategories | Sales lines and compatible line-level monetary flows are interpretations. Currency and source financial definitions remain unverified | Category order counts are meaningful absolute counts under the order interpretation, but ordinary order composition is not. Region order composition is supported by observed partition under the same interpretation. Customer profiles cannot take a single raw Region value. Category drill can use the observed path once its intended meaning is accepted |
| Hospital ER, 9,216 rows | All date values include non-midnight times; 579 observed calendar dates. Referral contains 5,400 literal `None` values | Encounter/person identity, wait-time units, timezone, collection process and coverage | Fine-time investigations become candidates, not automatic admissions. Preserve no-referral interpretation rather than treating the literal token as a missing value. Wait distributions need measurement meaning; geography is absent |
| Financials, 36,046 rows | Proposed Month/Cost Center/Company key has 36,014 combinations; two full rows repeat. The field named Month contains 1,743 distinct parsed dates | Intended grain, repeated-total meaning, currency, flow versus closing-balance definitions and actual date role | Do not assume monthly grain from the name. Flow totals and snapshot balances require different calculation recipes. Do not deduplicate or infer a closing selection rule merely to complete a binding |
| Mortgage rates, 523 rows | 523 distinct observation dates; two finite numeric series | Rate units, meaning and reporting basis | Compatible rate series can support time and paired comparison. Their sums are not ordinary totals. Indexing rates is a separate interpretation from percentage-point differences |
| Bike snapshot, 925 rows | Bike ID is unique and complete. Coordinates pass basic latitude/longitude range checks. No time field is supplied | Bike identity and flag definitions, coordinate CRS/source, measurement meaning | Point mapping and bike profiles are candidates. Range checks do not establish CRS. No temporal evolution can be derived from this flat snapshot |
| Supply-chain OrderList, 9,215 rows | Exactly one distinct Order Date | Order/line grain, quantity and weight meaning, port identities | Ordinary categories and distributions can remain useful. The date field does not support a trend or repeated cycle in this input. Port names still need reliable identities/locations for a map |
| Call centre, 32,941 rows | The timestamp-named column contains 31 distinct date-only values | Contact grain, duration units/definition, completeness and exposure | Daily patterns can be candidates. Hourly heatmap is unsupported by the recorded resolution. A weekday summary needs day-level calculation and exposure rules, not a mean of arbitrary source rows |

## What the trials clarify about acquisition

1. A generic field profile is only the first evidence packet. The useful next computation depends on a semantic proposal: overlap checks require an entity and group; coherent profiles require a chosen grain; time summaries require the role of a date.
2. Relationship and operation judgements must be scoped. The same entity can partition one grouping and overlap another. A global exclusive/nonexclusive property is insufficient.
3. Value patterns can contradict a convenient name-based assumption without supplying the intended replacement. Financials' Month field is the clearest example here. Return the observed resolution and a date-role question to interpretation; do not manufacture a monthly business definition.
4. Required knowledge depends on the operation. A rate's distribution can be useful without reconstructing an aggregate rate. Missing geography does not stop distribution views; a missing inflation index does not stop nominal comparisons.
5. Typed semantic outputs need targeted checks, not only schema validation. The useful model output includes proposed keys, related fields and component roles so deterministic computations can test consequences.
6. Passing a structural check is narrower than a semantic determination: coordinates in range do not prove CRS; a unique patient identifier does not prove person identity; timestamps do not prove complete observation coverage.
7. Statistical evidence comes after valid observation construction. It can inform grouping, density adaptations and order while preserving Few's ordinary coverage.

## Requirements sharpened by these trials

The acquisition recipes need to return structured, scoped determinations rather than prose descriptions alone. Specifically:

- Candidate entity and observation definitions with explicit key fields and repeated-attribute expectations.
- Relationship kind: observed dependency, intended hierarchy, entity membership or formula, each distinct.
- Date role, represented precision, observed support and process interpretation as separate outputs.
- Calculation expression stages and result grain, including whether aggregation changes the entity population or unit meaning.
- Conditional prerequisite references for geography/calendar/price enrichment, rather than a dataset-wide enrichment-complete flag.
- Binding-level support and interaction prerequisites, with dependent determinations that can be revisited after metadata amendments.

These sharpen the existing information contract rather than introduce a new product workflow for each sample anomaly.

## Remaining empirical work

The recipe inventory covers all 25 knowledge keys and all 48 investigation consumers structurally. That is not evidence that every recipe can be acquired automatically, nor that every investigation has a tested expected binding. Seven manually interpreted examples expose the needed loop; they do not choose the model/provider, establish inference accuracy or settle all template policies.

Before claiming a working system, supply independently reviewed semantic expectations, execute inference when access exists, compare its scoped determinations and bindings against those expectations, and test held-out dataset families. Measure downstream errors and correction burden as well as schema completeness. Detailed chart policies such as signed contribution, temporal percentage denominator and estimator defaults remain explicit design work; a model must not silently decide them as metadata facts.
