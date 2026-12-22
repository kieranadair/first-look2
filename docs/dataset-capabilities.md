# Dataset properties that generate the investigation

Status: working simplification directed by the user. The app does not require a predefined business metric catalogue. It establishes dataset properties, derives applicable operations and populates Few's prepared investigations. The richer existing metadata keys remain useful evidence and are grouped below rather than discarded.

## Core model

`dataset properties → available operations → all passing investigation assignments → organised views and controls`

The first step determines what the table makes possible. Scripts measure observable properties; semantic agents fill interpretive gaps. The engine derives totals, counts, averages, ratios, time transformations and compatible comparisons from those properties. An analyst or model does not have to define and name each result before it can appear.

## Eight property families

| Property family | What initial analysis establishes | What follows from it |
|---|---|---|
| Observations and entities | What a row represents, entity identities, repetition and population | Row/entity counts; meaningful aggregation grains; coherent scatter points and profiles |
| Values and allowable operations | Measures versus codes, sums/counts permitted in context, units, supplied rates/ratios and components | Totals, observation means, per-entity averages, count/count and other meaningful ratios; valid transformations |
| Categories and hierarchies | Categories, natural order, cardinality, memberships, overlap, parent-child paths | Ranked comparisons, composition, bars versus treemaps, expanded detail and contextual drill-down |
| Time | Date roles, precision, supported grain, cadence, span, absence meaning, calendar and series identity | Period aggregates, trends, variability, cycles, moving averages, temporal coordinates and time controls |
| Space | Geographic roles/levels, contextual identities, coordinate/boundary support and matching | Appropriate point/area maps and geographic navigation |
| Value shape | Ranges, signs, zeros, ties, quantiles, density and variation at relevant grains | Detailed distributions, interval summaries, scale/transform choices, representation support |
| Joint structure | Compatible pairs and distributions, group differences, association shape, relative magnitudes and coherent profiles | Scatter combinations, distribution comparisons, facets, aligned scales, grouped/default views and profile exploration |
| Context and evidence | Source/table meaning, parsing interpretation, observation scope, provenance and amendments | Traceable semantic values, reproducible checks and local invalidation of dependent flags |

The companion `research/dataset-capabilities.json` maps the existing 25 keys into these eight families and gives all 48 investigation consumers their property dependencies. This is an organisation of the working contract, not eight booleans. Properties retain the scope needed for each operation: entity, grouping, population, series or time.

## Derive calculations from properties

Start with simple reusable aggregate expressions at an explicit grouping and population:

- Count source rows to count observations.
- Count valid values when that is the relevant denominator.
- Count distinct keys to count identified entities.
- Sum fields established as additive for the grouping/time scope.

Then form the meaningful combinations consumed by Few's investigations:

| Derived operation | General rule | Meaning carried into display |
|---|---|---|
| Observation average | Sum of valid measured values / count of those same valid observations | Amount per recorded observation, using the measure's original unit |
| Per-entity average | A valid sum / distinct count of an appropriate entity in the compatible population | Amount or units per named entity |
| Count ratio | A valid count / another compatible count | Observations/entities per entity, or a proportion when the numerator is a subset of the denominator |
| Component ratio | Compatible aggregate components where the relationship supports division | Supplied or inferred rate/share relationship with explicit resulting meaning |
| Part-to-whole | Group contribution / stated whole | Percentage of the original meaningful whole; overlapping counts are not silently made into composition |
| Temporal summary or transform | A supported series plus the relevant window, baseline or denominator convention | Moving average, indexed level, change or percentage shape with its transformation stated |

Arithmetic expressions are generated, not separately authored as business metrics. Automatic labels name the operation and denominator: for example, amount per customer versus amount per source observation. Store calculation lineage as needed to compute, label and amend views; that record is not a required metrics-authoring workflow.

Ordinary `AVG(x)` is represented by sum/count of valid x observations, not every row if x is absent in some rows. A distinct-entity denominator produces a different useful average. Supplied rates/averages retain their own semantics; generating operations does not authorise summing them or recovering unknown underlying weights.

