# Investigation integration verification

The acceptance boundary starts with a prepared upload and its editable metadata and ends with the charts, calculations, controls and withholding reasons the analyst can reach. The examples come from [spec #9](https://github.com/kieranadair/first-look2/issues/9). This verification implements [ticket #26](https://github.com/kieranadair/first-look2/issues/26).

| Example | Behaviour checked |
| --- | --- |
| Superstore Orders | Distinct order counts work by Category and Region. Category overlap withholds order shares. Region partitions 5,009 orders. Furniture drill keeps all parent categories and uses the original 9,994-row whole for Chairs. |
| Hospital ER | Recorded clock precision enables the hourly count heatmap. Changing the reviewed absence meaning makes an unobserved hour zero and preserves the outside-span state. |
| Call Center | Requesting hourly periods for date-only timestamps explains the precision limit. Daily periods retain all 32,941 records. |
| Mortgage Rates | A rate has detailed observations and a frequency polygon without a category. Reviewing it as a rate withholds its total and gives the reason. |
| Bike Sharing | Mixed profiles work with one quantitative attribute. The table lens is withheld, and geography asks for the coordinate reference system. |
| Supply Chain | The single observed date remains inspectable. The app withholds trends and smoothing while retaining categorical row counts and valid measurement counts. |
| Financials | The app explains an unresolved time process, then offers period calculations and smoothing when Sales is reviewed as an additive flow. A reviewed Assets balance retains its recorded measurements with aggregation withheld. This upload supplies optional row and unit context. |

The application suite covers uploads with and without context, role correction with unaffected views retained, and complete, gapped and one-sided item series with their period wholes. It also covers local filters with stable references and eligible observations surviving unavailable overlays. The comparison selector exposes the same eligible calculations as the detailed calculation table, including choices outside the defaults. The browser check exercises an expanded comparison, return scroll position, and native profile brushing and clearing.

## Catalogue audit

| Few section | Supported investigation and access path |
| --- | --- |
| Variation within categories | **C01–C02** ordered, share and aligned comparison bars under Comparisons or Contributions and concentration. **C03–C04** treemap with independent quantitative colour and Pareto within Contributions and concentration. **C05–C06** common-endpoint slopes and accompanying trajectories under Compare changes over time. |
| Variation within measures | **D01–D04** detailed quantiles, histogram, frequency polygon, and strip with box overlay in each measurement’s section. **D05, D07** aligned boxes and quantile panels via Compare by. **D06** via Compare distributions across periods. **D08–D10** Q–Q, percentile differences and matching strips via the eligible group-pair selectors. |
| Variation across space | **G01–G02** filled country areas and point/circle maps with reviewed geography and measurement eligibility. The map selectors keep locations and eligible encodings available. |
| Variation through time | **T01–T04, T13** chronological lines, moving average, low/mean/high references, period distributions with connected medians, and irregular dots. **T05–T07, T14–T16** period shares, covariation, baseline indexing, calendar shifts, aligned panels and constant-price comparisons via Compare multiple time series. **T09–T12** horizon rows, recurring-position means, cycle plots and calendar heatmaps via Explore cycles and dense periods. |
| Quantitative relationships | **R01–R05** granular scatter, linear fit and influence, local smooth, supported transforms, overlap handling and group panels. **R06** table lens via Show table lens when supported. |
| Categorical relationships | **X01–X03** small-multiple crossed bars, aligned measures and quantitative facets, with a reviewed context dimension available as panels or a local filter. |
| Multiple perspectives and variables | **M01–M03** parallel coordinates, contextual axis brushing and local profile filtering. |

The audit uses the [48-variant catalogue](research/chart-build-criteria.json). T08 period-to-period rates of change, M04 profile search and M05 clustering remain candidates. C04 uses the shipped Pareto view. T12 uses reviewed day or hour periods. T16 uses a reviewed index supplied in the upload. External index acquisition is open.

The audit followed the option lists, drill paths and paged panels that expose eligible bindings. Alignment limits how many comparisons can be displayed together. Automated checks exercise representative bindings and inspect complete option lists where the app exposes them. They cover the seven samples and the shared rules used to generate other bindings. The product owner evaluates usefulness.

## Functional browser results

The headless Chromium run used a 960-row, eight-column synthetic table. The first upload took 24.59 seconds to produce a chart. The table shows time from switching sections to seeing its controls and a chart.

| Section | Seconds |
| --- | ---: |
| Variation within categories | 5.87 |
| Variation within measures | 7.33 |
| Variation across space | 11.38 |
| Variation through time | 2.69 |
| Quantitative relationships | 5.76 |
| Categorical relationships | 4.26 |
| Multiple perspectives and variables | 3.00 |

The separate 1,000-row navigation case took 3.43 seconds to expand a chart and 2.50 seconds to return to the expanded chart at the saved 640-pixel offset. In the profiles section, dragging a parallel axis highlighted part of the population. Returning to the section preserved the highlighted count, and clearing the brush removed it.

These are individual Cloud observations collected while the app test suite was running. The spatial section had the longest measured switch. See the [browser check instructions](../README.md#move-through-the-investigation) to reproduce the timings.
