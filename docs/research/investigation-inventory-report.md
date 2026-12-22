# Investigation inventory exercise

Status: executable nonvisual logic exercise using manually normalised dataset properties, scoped agent interpretations and explicitly provisional template policies. This is not an automated semantic classifier or visual approval.

## Results

| Dataset | Passing | Failing | Unresolved |
|---|---:|---:|---:|
| tableau_superstore__orders | 1371 | 820 | 1067 |
| rwfd_hospital_er | 268 | 116 | 146 |
| rwfd_call_center | 276 | 210 | 148 |
| wow_mortgage_rates__mortgage_rates | 44 | 16 | 58 |
| wow_bike_sharing__free_bike_status | 19 | 138 | 8 |
| rwfd_supply_chain__orderlist | 509 | 926 | 359 |
| rwfd_financials | 254 | 177 | 504 |

Total: **7,434 evaluated assignment/family records**: 2,741 pass, 2,403 fail and 2,290 remain unresolved. All 48 variants have coverage records for each of seven datasets. **26 variants have at least one passing assignment** under the exercise policy.

These are not standalone-chart counts. Comparison families retain every supported group pairing behind one prepared comparison/control structure; overlays and profile operations are also catalogue variants. Passing assignments are all retained. No statistical significance or top-K threshold filters the output.

## Representative outcomes

- Superstore distinct-order counts by Category pass actual-value comparison and fail ordinary composition because orders overlap categories. Region order composition passes its observed partition check.
- Both mortgage-rate fields pass detailed distributions and single-distribution frequency polygons without a categorical grouping.
- Hospital recorded time supports the hour-by-date count matrix under explicit recorded-clock/observed-cell assumptions. Contact dates do not support that hourly view.
- Supply OrderList fails trend support because its input has one date. Its non-temporal investigations remain independent.
- Bike mixed profiles can pass with numeric range and categorical attributes. Table lens remains unsupported with only one meaningful quantitative attribute. Geographic location is recognised but point mapping remains unresolved without established coordinate reference/matching support.
- Customer Region is not assigned as one scalar profile attribute when the customer spans regions. Verified Segment can remain a scalar attribute.
- Crossed-category multi-measure bindings list actual generated count/mean/total expressions and their support rather than using a generic multiple-measures flag.

## Why records do not pass

**Fail** means a requirement is contradicted for that assignment or representation under the declared exercise policy: overlapping composition, unsupported transform domain, single-date trend, nonexistent hourly precision, redundant hierarchy crossing, or absent required data roles. Some failures are presentation-policy dependent (for example the trial 20-item bar boundary), not permanent properties of the dataset.

**Unresolved** separates remaining work from failure. It includes missing dataset context/enrichment (geometry, exposure, index), undefined template methods (smoother, horizon, clustering/search) and assignment/evaluation logic not executed in this slice (categorical endpoints, multi-series alignment and some period-distribution support). Missing implementation must not be presented as evidence that the source cannot support a view.

The output preserves flags and reasons but does not yet offer a production taxonomy of unresolved causes. Several candidate assignments deliberately remain unresolved until their data dependencies or reusable policies are established.

A subsequent [blocker review](investigation-blocker-review.md) separates acquisition, reusable policy and unexecuted evaluation work across all 2,290 unresolved records. It also traces why C05/C06's 738 placeholder records are not yet categorical endpoint bindings. This review does not change their build flags or approve open policies.

## Explicit exercise assumptions

The policy file defines bar/treemap cardinality, empirical quantiles and plotting positions, histogram intervals, sample-tail/singleton treatment, panel/overlay organisation, temporal windows, scale conventions and profile interaction consequences. These are working inputs to the logic trial, not user-approved product defaults. Empirical singleton distributions are labelled n=1; no population-tail or statistical-inference claim is made.

Source values and zeros are preserved; gaps are not silently filled. Time summaries refer to recorded periods/observations. Unknown coverage does not become a complete-period claim. Where a requirement needs comparable exposure, that requirement remains unresolved.

## Verification and review

Fifteen automated tests passed, including tri-state propagation, exact criteria coverage, partition versus overlap, real temporal resolution, no invented maps, partial-implementation handling, all-pair access, scalar profile consistency, stale snapshot rejection, ungrouped frequency polygons, mixed profiles and explicit crossed calculations. A separate audit checked unique binding IDs, all build decisions and exact criterion references.

Subagent review caught and prompted corrections to mixed-profile versus table-lens support, ungrouped frequency polygons, overly generic policy assertions, unidentified crossed calculations and unknown process treatment. No visual tests or charts were produced.

## Remaining boundaries

Every catalogue variant is represented, but candidate generation is not exhaustive across all compatible groupings, aggregate quantitative pairings and transformations. Some coverage records are explicit unassigned/unsupported records, not generated charts. The operation input contains 865 aggregate assignments; evaluation also creates raw-measure, temporal, crossed and profile families.

A passing record means its criteria pass under the scoped fixture meanings and declared trial policies. It does not mean a renderer exists or all display values/transforms have been materialised. Full chart data, selection-specific support, layout, useful default choice and empirical validation across held-out datasets remain subsequent work.

Run instructions: `prototypes/investigation-inventory/README.md`. Machine output: `investigation-inventory.json`. Policy: `investigation-exercise-policy.json`.
