# Investigation framework and chart catalogue

The sequence comes from the user's summaries of Stephen Few's *Now You See It*, annotated examples, and agreed extensions. This guide preserves the analytical purpose of each investigation. The [specification](https://github.com/kieranadair/first-look2/issues/9) defines accepted scope, the [chart criteria](research/chart-build-criteria.json) define eligibility, and the [integration evidence](integration-verification.md#catalogue-audit) records implemented coverage. The [README](../README.md#move-through-the-investigation) documents the controls and their current defaults.

## 1. Variation within categories

Use ordered horizontal bars to rank items or compare them in their natural order. Aligned bars compare actual row or entity counts, sums, and approved means. The peer median and interquartile range describe the full comparison.

- A share needs a meaningful whole and a non-overlapping partition at the stated grain. Superstore orders can span product categories. That permits actual counts by category and can withhold ordinary category shares.
- Drill-down shows children alongside parent bars using the same original whole. Treemap area represents a nonnegative contribution. An independent calculation, including a signed measure, can determine colour.
- Pareto shows ranked individual contributions and cumulative percentage of the same whole. Signed values still serve actual rankings when ordinary contribution shares are unavailable.
- Slopes compare supported common endpoints. Show a lone observation as a dot. The companion trajectory shows the dates between endpoints and preserves gaps. A period’s share denominator includes all eligible items, including items without both endpoints.

## 2. Variation within measures

Start with the individual observations in an ordered quantile plot. Use quartiles, histogram or frequency polygon, and strips with optional boxes to understand centre, spread, tails, gaps, and concentrations. The mean is sensitive to extremes and relevant to totals. The median describes the middle of the ordered sample. Local outlier controls preserve the source observations.

Group comparisons use consistent value scales, equivalent rank positions, and common intervals. Relative frequencies within each group account for unequal group sizes. Use aligned boxes for compact comparisons and quantile panels for finer detail. Q–Q plots, companion strips, and percentile differences match percentile positions rather than observation identities. Use an equal-scale diagonal for Q–Q equality and an explicit direction and zero reference for differences. Period distributions need enough comparable measurements for their summaries.

## 3. Variation across space

Use filled areas for comparable geographic values with identified boundaries. Use point locations for observed coordinates with a reviewed coordinate reference system. Circle area can encode a valid nonnegative amount and colour can encode a supported measurement. Preserve unmatched places and coincident observations in the evidence. Geocoding arbitrary place names remains a candidate.

## 4. Variation through time

Use chronological lines for comparable periods and unconnected dots for irregular observations. Establish date role, actual precision, expected cadence, process, calendar, scoped coverage and lawful aggregation. Generated periods are display positions. Only supported event or flow counts and additive totals can gain a zero from the reviewed absence rule. Keep recorded nulls and observed zeros distinct.

- Compare actual observations with complete trailing moving averages and low, mean, and high references. Show changing distributions with period boxes and a connected median where support permits.
- Compare measures or items on a shared time axis. Use common value scales for compatible quantities, or aligned panels with independent value scales. Period shares use their own full wholes. Indexed change uses an explicit common baseline and meaningful zero. T08, a distinct period-to-period rate-of-change view, remains a candidate.
- Compare repeating positions with a summary and the date-ordered progressions behind it. Use a heatmap for dense calendar coverage and horizon rows for signed variation around a baseline. Preserve coverage and stable scales when changing the display range.
- Lead or lag aligns series with a disclosed calendar shift and retains original dates. Constant-price comparisons require a reviewed nominal measure and an applicable index and reference period. External index acquisition remains open.

## 5. Quantitative relationships

Use scatterplots at the most granular meaningful paired grain. Pairing requires compatible measurements from the same source observations or reviewed entity calculations. Use group panels and smaller, translucent marks when they help with dense data. Supported fits, influence comparisons, local smooths and transformations retain access to the original paired values.

Use the table lens to scan many quantitative attributes of the same profiles. Sorting preserves row alignment, and columns retain independent scales.

## 6. Categorical relationships

Compare category combinations directly. Use a dimension for the bars and a distinct one for the panels. Additional reviewed context can define smaller panels or a local filter. Aligned measures retain category order. Quantitative facets use paired observations and comparable scales. Distinguish absent combinations, combinations outside the hierarchy, and observed cells with missing values.

## 7. Multiple perspectives and variables

Use parallel coordinates for coherent row or entity profiles with supported numeric and categorical axes. Entity categories need a single observed classification per entity. Use brushing to highlight profiles while retaining peers. Filter only within the local view and preserve its reference ranges. M04 profile search and M05 clustering remain candidates.

## Metadata and validation

Use [dataset properties](dataset-capabilities.md) and the [requirements matrix](research/chart-requirements-matrix.json) to trace each investigation to the evidence it needs. Keep the binding’s fields, calculation, population, grain, references and controls explicit. Apply [eligibility rules](chart-build-policy.md) before choosing presentation, and revisit dependent bindings after a metadata correction.
