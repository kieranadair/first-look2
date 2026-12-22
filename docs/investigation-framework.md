# Investigation framework and chart catalogue

## Authority and status

This catalogue preserves the user's account of Stephen Few's Now You See It, their handwritten notes and photographed examples, and their proposed extensions from the originating conversation. It is the starting specification for metadata requirements, chart-population rules, prototypes and validation. It is not an independently verified transcription of the whole book. Do not substitute a generic chart recommender for this framework.

Statements labelled **candidate** or **open** remain untested or undecided. Purposes describe what the views help an analyst examine; they do not imply automatic discovery or causal explanation. Exact source images remain in the conversation; they have not been archived as repository assets.

## End-to-end investigation

1. The analyst supplies one prepared, curated flat CSV/Excel table. Source preparation and joins happen elsewhere.
2. Automated profiling, types, tests, LLM descriptions and potentially typed decision models establish structural and analytical metadata. The first screen lets the analyst review and amend it.
3. Populate one scrollable page per section below from prebuilt best-practice templates. The framework defines coverage; metadata/rules establish applicable fields, calculations, views and controls. Statistical/model evidence supports these choices rather than restricting the app to noteworthy results.
4. The analyst examines variation within categories and measures, geography and time, then relationships among quantitative variables, categorical variables, and multiple perspectives. This records the supplied section order; enforced linear navigation and completion gates have not been specified.
5. Filtering and brushing support closer examination. View-level operations can select variables, regroup, aggregate, transform, compare, annotate or enrich where appropriate. Their exact availability is a later decision. Chat is not required.
6. Return to the populated app as the reusable analytical environment. Saving views is optional. The aim is enough understanding of patterns, shape, relationships and holes to proceed with downstream work; no mandatory findings journal or significance-based completion test was requested.

## Interaction principles across the whole framework

User refinement: a Category × Segment comparison may use Country as an optional filter, or show a separate graph per country when the number of countries makes that practical. Generalise this as assigning dimensions to the central comparison, separate panels, or optional filtering according to the investigation and readability. It is not a fixed special rule for Country and not a blanket ban on dimension filters. Cardinality informs the panel-versus-filter choice; no numerical cutoff or deterministic-versus-AI selection method is settled.

User clarification: choose interactions by their analytical purpose across the framework, rather than treating filtering as a general way to select a population on any chart.

- **Filtering removes data from view only when removal helps visual clarity and inspection of what remains.** Examples include reducing a crowded scatterplot when small multiples are unsuitable, or inspecting a smaller time span. These illustrate the general principle, not a closed list of permitted uses. Make a filter available where removal is useful; a field's existence alone does not justify a filter control.
- **Preserve useful comparison context.** A category contribution chart should not become a South-only chart merely because Region is available. Category-by-region comparisons already belong in relationships between categorical variables; populate that part of the framework instead of making the analyst reconstruct it through filters.
- **Drill-down adds detail while retaining context.** In the categorical contribution view, keep the original category bars and their percentages of the whole visible, and expose the selected category's subcategories with percentages of the same whole total. Do not replace the parent view or rebase children to 100% of their parent.
- **Brushing/highlighting retains context.** Existing profile brushing highlights items while keeping others visible. Highlighting South's contribution inside each category bar is a separate possible extension outside the supplied Few framework; the user did not require it for the initial build.
- **Filter propagation is separate from filter purpose.** Where filtering is useful, the agreed chart/linked-companion scope applies; broader scopes need explicit controls. This does not require universal filters on all views.

The assistant's proposed blanket rebasing of percentages and peer references after filtering was not accepted and is withdrawn. Drill-down's same-whole rule is settled here; it does not settle every calculation/reference policy for other purposeful visibility operations. Preserve the meaning of each prepared investigation rather than attach a generic recomputation rule to every interaction.

## 1. Variation within categorical variables

### Investigations and views

