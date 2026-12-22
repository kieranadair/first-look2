# Statistical and model support — working policy

Status: purpose and visibility decided through [Decide how statistical methods support framework coverage](https://github.com/kieranadair/first-look2/issues/4). Statistical/model methods work behind the scenes to enrich metadata and inform prepared chart population; specific capabilities and tools below remain candidates to test. It uses the [preserved research](research/tabular-models-and-relevance.md), working classification contract and view-population model. No statistical selector, model pipeline or benchmark has been implemented. Candidate methods are not selected dependencies.

## Purpose

Few supplies the investigations. Computation and modelling support their construction and use: calculating what a view displays, establishing what the data supports, helping organize meaningful assignments, and enabling relevant exploratory operations. These roles must not collapse into a single interestingness score that determines all coverage.

The app provides initial understanding of a curated dataset. It does not need an analyst-selected prediction target or a hypothesis-testing workflow to construct its initial investigation. Absence of strong association, anomalies or significant tests does not remove useful distributions or comparisons.

## Four distinct roles

| Role | Examples | Intended effect |
|---|---|---|
| Compute the prepared view | Counts, valid sums/ratios, quantiles, bin frequencies, box summaries, moving averages and indexed values | Produce correct displayed quantities using the established meaning/grain and explicit template conventions |
| Establish support and presentation | Group counts, signs, ties, joint density, cadence/coverage, compatible temporal support | Inform usable grains, axes/transform domains, panels versus optional filters, density adaptations and particular view prerequisites |
| Help choose and organize assignments | Descriptive association, distribution contrasts, concentration, redundancy and candidate cyclic structure | Inform construction defaults/order within the framework while retaining broad meaningful coverage; selection rules or AI judgement remain to test |
| Support further exploration | Fits/smoothers, unusual-observation inspection, lead/lag alignment, profile grouping | Offer operations grounded in the supplied catalogue where useful, preserving context and original observations |

An operation can serve more than one role. A calculated quartile is essential to a prepared box plot; an anomaly model is not essential to a distribution investigation. Mathematical calculations do not substitute for semantic classification: a model score cannot justify summing rates or treating IDs as measured magnitudes.

## Application across all seven sections

| Section | Useful support | Keep in view |
|---|---|---|
| Categories | Group counts, valid sums/ratios, overlap, contribution/concentration, peer summaries, cardinality | Actual calculation meanings; percentage whole; original context during drill-down. No association score needed to justify basic category views. |
| Measures | Quantiles/spread, signs/ties, group support, frequency summaries and distribution differences | Detailed quantiles first; complementary summaries; unusual values remain observations. Different shapes can share box summaries. |
| Space | Coordinate/match coverage, group support and appropriate counts/amounts/rates | Spatial meaning, correct level and reliable geometry first. Spatial clustering/statistical significance is not a prerequisite for an eligible prepared map. |
| Time | Per-series cadence/coverage, comparable exposure, variability, recurring patterns and alignment | Recording process, absence semantics and allowable grains. Statistical regularity cannot manufacture missing observations or prove a holiday cause. |
| Quantitative relationships | Paired support, joint density, linear/monotone/broader dependence, fitted shape and influential observations | Most granular meaningful pairing; scatterplot remains useful when a single coefficient is weak. Record mathematical coupling between derived measures. |
| Categorical relationships | Joint group support, compatible measures, group contrasts and layout size | Few's measure comparisons across crossed dimensions, not just an association coefficient between category labels. Contextual dimensions can be panels or optional filters. |
| Profiles | Meaningful representation, scales, missingness, similarity and candidate grouping diagnostics | Coherent profiles; brushing retains context, filtering only when useful; categorical codes are not automatically numeric distances. Clusters are exploratory groupings. |

## Candidate tools earn a specific role

The research identifies inexpensive profiling/descriptive calculations as useful baselines; classical association, smoothing/time-series methods and clustering can add support. Tabular foundation models may help with nonlinear/conditional relationships, embeddings or unusual observations. They do not intrinsically establish business semantics or all analytical relevance.

This does not select an exclusively deterministic system or a mandatory linear sequence of engines. Test explicit rules and hybrid judgement against the same intended chart/data cases. For each additional model, identify the construction/exploration decision it improves and compare usefulness, coverage, error, stability and latency with a simpler approach. Do not add a prediction page or require targets merely to justify model usage.

Different candidate association scores are not universally comparable. No significance threshold, top-N chart cap, cluster count, smoothing estimator, lag-search range or model checkpoint is chosen here. Support and cost conditions belong to the relevant method; they should not become sample-specific exception workflows.

## Interpretation and interactions

Outliers are unusual observations, not automatically bad data. Fitted lines and lagged patterns describe relationships, not causes. Model-prepared or imputed values must not silently replace observed data. Grouping requires a representation that preserves meaningful comparisons.

The agreed interaction principles still apply: remove data only when removal helps clarity/inspection; preserve context by brushing or appropriate comparisons; retain original contribution bars/whole during drill-down. A score alone does not authorize automatic exclusion.

## Agreed role and visibility

User decision: statistical and model capabilities work behind the scenes. Few provides the flow; these methods obtain/enrich the metadata needed to follow that flow well. Useful splits or trends can inform chart population—for example, a meaningful grouping or separate view—within the existing framework.

Do not make a separate findings feed, prominent statistical narrative or analyst-led hypothesis-testing loop part of this baseline. Ordinary chart quantities and prepared summaries remain visible as required to read the views. The metadata review remains inspectable and amendable; backstage methods are not an unreviewable source of truth.

Record pattern evidence at its relevant scope and grain so it can inform the binding: involved fields/groups/time span, useful split or pattern description, support and method/provenance. This is a proposed information representation, not a selected statistical method or instruction to add a new user-facing report. A useful split informs an appropriate comparison, facet, grouping or default; it does not automatically justify filtering away context.

Exact computations, thresholds, providers, AI/rule allocation and the utility of particular splits must be tested on our charts and datasets. This decision settles purpose and visible behaviour, not empirical accuracy or the necessity of every candidate tool listed above.
