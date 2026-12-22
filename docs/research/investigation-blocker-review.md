# Investigation blockers: evidence review

Status: inspection of the checkpoint inventory at prototype commit `9dd4780`. This is a work breakdown for decision #8, not approval of template methods or defaults. Whole-app prototyping remains paused.

Inputs: [framework](../investigation-framework.md), [criteria](chart-build-criteria.json), [inventory](investigation-inventory.json), [exercise policy](investigation-exercise-policy.json), and `prototypes/investigation-inventory/evaluate.py`. Counts below select records whose final status is `unresolved`, then group by investigation ID. They describe this generator's coverage, not charts, independent problems, or priority.

## What the unresolved records actually require

| Variants | Records | Acquisition / interpretation | Reusable policy / method | Evaluation work |
|---|---:|---|---|---|
| C05, C06 | 738 | Scoped time meaning, endpoint coverage, membership and valid operations | Endpoint selection, entrants/exits, missing versus zero; whole when displaying shares | Construct category × period series and link endpoints to intermediate observations |
| T05 | 369 | Numerator/denominator populations and membership | Define the percentage question, whole and signed/zero handling | Bind and compute the selected percentage definition |
| T07 | 292 | Whether relative ratios make sense for the quantity; financial time role | Baseline and near-zero/negative interpretation | Evaluate scoped quantity support beyond the current count/total shortcut |
| T08 | 281 | Comparable periods and quantity meaning | Previous calendar period, partial/missing periods and zero/negative bases | Match calendar periods and evaluate defined changes |
| C04, C01 | 235 | Signs, zero totals and partition evidence | Concentration ties/bands/encoding; signed composition | Apply chosen conventions to scoped contributions |
| R03, R04, R05 | 76 | Transform meaning where mathematical domain alone is insufficient | Smoother/parameters; density adaptation | Evaluate and eventually materialise selected methods |
| T01, T02, T03 | 153 | Financial date/process interpretation | Any resulting temporal aggregation restrictions | Propagate the acquired interpretation through period operations |
| T10, T11 | 14 | Exposure and absence meaning for recurring positions | Comparable cycle summaries | Compute period/cycle support without filling unknown days with zero |
| T04, D06 | 48 | Population/composition context | Changing-population comparison conventions as needed | Measure within-period/group support; these checks were not executed |
| T06, T09, T14, T15 | 32 | Compatible series, units and common coverage | Scale/alignment; horizon bands; lag conventions, separately by investigation | Construct real series pairings and measure overlap; current family records are placeholders |
| G01, G02 | 8 | Geometry/CRS, geographic identity and actual matching coverage | Unmatched/overlapping locations and scale treatment | Match and evaluate the selected mapped calculation |
| T16 | 3 | Currency/price basis, appropriate index and coverage | Base period and frequency mapping | Join adjustment context with provenance and preserve nominal values |
| M04, M05 | 38 | Profile semantics and eligible attributes | Similarity/search/clustering representation, scaling and method | Execute and assess the chosen methods |
| T13 | 3 | Observation-process interpretation | Connection convention conditional on that interpretation | Distinguish irregular measurements from event rows |

Total: 2,290. Columns deliberately overlap: resolving one dependency does not establish the rest. The financial process hold also propagates into other temporal variants in the table.

The common `required_policy_defined` flag cannot supply this taxonomy: `binding()` sets it to null whenever the specific flags are unresolved, including unexecuted checks and missing acquisition. Likewise a null `calculation_supported` can reflect unknown time process, not an arithmetic defect. Read the specific criteria and context before interpreting these common flags.

## C05/C06: missing binding construction precedes policy evaluation

The evaluator loops over ungrouped operations, time fields and day/month/year grains. It emits C05 and C06 using that same temporal context, with no category field, endpoint selection or categorical period values. Both receive three unconditional unresolved outcomes. Thus 738 records are 369 repeated temporal contexts across two variants, not 738 established categorical comparisons awaiting one policy choice.

