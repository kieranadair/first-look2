# First Look product decisions

First Look helps an analyst get the lay of the land in an unfamiliar prepared table before they build reports or answer specific questions. Stephen Few’s investigation sequence defines the experience. The [specification](https://github.com/kieranadair/first-look2/issues/9) records the agreed scope and acceptance examples. The [decision map](https://github.com/kieranadair/first-look2/issues/1) records the rationale.

## Working decisions

- Work with one prepared, manageable CSV or Excel table. Source preparation, cleaning, joins, connectors, and recurring reporting belong upstream or downstream of this investigation. A quirk in one input warrants a new rule when it exposes a reusable analytical distinction.
- Check the agreed behaviour and relevant decision before asking a product question. Apply routine defaults independently. Reopen a decision when new evidence materially changes scope, analytical meaning, or architecture. Explain the consequence and recommend a course.
- Establish the applicable [metadata](classification-contract.md) automatically and let the analyst review and correct it. Optional upload context helps interpret the data. Capture zero versus unknown once as a meaning of absence and apply it across time series and slopes.
- Derive meaningful calculations from [dataset properties](dataset-capabilities.md). Expose every supported binding in the [investigation framework](investigation-framework.md). Grouping, selectors, and drill-down help analysts reach and scan the full set. Statistical evidence can guide defaults, groupings, and presentation.
- Use one scrollable page per investigation, with a persistent sidebar and ordinary navigation. Keep expanded charts, scroll position, and local choices during the visit. Brushing highlights in context. Filters affect their chart and linked companions. Contribution drill-down keeps the original whole for parent and child shares.
- Assess analytical behaviour using representative examples. Use a focused experiment when a chart, interaction, or performance question needs evidence. The owner assesses usefulness separately. See the [verification guide](coding-guide.md#chart-and-metadata-changes).

## Approved stack

Use Python for metadata and analytical rules, Streamlit for the interface, and Apache ECharts through `streamlit-echarts` for charts. Check behaviour on a populated laptop or desktop view when a change depends on browser interaction. React with TypeScript is the fallback if material limitations emerge. [Stack decision](https://github.com/kieranadair/first-look2/issues/6#issuecomment-7946623224)