| Investigation / purpose | Prepared view | Specified behaviour and status |
|---|---|---|
| Rank items and understand their relative contributions; see the high-level distribution across a dimension | Ordered horizontal bar charts | Part-to-whole uses percentages where a meaningful whole exists (user-confirmed). Sums/counts/averages comparisons show the actual values of their respective calculations, rather than normalising them to shares. Preserve natural ordinal order where ranking would lose meaning. |
| Compare counts, sums and averages and understand why groups differ | Aligned horizontal bars for a dimension across selected measures/calculations | Candidate arrangements compare sum, count and sum/count. Validate each calculation, not every numeric column. |
| Understand large sets that cannot be read as bars | Treemaps | Full-screen presentation; size encodes a valid nonnegative count/measure and colour supplies another value. The notes propose colour for values that may cross zero. Start at the highest hierarchy level not covered by bars and allow movement to coarser/finer levels. |
| Understand concentration in contributions by individual entities | Pareto / decile contribution view | Examples: top 10% of customers' share of sales, top 20% of orders' share of profit. Sketch combines contribution bars and a cumulative line, marking notable bends. Pareto/Lorenz alternatives and their exact construction are **candidates to test**. |
| Compare how items' contributions changed between two periods | Slope charts | Same semantic eligibility as ranking and aggregation views; drill into subcategories where applicable. Handle new/disappearing items and percentage denominators explicitly. |
| Understand how the two-period change developed | Time-series lines for the intervening periods | Connect endpoint comparison to trajectory; shares of total are proposed. Reuse temporal aggregation and missing-data handling from the time section. |

### Reference context and layout

- Horizontal bars should have a median/average reference line and shaded 25th–75th percentile band where appropriate to the displayed items. These summarise the plotted values, helping position each item relative to peers. Choice of mean versus median is **open**; behaviour when filters change the reference population also needs specification.
- Proposed initial overview: prioritise dimensions with at most roughly 10 items to keep charts visible together or reduce scrolling. Show dimensions with up to roughly 20 items below these; larger sets use treemaps. These are **layout thresholds to test**, not settled universal rules. Date/time fields are excluded from this particular item-count rule in the notes.
- Allow hierarchy drill-down to expanded lists when the next level fits, but do not omit eligible standalone dimensions merely because they are not in a hierarchy.

### Semantic examples supplied by the user

- Sum of sales is meaningful; sum of profit can be negative and needs care for shares and visual encodings.
- Summing discounts is not meaningful in the illustrated dataset; a relationship to sales may be meaningful, with its precise formula still to establish.
- Quantity totals can obscure different units/items: 100 pens and one printer are not comparable units of business contribution.
- Distinct customers across product categories overlap; an individual may occur in several categories. Distinct orders may similarly overlap when an order spans categories.
- The example assumes an order belongs to one region, making region-based order counts different from category-based counts. This is a dataset property to establish, not a universal fact.
- Row counts can expose how the data is distributed, but reflect the observation grain.
- Counting subcategories within a product category can merely restate a known hierarchy; it is not automatically a useful view.
- Negative contribution values can break straightforward percentage/cumulative interpretations. Exact handling remains **open**.

## 2. Variation within measures

| Investigation / purpose | Prepared view | Specified behaviour and status |
|---|---|---|
| See the spread of individual values, extremes and changes along the ordered distribution | Quantile plot | The supplied book pages confirm Few's term: values are plotted as individual dots in ascending rank order, with quartile guides. Earlier verbal notes proposed high-to-low ordering and a dense-data percentile subset (1st, 10th, 20th through 100th). Retain that as a proposed adaptation, not the book's exact construction. |
| See distribution shape, concentrations and multiple peaks | Frequency polygon | Bin/interval selection remains to specify. |
| See observations together with distribution summaries | Strip plot with box-and-whisker overlay | Provide a method to exclude outliers. Definition, scope and reversibility of exclusion remain **open**; do not assume deleting records. |
| Compare distributions across groups | Box-and-whisker plots for multiple categories | Category selection and ordering must be valid. |
| Compare changing group distributions over time | Grouped box-and-whisker plots across years/periods | Few example: male/female groups within one dimension across years. Two groups illustrated; three to five is the user's **untested candidate**. |
| Locate how two groups' distributions differ across their ranges | Q-Q plot and percentile-difference plot | The supplied continuation now provides the source examples; see the detailed comparison flow below. Shared percentile positions, scale and calculation conventions are required. |

### Additional source pages: single-distribution investigation

Source: the latest photographs supplied before compaction, including visible pages 142–149 and the preceding page on centres and quantile plots. These add a purposeful within-section flow, not merely extra chart types.

