# First Look

An analyst data-sensemaking investigation grounded in Stephen Few's *Now You See It*.

**Fresh conversation: read [docs/CHECKPOINT.md](docs/CHECKPOINT.md) first.** It records current decisions, evidence, limits and the next step.

- [Product conception](docs/product-conception.md)
- [Complete investigation framework](docs/investigation-framework.md)
- [Dataset properties and generated operations](docs/dataset-capabilities.md)
- [Latest investigation-inventory results](docs/research/investigation-inventory-report.md)
- [Wayfinder map](https://github.com/kieranadair/first-look2/issues/1)

**Publication status:** saved to GitHub after explicit user approval of public publication. The source-rights notes below remain applicable.

Read the [First Look specification](https://github.com/kieranadair/first-look2/issues/9) for the agreed behaviour and acceptance examples. The [UI demo and rule exercises](prototypes/) are exploratory references.

Sample source attribution, pinned revisions, hashes and usage-rights limitations are preserved in [the corpus report](docs/research/sample-dataset-corpus.md) and [manifest](data/samples/manifest.json). No blanket licence for third-party datasets is asserted.

## Run First Look

Use Python 3.12 from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
./check.sh
streamlit run app.py
```

Open a UTF-8 CSV or the first sheet of an XLSX workbook with a header row.
Try [Superstore Orders](data/samples/flat/tableau_superstore__orders.csv).
The first section counts source rows for each inferred category. Ties keep
source order. Long lists have a slider. Empty cells form a separate group.

## Review the interpretation

Add any context before opening the table. Uploading starts analysis. You
can change the description later and choose **Analyse with new context**.
Use **Review metadata** to inspect the eight property families and correct
interpretations. The charts update on submission. Corrections last for this
upload in this session. Measured facts remain visible as evidence.

Python checks source tokens, counts, distributions, dates, memberships and
candidate hierarchies. Skrub estimates associations. A measured dependency
alone cannot establish a business hierarchy. Unknowns stay open.
For each date and series, absence refers to a missing record. Choose
`zero_activity` for no activity or `null` for an unobserved value.

### Optional model assistance

Set `OPENAI_API_KEY` in the Streamlit process environment to enable the
sidebar option. Select it before uploading or apply the new context later.
The app sends the filename, description, field names, field summaries
(including orders and category lists of up to 30 values), scopes and unresolved questions to OpenAI.
Check that these may be shared. The raw table stays local. Responses
are proposals. Invalid choices and unsupported category orders are ignored.
The default model is `gpt-4.1-mini`. Override it with `FIRST_LOOK_MODEL`.
Without a key, or if the request fails, local analysis still runs.

## Compare categories

Choose up to four calculations together for each category. Every supported
calculation is available in the selector. The first sets descending order
unless the category has a natural order. Each panel has its own scale.
The line shows the median and the band spans the 25th to 75th percentiles
of defined group results. The slider moves all panels together.

Expand **Values, denominators and eligibility** for the source fields,
observation grain, units, exact counts, denominators and reasons for
withheld calculations. Without a category, inspect whole-table values.

In **Review metadata**, name entities on identifier fields. Under **Values
and operations**, set mean and addition permissions for the field or
override them for a grouping. Addition across dates needs time permission.
For a supplied rate, enter known **Ratio components** as `Cost / Hours`
using exact column names. Both components must support totals. The ratio
uses rows with both values. A zero denominator leaves the result undefined.

## Move through the investigation

Use the sidebar to move between Few’s seven sections. Each section offers
investigations supported by the reviewed upload. Metadata review remains
available on every page.

Expand a chart for more room. On crowded comparisons, choose **Show only**
to inspect particular groups or use **First visible item** to move through
the list. These controls affect the aligned panels together. The median and
quartiles still describe all groups. Clear the selection to see all groups.
Sections remember their scroll positions, and charts remember their local
choices for this upload during the visit.

The normal `./check.sh` command includes navigation and correction tests.
For the separate functional browser and timing check, start the app on
port 8501, then run `python tests/scroll_check.py` from an environment with
Playwright and Chromium installed. Set `CHROMIUM` to a local executable
path to use a system browser. The check exercises all seven populated
sections, return navigation and profile brushing using synthetic data.
See the [integration verification](docs/integration-verification.md) for results.

## Inspect contributions and concentration

In **Variation within categories**, choose **Contributions and concentration**.
Select a category or an entity key and a count or additive total. Each share
uses the original whole for that calculation. Groups must partition that
whole and have defined, nonnegative values. For example, Superstore orders
partition by Region but overlap by Category. Signed rankings remain under
**Comparisons** for categories and **Entity rankings** for identified items.

Set the child field’s **Parent** in **Categories and hierarchies** during
metadata review. Expand an item to see its children alongside the parent
bars. Only children that reconcile to their parent without overlap or
negative contributions can be expanded. The whole never changes on drill.

**Treemap** is available for supported hierarchies or more than 16 items.
Use **Colour by** to show a second supported calculation, such as signed
profit on a treemap sized by a nonnegative contribution.
**Pareto** ranks contributions from largest to smallest, with ties in label
order. Bars show individual percentages and the line shows the cumulative
percentage of the same whole. Zero contributions stay in the ranking.

## Explore individual distributions

Open **Variation within measures** with a prepared table such as
[Mortgage Rates](data/samples/flat/wow_mortgage_rates__mortgage_rates.csv).
Each numeric measurement with finite observations gets its own views.
No grouping or permission to add the values is required. If an order
total repeats on every line, set **Repeated aggregate** to **yes** for
that field in metadata review to exclude it from row-level distributions.
Equal values alone do not imply a repeated aggregate.

- The quantile plot orders values from lowest to highest, keeping tied rows
  in source order. Quartiles use linear interpolation between ordered values.
- The histogram and frequency polygon use identical equal-width intervals.
  Each includes its lower edge and only the last includes its upper edge.
  Switch summaries or change the interval count without changing the sample.
  The starting count uses Sturges’ rule, bounded by 30, the sample size and
  the observed spacing. Constant values have no interval summary.
- The strip offsets points vertically without changing their measured values.
  With four or more observations and positive interquartile range, the
  optional box shows the quartiles. Its whiskers reach observed values
  within 1.5 IQR of the box. Hiding outside points affects only this strip.
- **Inspect ranks and intervals** shows one-based source data row numbers,
  ranks, measured values and interval counts.

### Compare groups

Choose a category under **Compare by** on a measurement. Groups contain
finite source values with a known category. **Detailed quantiles** show
each observation at the proportional rank (rank − 0.5) / group size.
**Frequency polygons** use common intervals and divide each count by the
number of observations in its group. **Grouped boxes** use the same
quartile and whisker convention as individual distributions.

Choose **Matching percentiles** and select any two groups with at least
two observations each and a finite combined range. The Q–Q plot, difference plot and companion strips
share linear percentile estimates. P0 and P100 are the observed minimum
and maximum. Differences are second group minus first. Select **Whole
table** to return to the individual distribution.

## Explore geographic variation

Open **Variation across space** and use **Review metadata → Space** to
confirm the geography for the table.

- **Filled areas** use the bundled Natural Earth country boundaries.
  Set **Place context** to `ISO 3166-1 alpha-3` for a country-code field.
  Select an identified rate, ratio, percentage or average with one
  value per matched country at a common period, or an approved grouped calculation such as
  a mean or per-entity ratio. Unmatched codes are listed in **Inspect
  countries**. Countries without a value remain grey.
- **Point maps** use numeric latitude and longitude in degrees.
  Confirm **CRS** for the coordinate pair as `EPSG:4326` (WGS 84).
  Select a measurement for colour. Confirmed nonnegative amounts,
  flows, balances and stocks also use proportional circle
  area. Coincident points stay at their supplied coordinates. Use
  **Inspect mapped rows** to see their separate values.

The maps work offline and use the [bundled boundary coverage](data/boundaries/README.md).

## Explore time series

Open **Variation through time**, choose a date field and measure, and
optionally select an item from a reviewed category or identified entity.
Use **Review metadata → Time** to establish the date role, expected
cadence and observation process. The calendar defaults to Gregorian.
Unknown or irregular cadence leaves dated readings as unconnected dots.
A single-date table has no trend.

Event and flow counts can be grouped into periods. Totals require
approved additivity where observations are combined. Snapshot balances
and rates stay at their supported grain. **Period** offers coarser
choices for counts and time-additive totals. Coarser periods with
unknown constituent periods stay incomplete.

In **Inspect period coverage**, **Observed** includes recorded zeros.
**Explicit null** means a row exists without a valid value. **Absent**
means there was no row for that item in the period. **Absent from table**
means no item had a dated row in that period. Only a count or
supported total can show an absent period as **Zero activity**, when the
reviewed **Absence** property permits it. In metadata review, **Apply
absence to** can override that rule for a specific item. The date range
comes from the table's observed dates. Generated periods are labels for coverage.

Hourly period lines use a UTC or unzoned recorded clock. Other zoned
hourly readings stay as dots. A date field that mixes month labels with
exact dates, or date-only values with timestamps, needs consistent source
precision before it can be used here.

Use **Moving average** to choose a trailing window of complete periods.
Missing values break the window. A zero established by the absence rule
is a usable period value. **Show low, mean and high** uses all usable
values at the selected grain. Zooming keeps that reference span.

**Distributions by period** uses the valid source measurements within
each period. Under **Variation within measures**, turn on **Compare
distributions across periods** to align group panels on the same
periods and value scale. Boxes use inclusive quartiles and observed
whiskers within 1.5 IQR. Periods with fewer than four measurements
show their available points. The median line breaks where a period
has fewer than four valid values or covers a partial reporting period.
**Inspect period samples** shows the observation counts. For longer
comparisons, **Periods shown** changes the date range across all panels.

### Explore cycles and dense periods

Under **Variation through time**, select a measure or row count and turn
on **Explore cycles and dense periods**. **Pattern period** lists the
supported grains, including hourly periods when the recorded clock and
metadata support them.

- **Recurring cycle** shows the mean at each repeated calendar position
  and the date-ordered values behind it. **Start cycle at** changes the
  order of both views. Every usable period contributes equally. Known
  zeros count, and a missing period breaks its group’s progression.
- **Calendar heatmap** lays out hours by date or days by month. Gray
  cells are missing. White cells are outside the observed span or
  calendar. The color scale stays fixed when changing the displayed
  range.
- **Horizon chart** folds departures from the series mean into three
  equal-width bands. Teal shows values above the mean, and terracotta
  shows values below it. Each column is one period, and the full
  series sets the band widths. Dense
  aligned series can also use horizon charts under **Compare multiple
  time series**.

Hourly heatmaps use the recorded clock for unzoned timestamps and UTC
for zoned timestamps. Recorded dates without times support daily
views. The first and last observed periods may have partial exposure.
Dense views need usable values in at least a quarter of the period span,
with at least 14 observed values for a heatmap or 24 for a horizon chart.

### Compare multiple time series

Under **Variation through time**, turn on **Compare multiple time
series** and select measures or items. The panels share one time axis
and zoom, with independent value scales. A shared value scale is
available for compatible units and quantities.

- **Index to 100** uses a named common date where each selected series
  has a positive baseline value and a meaningful zero. Each series is
  expressed relative to its own value on that date.
- **Share of period whole** uses the full eligible whole in each period.
  The selected items determine which lines are visible.
- **Lead or lag** aligns period starts and shifts one series by up to
  12 calendar periods when at least three usable pairs remain. Hover
  to see the original date.
- **Constant prices** uses a reviewed nominal monetary measure, an
  applicable price-index column, its source and geography, and a named
  price reference period. Set these in metadata review. The adjustment
  uses the source index at the selected native cadence. Missing or conflicting
  prices leave a gap in the adjusted line. The nominal line stays
  available.

### Compare category changes over time

Under **Variation within categories**, choose **Compare changes over
time**, then select a reviewed date, item field and measure. The selected
start and end periods are shared by every item. An item with only one
usable endpoint keeps its dot. A missing interior period breaks the
trajectory without breaking a supported endpoint comparison.
Recorded snapshots taken on different dates within an endpoint period
appear as dots. The trajectory keeps their recorded dates.

Available measures include period row and distinct-entity counts,
reviewed numeric values and approved observation means. Means use
the valid observations in each native period.

For **Share of period whole**, each period uses all of its dated
contributors. A distinct count supports shares when each entity
belongs to a single item in that period. Filtering visible items leaves
the wholes intact.
An unsupported share can interrupt a trajectory even when both endpoint
shares are available. Switch to **Actual values** to see the underlying
series and use **Inspect coverage and period wholes** for the reasons.

## Explore quantitative relationships

Under **Quantitative relationships**, select two measurements. Each dot
uses an observation with both values present. The caption gives the
paired count and the observation grain. For measurements recorded per
entity, set **Measurement key** to the same reviewed identifier column
for both fields. Consistent values collapse to one point per entity.
The **Point grain** control also offers supported entity calculations,
such as total sales and distinct order count by customer. Each plotted
entity has complete inputs for both calculations.

Use **Group panels by** to compare category patterns on common axes.
Long group lists are displayed eight panels at a time.
The scatterplot uses smaller, more transparent marks for dense or
overlapping points. **Inspect original paired values** shows the full
paired data, including values displayed on transformed axes.

Log10 requires positive values, and square root requires nonnegative
values. Least squares and the local linear smooth use the paired values
on the displayed scales. The smooth uses tricube weights, with a span
expressed as a percentage of distinct horizontal values. To compare
influence, select observations ranked by Cook’s distance for omission
from the second fit. Their points remain visible.

## Compare categorical combinations

Under **Categorical relationships**, choose a category for the bars and
a separate dimension for the panels. Add another category under
**Context dimension** to split the panels further. **Show context
levels** changes which panels and scatterplots are visible in this
section. The full comparison sets the scales.

Select **Aligned measures** to compare supported calculations against
the same category order. Each measure has its own scale, shared across
its panels. **Inspect combinations and calculations** shows the units,
populations, input counts, and applicable denominators. It distinguishes
absent cells, cells outside a reviewed hierarchy, and observed cells
with missing calculation values.

Turn on **Facet quantitative relationships** to compare paired measures
for each crossed group. The facets use common x and y scales and show
the paired sample size. Long sets of panels are paged.

## Explore multivariable profiles

In **Quantitative relationships**, open **Show table lens** to compare
two or more quantitative columns at one grain. Sorting moves every
profile together across columns. Each column keeps its own scale. Use
**Compact rows** to scan more profiles or **Inspect table lens values**
to read exact displayed values.

**Multiple perspectives and variables** shows parallel coordinates.
Choose source rows or a reviewed entity key, then select numeric or
categorical axes. Entity categories need one observed value per entity.
Coordinate fields and generated row indexes do not count as measurements.
Lines use profiles with usable values on every selected axis. Categorical
axes use reviewed order when available and otherwise use label order.
Use **Color profiles by** to distinguish groups with a short list of levels.

Drag along an axis to brush a range. Highlighted lines stand out while
peers stay visible. **Filter profiles** removes lines from this view while
keeping the original axis ranges. Numeric filter bounds follow observed
values. Use **Clear brush** for the highlights
and **All profiles** for the filter.