Use a finite generation sequence: source values and entity counts → meaningful grouped aggregates → compatible ratios → transformations required by the investigation. Do not recursively divide every newly derived expression by every other expression. Do not require a separately approved metric name or a business glossary entry for each generated calculation.

## Derive presentation and interaction

| Available evidence | Presentation/operation rule | Interaction consequence |
|---|---|---|
| Category cardinality and readable item lengths | Choose the prepared bar or treemap presentation according to tested policy | Expand item detail or navigate the larger set |
| Hierarchy and child cardinalities | Start with appropriate parent-level coverage; make eligible descendants accessible through drill | Retain parent context and the original contribution whole |
| Time precision, support and series count | Offer supported chronological/cycle/heatmap layouts | Only supported grain, span and recurring-coordinate controls |
| Temporal variation, density and relative magnitudes | Use trend/variability views, summaries, independent aligned panels or compact horizon variants where appropriate | Window, baseline, scale and band controls supported by that investigation |
| Value distributions and valid transform domains | Choose suitable bins and transformation candidates | Adjust summaries while preserving underlying observations |
| Entities, compatible measures and common grain | Generate quantitative pairings and group-comparison candidates | Brush linked entities; facet or inspect without losing context |
| Statistical evidence for a pairing or split | Select useful initial defaults, grouping or ordering | Keep all other passing combinations available |

“Heatmap” has a defined meaning within a template: a temporal heatmap requires temporal coordinates and valid cell aggregation; a density/correlation matrix would require its own prepared definition. The word alone is not permission to substitute an unspecified chart for a catalogue investigation.

Thresholds, estimators, denominator conventions and reference behaviour live in reusable template policies. Dataset properties supply inputs to those choices. Statistical results can help choose initial settings; absence of a strong pattern does not fail an ordinary valid investigation.

## Holistic coverage without rendering every variant at once

Generate every meaningful assignment that passes the chart criteria. Organise that coverage through initial defaults, hierarchies, grouped small multiples and direct controls. Eligible detail remains accessible; it is not pruned by an interestingness shortlist. Parent/child drill can reduce upfront charts while preserving the investigation. A selector can expose alternate passing quantitative pairs without requiring every possible pair to occupy its own initial card.

Do not conflate two decisions:

- **Eligible coverage:** which operations and investigations are supported by the dataset?
- **Initial presentation:** which supported levels, views and combinations are shown first, and how are the remainder reached?

The user has established holistic coverage with useful defaults and drill-down. Exact default/cardinality thresholds and control layouts remain to test. This does not reopen the product purpose or the chosen Analytical Journal feel.

## Changes to the existing work

- The classification contract describes properties and the lineage of generated calculations; it is not a catalogue of predefined metrics.
- The semantic judgement contract primarily obtains meanings, entities, relationships, aggregation capabilities and context. Its optional calculation-candidate specimen illustrates a supported expression; it is not a mandatory model call for each ratio.
- Acquisition recipes gather facts needed by operation and chart rules. They do not need a bespoke metric interpretation for every generated sum/count expression.
- The 48-chart criteria continue to evaluate the resulting bindings. Passing means inclusion; initial presentation can use the hierarchy/default mechanisms above.

The bounded operation-inventory exercise is now executable: see [results and limits](research/operation-inventory-report.md) and `prototypes/operation-inventory/`. The same rules generated 865 operation/grouping assignments from manually normalised properties across seven tables, without a named metric list. Temporal/shape transformations and chart flags remain outside that implementation. Next is operation-to-investigation evaluation, not another predefined-metric catalogue.

That next step now has a separate [investigation-inventory exercise](research/investigation-inventory-report.md). It evaluates assignments/families against the 48 criteria variants with provisional policies and explicit unresolved states. It does not imply exhaustive candidate generation or production-approved chart defaults.