1. Begin with the detailed distribution: individual values and overall shape in a quantile plot. Avoid starting with a summary that can hide important details.
2. Inspect position/centre, spread, concentrations, tails, gaps and extreme observations. This informs which summaries and intervals are appropriate.
3. Use a histogram or frequency polygon to inspect an interval-based overview. Retain access to the individual observations because binning loses detail.
4. Combine complementary views: quantile plots or strip plots alongside histograms/frequency polygons; use quartile reference guides for additional context.
5. For multiple distributions, compare within meaningful categories, normalising frequencies to percentages where group sizes differ. Later photographed material may extend this flow; do not treat the section as complete yet.

### Centres serve different purposes

- The mean describes a centre of equivalence: a common value that would preserve the total if every observation had that value. Extreme values can pull it toward a tail. It is useful when the analytical purpose concerns total contribution or financial impact.
- The median describes the middle-ranked observation/value and is resistant to extreme values. It is useful for describing a typical value in a skewed distribution.
- These pages therefore support purpose-dependent reference statistics, not a universal choice of mean or median. Both may reveal useful differences in the same distribution.

### Quantile plots: confirmed source details

- Sort the values lowest to highest and show each observation as a dot: rank horizontally, measured value vertically in the supplied examples.
- Mark the 25th, 50th and 75th percentiles, splitting the observations into four equally populated portions (ties and interpolation conventions still need implementation decisions).
- Each portion contains the same proportion of observations, but may span a very different value range. The plot reveals that difference without binning.
- Optional connecting lines are illustrated; they are not temporal trajectories. A distribution can have a shape very different in this view from its histogram/frequency-polygon shape because the axes represent different things.
- The detailed source view preserves exact extremes and gaps that an interval overview can conceal. Do not silently replace all observations with selected percentiles merely for convenience; the dense-data adaptation remains to evaluate.

### Histograms and interval selection

Purpose: provide a high-level distribution overview and compare how many observations fall within equal-width value intervals. The histogram is present in these source pages even though the earlier verbal list highlighted frequency polygons.

- Adjacent bars represent contiguous numeric intervals; bar height shows count or percentage. This differs from separated bars for categorical items.
- Binning aggregates observations and hides exact values, extremes and within-bin structure. Pairing it with a quantile plot can expose what the bins hide.
- Balance readable overall shape against excessive detail. The book discusses intervals generally wider than the smallest measurement increment and generally no more than roughly 30 intervals, but frames this as judgement depending on subject matter and data, not a universal optimal-bin formula.
- Prefer understandable interval boundaries where possible. Specify inclusion/exclusion at boundaries so records are neither lost nor counted twice.
- Provide an interactive way to vary interval width and inspect the effect. The exact initial heuristic is **open**.

### Frequency polygons and quartile context

- A frequency polygon connects frequencies at interval positions. It is an interval summary like a histogram, not a line connecting raw observations in time.
- It is useful for reading distribution shape and for comparing multiple distributions without overlapping filled histogram bars.
- The illustrated enhancement uses background shading to distinguish the middle 50% from outer portions. The precise endpoints of the lighter outer guide need verification against a clearer source before implementation; no eighth-quantile rule has been established. This is a separate context from the earlier categorical bar-chart IQR reference band.
- Quartile reference lines and background guides supply context without replacing the distribution. Exact default treatment should be tested in prototypes.

### Strip plots and complementary views

- A strip plot uses one quantitative axis and individual marks, preserving measured positions rather than encoding rank on a second axis.
- The source introduces distributing marks to reduce overlap; the continuation explaining the precise method is not yet supplied. Jitter/stacking implementation is therefore **open**.
- Strip plots can carry quartile reference lines and accompany frequency polygons or histograms, preserving individual observations alongside the summary.
- The earlier requested box-and-whisker overlay and outlier controls remain part of the catalogue, but are not fully specified by these particular pages.

### Comparing multiple distributions

- Categories organise meaningful groups of observations, such as patient ages by hospital or cases by doctor.
- Frequency polygons can share a view to compare shapes, but raw counts mix distribution shape with group size.
- When groups have different observation counts, plot percentage within each group and interval so each complete group distribution sums to 100%. This permits comparison of relative shapes despite different group sizes.
- This denominator is now explicit for these frequency views; it does not settle the separate percentage denominators in time-series notes.

### Additional implications for metadata and validation

Establish the observation unit and meaningful measure; distinguish group population size from percentage frequency; compute quartiles and any subsequently confirmed guides consistently; track bin edges, interval closure and normalisation denominators. Validate tied values, skew, sparse tails, small groups, exact extremes hidden by bins, and groups with equal shape but unequal sample sizes. The starting view must preserve enough detail to inform later summaries. These are implications for follow-up decisions, not an instruction to implement every possible guide simultaneously.