| Dataset | C05 | C06 |
|---|---:|---:|
| Superstore | 192 | 192 |
| Hospital | 21 | 21 |
| Contact records | 24 | 24 |
| Mortgage rates | 9 | 9 |
| Supply OrderList | 72 | 72 |
| Financials | 51 | 51 |

This construction masks distinctions already visible in the evidence:

- Supply's 72 contexts per variant each have only one observed period. Two-period comparison needs a support check before being treated as a policy problem.
- Mortgage contexts exist without identifying categorical items. A pair of rate measures is not automatically a categorical contribution comparison. Candidate construction must establish the item role or report that it is unassigned.
- Financials' 51 contexts per variant also carry an unresolved calculation flag because time process is unknown. Implementing categorical series will not resolve that interpretation.
- Superstore's first context is row count over Order Date at daily grain. A category assignment still has to be made. Distinct orders by Category and by Region have different partition behaviour, already demonstrated by the categorical inventory; share eligibility must be checked at the actual period scope.

The placeholder reason calls these “item-composition” bindings, but C05 criteria explicitly allow absolute versus share calculations. Do not turn partition or positive-whole requirements into universal prerequisites for absolute count/sum/mean comparisons. Apply whole requirements when a share representation is selected. C06 must preserve the same item/calculation identity and link to the endpoint comparison.

## Original proposals before the follow-up exercise