### Further source pages: comparing distributions in detail

Source: subsequent photographs of pages 150–161. These supply the previously deferred Q-Q example and extend the within-measures flow. Earlier references to awaiting that example are superseded; remaining choices concern implementation conventions and defaults.

#### Box plots: concise comparison, with explicit conventions

Purpose: compare several distributions economically using location, middle spread and tails. Box plots summarise away details; similar boxes need not imply identical distribution shapes.

- The box spans Q1 to Q3 (the middle 50%); the internal line is the median. Its width/height along the quantitative axis is the interquartile range (IQR).
- The source's first illustrated convention has whiskers reaching the observed minimum and maximum. This exposes the full range, including unusual values.
- The next convention displays outliers separately and takes whiskers to the most extreme retained observations within the chosen fences. The illustrated fences are Q1 minus 1.5 times IQR and Q3 plus 1.5 times IQR. Whiskers terminate at observed values, not necessarily at the fence coordinates.
- The source uses the word 'midrange' for the interquartile span in this discussion. Our metadata/calculation names should use IQR to avoid confusing it with the conventional statistical midrange, (minimum + maximum)/2.
- Separate outlier marks preserve observations; they are not deletion or automatic evidence of error. The user's earlier exclusion control is a separate behaviour still to specify.
- Grouped example: compare male/female salary distributions within pay grades. Group order affects readability: consistent placement can make the cross-grade trend and between-group gaps easier to follow. Preserve natural pay-grade order and consistent group identity.
- Box plots are especially useful when many distributions need compact comparison. Retain routes to detailed quantile or other shape views when the five-number summary conceals relevant features.

#### Multiple quantile plots: retain detail while making ranks comparable

Purpose: compare distributions more precisely than box summaries, including differences in shape that identical-looking boxes can conceal.

- Separate panels should use shared quantitative scales and consistently positioned ranks. Raw ranks of groups with different observation counts are not directly aligned.
- Normalise rank positions using p = (i - 0.5) / n for ascending rank i = 1,...,n, as described in the source. This spreads each group's observations over the same proportional horizontal span even when sample sizes differ.
- This is an observation plotting-position convention, not a complete percentile interpolation algorithm. It should not be confused with replacing every observation with a decile summary.
- In the illustrated comparison, box summaries appear similar while the detailed quantile plots reveal differences such as skew. The app should not treat equivalent medians/IQRs as proof that further comparison adds nothing.

#### Q-Q plots: compare matching positions across two distributions

Purpose: reveal where two distributions differ, and whether their difference changes across the range.

- Plot the value of one group at a selected percentile against the other group's value at that same percentile. The supplied example uses male scores on X and female scores on Y; these are corresponding distribution positions, not paired people.
- Use the same numeric range and physical scale for X and Y and an equality reference line y=x. The diagonal then represents equal values, and its above/below relationship is meaningful.
- Above the equality line means Y's quantile exceeds X's; below means the reverse. Crossing the line reveals a change in which distribution has the higher corresponding values.
- The example first uses minimum, deciles and maximum (labelled 1, 10, 20,...,90,100 in the book's convention), and then adds more tail detail (including 2–5 and 95–99) to reveal differences near the extremes. The example demonstrates selected shared quantiles, not a requirement to plot every raw observation.
- Additional displayed percentile positions can reveal behaviour that coarse deciles hide. Exact default positions and endpoint conventions remain to choose.
- Companion strip views of the same quantiles, with labels and connecting segments between corresponding positions, provide an alternate way to read the comparison.
- The source highlights usefulness for large distributions; the app still needs adequate support for every estimated tail quantile.

#### Percentile-difference / deviation plots

Purpose: make the magnitude and direction of distributional differences easier to read than in a Q-Q plot.

- X is shared percentile position and Y is the difference between the two groups' values at that position. In the score example the sign is female minus male; comparison order must be explicit.
- Use a horizontal zero reference. Positive values favour the first-named/minuend group; negative values favour the other. Optional colour reinforces sign; it is not required to identify the groups when the axis already expresses their difference.
- The source shows both shaded deviation regions and a simpler point view. Preserve them as presentation alternatives, not simultaneous mandatory defaults.
- The source's example extends to comparing differences between distributions of already-derived differences. Such a view needs compatible units and clearly defined derivations; it does not automatically follow from having four numeric fields.
- This is a quantile-distribution comparison, not a time-series rate-of-change or an individual paired-difference analysis.

#### Choosing a view by the question and required detail

- Frequency polygons communicate overall distribution shape well, though binning hides exact observations. Shared-axis overlays become difficult with many groups; the source discusses a few (roughly five or six), not an unrestricted overlay.
- Box plots make compact comparisons of centre and spread easier, especially across many groups, but hide shape details.
- Multiple quantile plots retain detailed shape and observations with consistent rank positions.
- Q-Q plots and percentile-difference plots focus on how two distributions differ at corresponding positions; the deviation view makes signed magnitudes easier to read.
- These views are complementary. This is a progression from detail to informed summaries and targeted comparisons, not a claim that one chart is universally best.

#### Percentile conventions and validation additions

The pages explicitly discuss competing definitions of percentiles, nearest-rank methods, and interpolation. We must choose, document and consistently apply calculation conventions. The book's treatment of the minimum as 'percentile 1' and the maximum as 'percentile 100' must not silently become a modern library's interpolation rule; agree endpoint labels separately.

Metadata/calculation requirements now include group membership and sample counts; a meaningful common measure and units; quartile/percentile estimator identity; rank plotting positions; shared comparison percentiles; binning and normalisation; box-whisker convention/fence multiplier; and explicit subtraction direction. These are derived facts or calculation settings as appropriate, not necessarily stored annotations on every source column.

Validation must cover unequal group sizes, ties, singleton/tiny groups, constant distributions with zero IQR, extreme observations, fence boundary points, small-sample tail estimates, crossing Q-Q curves, equal quantiles, and distributions with similar box summaries but different shapes. Check that percentage frequencies sum to 100% within each group, that increasing group size alone does not change its relative shape, and that swapping comparison groups has the expected reflection/sign change. No outlier rule should silently remove source observations.

## 3. Variation across space

Purpose: reveal meaningful geographic patterns. A geographic field alone does not justify a map; the user stresses maps' limited usefulness when spatial patterns are absent.

- Filled maps require geographic boundaries/polygons.
- Maps with circles varying in size and colour require point locations/coordinates and suitable encodings.
- **Candidate enhancement:** enrich recognised place fields using open-source geocoding tools and boundary datasets. Coverage, name ambiguity, geographic level and matching reliability need research and validation. Do not assume arbitrary place names can be resolved correctly.

## 4. Variation through time

| Investigation / purpose | Prepared view | Specified behaviour and status |
|---|---|---|
| Trends: did the measure rise, fall or remain flat across a span? | Actual series with n-period moving average | Single measure/single series; window and period selection remain to specify. Multiple series and percentage views are also noted. |
| Variability: how much do values fluctuate over time? | Actual values with low, mean and high reference lines | Single measure, sum, single series in notes. |
| Variability in distributions over time | Box-and-whisker plots with medians connected by a line | Single measure using average/median context in notes; exact data grain and aggregation need specification. |
| Relative behaviour of multiple series | Multiple time series with percentage views | Appears in both trend and variability notes. The denominator described as percentage of series total per period needs confirmation before implementation. |
| Covariation: how do two or more variables move together through time? | Multiple measures over a shared temporal dimension | Percentage/normalisation views noted; exact denominator must be explicit. |
| Relative change from a starting position | Line charts indexed to a starting value of 100 | Filed under rates of change in notes. **Open distinction:** indexed levels versus period-to-period growth rates. Sums/counts initially; applicability to averages/medians is **untested**. |
| Compare many series without unreadable overlapping lines | Horizon charts | Three bands, capped at a readable maximum/range with rounded thresholds in the notes. Also a **candidate** for trends, variability and covariation, with separate treatment of percentage-series scales. Series limit and scaling rules require tests. |
| Cycles: recurring structure across days, weeks, months, quarters, etc. | Interactive cycle plots | Choose time grouping, arrangement and starting/baseline position; precise controls need the source example at build time. |
| Cycles too dense for readable cycle plots | Heatmaps | Examples include day-of-month by month, hour-of-day and minute-of-hour. Readability cutoff and handling unequal month lengths remain **open**. |

### Shared time behaviours

- Toggle temporal aggregation from the finest supported grain to coarser levels.
- Do not manufacture continuity: irregular observations may need unconnected dots. Distinguish zero activity from no observation/data collected; gaps cannot automatically become zeros.
- Link observations to an appropriate date scaffold where needed; do not mistake generated dates for observed records.
- Add higher-level calendar reference lines: for monthly views, quarter boundaries; for daily views, month boundaries, etc.
- Distinguish weekdays and weekends in daily views using shaded bands.
- Investigate chart proportions / banking to 45 degrees as noted, rather than assuming a universal fixed ratio.
- Capture currency identity and investigate inflation-adjusted comparisons. Data/API selection remains **open**.
- Capture possible lead/lag relationships; calculate offsets and align series on separate axes as proposed. Offset estimation and interpretation remain **open**.
- For two-period categorical comparisons, initial endpoints could be dataset start/end at a grain that is visible and sufficiently complete. This is a proposal, not a settled completeness rule.

### Additional time source pages and intended automation

Source: supplied photographs of pages 186–201 plus the user's accompanying note. These extend the temporal investigation with concrete behaviours and automation opportunities.

#### Cycles: distinguish average seasonality from changes within it

1. A chronological daily line can suggest a recurring weekly pattern but make that pattern hard to read.
2. Group by weekday and show the average for each day to expose the average weekly shape.
3. Use a cycle plot to retain both: separate weekday groups, each with a horizontal average reference and a within-group line showing successive observed occurrences in temporal order. The example reveals that some weekdays rise over the observation period while others fall despite the same average-cycle summary.

This clarifies what a cycle plot adds: it is not just a line of weekday averages. The same principle can apply to other recurring intervals where the data supports them. Correct group order, within-group chronology and coverage are prerequisites.

#### Irregular observation times

- A line between occasional measurements can suggest a smooth evolution that the data does not establish. The example is tank-level readings, where unobserved rises/falls between visits are unknown.
- Plot observations at their real times as separate dots when continuity is unsupported. Do not interpolate, forward-fill or fabricate zeros simply to make a line available.
- This is an observation-process question, not merely a test for unequal date spacing: not every gap in a timestamp column has the same meaning.

#### Dense time data: heatmaps and horizon charts

- A heatmap matrix can show fine temporal structure such as hour-of-day by date, using intensity for a measure. It is suitable where the time-series is too dense for readable lines; it avoids an unreadable mass of overlapping series.
- A horizon chart begins with a filled series around a meaningful baseline. Positive and negative deviations have distinct hues; magnitude intervals receive progressively stronger colour.
- Reflect the negative region into the positive vertical space while retaining the sign colour, then fold/overlay magnitude bands into the same vertical extent. Colour retains magnitude/sign information while the row becomes much shorter.
- The source example uses percentage deviations from an initial price and three 10-percentage-point bands. These are illustrative, not universal band counts, baselines or thresholds.
- Compact rows allow comparison of many aligned series. They require practice and explicit legends; do not assume compression alone guarantees readability or numerical comparability.
- The source shows a shared scale for its example; rules for series with different ranges and clipping/overflow remain to specify. Preserve sign, baseline, thresholds and scales as part of the view definition.

#### Changing distributions through time

- Box plots per period show changes in median, quartiles and spread rather than only changes in a single total or average.
- Optionally connect medians with a line to make the central trend easier to follow. The source also mentions connecting minima, Q1, Q3 or maxima if clutter is avoided; these are options, not mandatory overlays.
- Preserve access to the distribution: a rising median and changing variability answer different questions.

#### Aggregation and calendar context

- Quickly switch between supported grains (for example year, quarter, month, week and day). Different grains reveal different stories; no single grain is universally most accurate or useful.
- Coarse views can hide weekly cycles, calendar effects and local changes. Fine views can obscure the overall trend. Retain the ability to move between them.
- Group related intervals visually: quarter boundaries on monthly views and weekday/weekend distinctions on daily views are supplied examples.
- The user's additional requirement is to automate deriving standard calendar attributes and enriching dates with public holidays and other relevant calendar context using existing libraries/data sources. Use these attributes to support investigating related patterns.
- Deriving weekday/month is different from establishing holiday calendars: holiday meaning depends on jurisdiction, subdivisions, observed-versus-actual dates and potentially business-specific calendars. Time zones and fiscal calendars may also matter. These are metadata/research requirements, not reasons to require manual date construction.
- Library selection remains open. Calendar enrichment can expose associations; do not describe a coincident holiday/trend as a demonstrated cause.

#### Aspect ratio and slope perception

- The supplied examples show identical values at different aspect ratios. A tall narrow graph can exaggerate apparent fluctuation, while a very flat graph can conceal it.
- Investigate banking to approximately 45 degrees for useful pattern perception; a fixed 1:1 ratio is not universally correct for time-series charts.
- The source contrasts this with Tufte's preference for wider time-series displays and notes that an optimal aspect ratio may depend on which patterns are being inspected. Automated aspect selection and an optional adjustment are candidate capabilities, not a settled numeric default.

#### Lead/lag alignment

- Related measures may respond at different times; a calendar-aligned overlay can obscure their similarity.
- The supplied example shifts sales relative to newspaper advertising to examine a delayed response. Shift by an explicit offset while preserving each observation's original time.
- Align and compare without implying that a visually matching lag establishes causation. Automated lag estimation is an intended opportunity to investigate, not a confirmed estimator or permission to search unlimited offsets until a pattern appears.
- Show the offset and transformed time axis clearly. Missing periods, overlap after shifting and calendar-versus-row shifts need validation.

#### Multiple measures and scales

- Different units and magnitudes can make a single overlaid chart misleading or unreadable.
- Use stacked aligned line charts with a shared time axis and separate measure scales to compare patterns of change. Equal currency units still do not guarantee useful common scales if magnitudes differ greatly.
- Comparisons of absolute magnitudes require compatible units and scales; comparisons of pattern across independent scales must be presented as such. Avoid confusing independently scaled similarity with equal numerical change.

#### Inflation-adjusted monetary comparisons

- The user's intent is to automate obtaining and applying appropriate inflation context through established libraries and data sources.
- Nominal prices or financial amounts across years can produce a different pattern from constant-price values. The supplied oil-price example changes substantially after inflation adjustment.
- Capture currency, applicable geography/index, observation dates, price basis, reference/base period and adjustment provenance. Select an appropriate index for the intended comparison; a currency code alone does not identify it.
- Preserve nominal values and clearly identify adjusted derived values. Inflation adjustment is distinct from exchange-rate conversion and from rebasing a series to 100.
- Exact providers, index selection, publication frequency, coverage and matching rules remain to research. Do not promise universal adjustment for every monetary column without establishing those semantics.

#### Additional temporal metadata and validation traceability

Calendar enrichment and the new views need an observation-process description, time zone/calendar context where relevant, recurring groups and their order, within-group temporal order, supported aggregation per measure, coverage and partial-period status, holiday jurisdiction/source, and currency/index/base-period provenance. Horizon views need baseline/sign/bands; shifted views need offset and original timestamps; stacked views need explicit scales and units.

Validate irregular readings against regular event records, observed zero versus missing observations, partial weeks/months, leap days, daylight-saving transitions where timestamps require them, holiday jurisdiction mismatches, weekday averages hiding within-cycle trends, horizon band boundaries and signs, lag overlap and missing dates, independent-scale interpretation, and nominal-versus-adjusted values. Use existing libraries for these functions where suitable; test their applicability and results on the analyst dataset corpus.

## 5. Relationships between quantitative variables

Purpose: examine direction, strength and shape, starting with meaningful individual observations rather than relying only on summary correlations. Linear/nonlinear relationship analysis and correlation terminology should not be conflated.

### Scatterplots and fitted relationships

- Begin at the most granular meaningful level (potentially an entity ID), because aggregation can hide patterns. Correct observation grain and independence need establishing.
- Linear fit: straight line showing slope/intercept. A fitted line is not itself proof of relationship strength.
- Nonlinear fit: smooth curve; notes propose a locally weighted / Tukey-style smoother and a user-adjustable smoothing setting. Exact method is **open**.
- Use colour for distinguishing observations/groups, marker shape for categories, and small multiples when group counts are too high (roughly more than five appears in the notes; **test** this).
- Notes specify a 1:1 aspect ratio and axes just beyond observed low/high values. Exact interpretation and compatibility with different units need testing.
- Handle overplotting using smaller marks, transparent marks (the default proposed), aggregation to a coarser level, and small multiples. Hollow marks appear crossed out and are not a confirmed default.
- Inspect shape, gaps and outliers. Distinguish marginal outliers from points unusual in the joint relationship; do not automatically treat either as erroneous.
- Compare fits with and without influential observations; preserve context and distinguish exclusion from source-data removal.
- Examine linear, logarithmic, exponential, S-shaped, polynomial and reciprocal forms as exploratory possibilities. Log/square-root transformations are candidates for clearer relationships; their domains and interpretation must be checked. Do not automatically fit whichever curve scores highest.
- Further sources named in notes: Tukey's Exploratory Data Analysis and Cleveland's The Elements of Graphing Data.

### Table lens: scanning multiple quantitative variables

Purpose: find potential relationships across many variables, then examine them more precisely with scatterplots.

- Each row is the same item/entity across all columns; quantitative columns contain horizontal bars.
- Each column has its own scale: compare patterns across aligned rows, not absolute bar lengths across different measures.
- Sort by one column and move every row together. Similar or opposite patterns in other columns reveal possible relationships.
- Permit sorting by different variables and dense displays. Preserve natural ordinal order where appropriate rather than blindly ranking every dimension.
- This is broad relationship scanning, not a substitute for precise pairwise inspection or statistical validation.

## 6. Relationships between categorical variables

Purpose: examine measures across combinations of dimensions, seeing patterns concealed by overall summaries. These examples use quantitative values organised by categorical combinations; they are not limited to a single categorical association coefficient.

- Small multiples of horizontal bars: compare product types within regions, or analogous dimension combinations.
- Aligned views of several measures for those same combinations, such as revenue and profit.
- Scatterplot matrices/small multiples split by categories: examine revenue versus profit within each product-type by region combination.
- Keep group identity, calculation and axis comparability clear; sparse combinations and layout limits require later rules.

## 7. Relationships among multiple perspectives and variables

Purpose: compare whole profiles of entities/items across several categorical and quantitative attributes; find similarities, differences and shared characteristics beyond pairwise views.

- Parallel coordinates: one axis per variable with its own scale; each line connects one item's attributes. Colour distinguishes groups.
- Begin with the profiles together. Brush a subset, such as high-profit items, while retaining surrounding profiles as context. Examine whether the subset shares patterns on other axes.
- Filter to a subset, such as one region, to investigate that context in more detail. Filtering and brushing are distinct operations and both should be readily available.
- Book example profile fields include product category, region, years on market, annualised revenue, marketing expense and average profit percentage.
- **Candidates:** search for particular multivariate profiles and cluster items by similarity. The user explicitly mentions k-means and other grouping methods. Representation, categorical treatment, scaling and cluster validity remain to investigate; no method chosen.

## Metadata and validation traceability

The following are implications of the catalogue, not a finished schema or accepted implementation policy.

| Catalogue requirement | Metadata / facts to establish | Examples for validation |
|---|---|---|
| Ranking, shares, comparisons and concentration | Entity/row grain, valid aggregation, unit compatibility, denominator, group overlap, signs, hierarchy, cardinality and ordinal order | Overlapping distinct customers; orders spanning categories; negative profit; mixed units; standalone eligible dimensions |
| Distribution and quantile views | Meaningful numeric measure, granularity, group identity, quantile/bin/outlier conventions and sample support | Repeated aggregate values; sparse groups; heavy tails; dense ranks; Q-Q comparison quantiles |
| Spatial views | Geographic meaning/level, reliable point/boundary matching, units/denominators and appropriate spatial purpose | Ambiguous place names; unmatched locations; geographic fields with no useful spatial comparison |
| Time views | Time meaning, grain/calendar, coverage, zeros versus gaps, series identity, units, valid time aggregation and normalisation | Missing periods; partial endpoints; stock versus flow; changing membership; currency and inflation; irregular timestamps |
| Quantitative relationships and table lens | Valid pairing/grain, transformations, units, group fields, comparable scales and density | Identifiers mistaken for quantities; aggregation masking patterns; nonlinear structure; marginal versus joint outliers; row alignment after sorting |
| Categorical combinations | Dimension identities, hierarchy/overlap, counts or meaningful measures, sparse combinations and layout size | Empty combinations; overlapping membership; misleading totals; consistent scales |
| Multivariate profiles and grouping | Entity identity, selected variables, semantic roles, independent scales and model representation | Categorical codes treated as continuous distances; unstable clusters; brushing versus filtering semantics |
| All views | Applicable template, field bindings, calculation, controls, provenance and source-versus-derived distinction | Correct arithmetic and meaning as well as rendering; held-out datasets retain framework coverage even without strong statistical signals |

Follow-up decisions must work from this catalogue. Research recommendations are inputs to those decisions and must not silently replace specified purposes or promote candidates to settled defaults.