The [follow-up exercise](#follow-up-evidence-for-c05-and-c06) constructed category × period bindings and inspected period support, identities, calculation validity, overlap and gaps. The remaining method choices below can wait for implementation.

Keep acquisition findings scoped: observed presence/absence and partial boundaries can be measured, but complete reporting coverage and the meaning of an absent category cannot be inferred solely from missing rows. Unknown absence must remain unknown. Preserve actual values alongside any separately eligible share representation; do not silently zero-fill entrants or exits.

Other independent progress is possible: measure within-period distributions for T04/D06, establish financial time meaning, or investigate geographic matching. Smoother, concentration, horizon and clustering choices require their own method work; extra source profiling cannot choose those policies. T05's unresolved percentage question should be discussed explicitly before implementing a denominator.

Passing outcomes remain useful controls: actual-value comparisons versus overlapping composition, recorded-hour Hospital versus date-only contacts, and mixed Bike profiles versus its one-quantitative-field table lens. These distinguish analytical purposes and scoped support. Existing passing flags remain exercise evidence; this review does not verify chart rendering, transformed display values, inference accuracy or held-out generalisation.

## Follow-up evidence for C05 and C06

The [category-period exercise](category-period-support.jsonl) now measures support for the same item and operation through time. The original inventory remains the baseline. These observations carry no build decisions.

**A valid endpoint share can conceal an unsupported trajectory.** In Superstore, grouping Profit totals by Category and Order Date month gives three recorded values each month from January 2018 through December 2021. Both boundary months support ordinary composition. Only 27 of 48 months support it across the span. In March 2018, Furniture contributed −1,128.66 while Office Supplies and Technology contributed 1,270.41 and 356.97 respectively, rounded for display. All 21 months with negative contributions still have actual values. A rule that tests only the endpoints would miss this distinction.

**The grouping changes what a count means.** Distinct orders overlap across Category in all 48 months. They partition the recorded whole across Region in all 48. Actual counts remain computable in both. By State, 17 states occur at both boundaries, four only at the first of the two boundaries and 19 only at the last. Just four have recorded orders in every month. The data alone cannot establish business entry, exit or zero activity.

| Source | Grouped operations across dates and grains | At least one named item with values in ≥2 periods | In ≥3 periods |
|---|---:|---:|---:|
| Superstore | 1,296 | 1,296 | 1,296 |
| Hospital | 120 | 120 | 80 |
| Contact records | 180 | 60 | 60 |
| Supply OrderList | 420 | 0 | 0 |
| Financials | 156 | 120 | 120 |

Each row counts combinations of population, date field, grain, dimension and generated operation, including valid-value counts. Two or three observations anywhere in the series measure possible support only. Contact records span multiple days within one month. Supply has one date. Mortgage has no supplied categorical dimension and Bike has no supplied time field. Financials still needs a time-role interpretation before temporal comparisons can pass.

The exercise uses first and last observed periods as diagnostic boundaries. It matches exact nonempty source labels within the supplied population. Label stability, complete exposure and partial-period comparability remain unverified. Each ordinary share uses the independently recomputed recorded whole for its own period, with nonnegative additive groups and a positive reconciled whole. The calculation withholds shares for unnamed or undefined groups, overlap, signed contributions and nonadditive operations. This trial leaves the general T05 denominator question open.

For decision #8, retain separate evidence for endpoint values, intervening support and each period's whole. A missing item, an undefined calculation and a recorded zero require distinct treatment. The outstanding design choice is how to present an endpoint comparison when its share trajectory breaks. A candidate is to retain the supported endpoint shares, mark unsupported months as gaps and offer the actual-value trajectory separately with its own units.

## Per-item coverage for time series and slopes

The user requires handling uneven coverage within one categorical comparison. Round one confirmed common endpoints, interior gaps and whole-period denominators for T01, C05 and C06. The examples use null for missing records. Metadata specifying zero activity changes the available values before these checks. Both the item identity and the common calendar matter.

Superstore distinct orders by State, using Order Date from January 2018 through December 2021, illustrate why a percentage of months observed is insufficient.

| State | Recorded months | Missing months | Endpoint evidence | Recorded runs |
|---|---:|---|---|---:|
| California | 48 | None | Both | 1 |
| Florida | 46 | February 2019 and April 2020 | Both, from 1 to 7 orders | 3 |
| Washington | 46 | January 2018 and February 2020 | December 2021 only, 12 orders | 2 |

Across 49 states, 17 have both endpoints. Four of those have observations throughout and 13 have interior gaps. Four states have only the first endpoint, 19 only the last and nine neither. Those nine still supply time-series evidence. Changing the common start to February 2018 gives Washington a pair and changes the comparison for every state.

| Investigation | Exercise behaviour |
|---|---|
| T01 category time series | Keep each item's recorded runs on one shared calendar. Break at every unavailable period. Preserve single observations as points. A run establishes adjacency only. The observation process still governs whether connecting marks is appropriate. |
| C05 slope | Use the same two distinct periods for every item. A pair supports comparing the two recorded values even with an interior gap, subject to comparability. Retain one-sided values without a slope. Neither endpoint gives no slope. One selected period cannot form a pair. |
| C06 trajectory | Retain the C05 identity, calculation and boundaries. Show the observed runs and gap reasons. Two endpoints alone supply no intermediate evidence. Preserve time-series access for items without a pair. |
| Ordinary recorded shares | Keep all recorded contributors in each period's whole, including one-sided items. Recheck availability separately from actual values. Changes in reporting membership can affect shares even when arithmetic reconciles. |

Each unavailable period carries a reason. A missing calendar bucket, an item missing while others report, an undefined calculation and a withheld share have different implications. A recorded zero remains a value. No observation alone establishes that a country entered or left the population. Claims about complete reporting, inactivity or comparable exposure require scoped evidence. An item absent from the entire source requires an external roster to identify.

### Validation exercise for issue #7

Stocks is outside the seven exercise fixtures. The four companies each have one Close observation per month from January 2019 to December 2021. January 2022 has two dates per company, so the test bounds the comparison before that month to avoid choosing a price aggregation. It removes Google's March 2020 and Tesla's December 2021 observations in memory. Google retains both endpoints with a break, Tesla loses the pair, and the other two companies retain identical coverage. These gaps were introduced for testing. The source contains all four companies on each recorded date.

Additional checks cover a shared missing leap day, a completely absent boundary, a recorded zero, an undefined calculation, changing the common range, and signed contributions interrupting shares while actual values remain available. This validates the handling of known cases. Semantic inference and display quality remain untested.
