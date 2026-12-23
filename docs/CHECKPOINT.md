# Resume checkpoint — First Look

## Start here

**Multivariable profiles implemented.** [#25](https://github.com/kieranadair/first-look2/issues/25) adds R06 and M01–M03 in [spec #9](https://github.com/kieranadair/first-look2/issues/9). Continue with [#26 — Verify the complete investigation experience](https://github.com/kieranadair/first-look2/issues/26). Profile search and clustering remain candidates.

See profiles.py and profile_charts.py. Table lenses align at least two quantitative columns by identity and preserve independent scales when sorting. Parallel coordinates support mixed attributes at a reviewed row or entity grain. Entity categories must be scalar. Brushing retains peers, and local filters retain the original axis ranges. Missing values exclude lines from the selected complete-profile population. Bike Sharing supports mixed profiles with a single meaningful numeric measurement. See the [profile controls](../README.md#explore-multivariable-profiles).

See crossings.py and crossing_charts.py for crossed bar panels, aligned measures and faceted quantitative pairs. The grouped calculations use the same row and time operation rules as the category comparisons, plus additivity or mean permission for each crossed dimension. Blanks and reference scales retain their meaning when a context level is hidden. Entity pairs require one assignment to the selected crossed dimensions. The Superstore check uses Category by Segment with Region as context. See the [categorical combination controls](../README.md#compare-categorical-combinations).

See relationships.py and relationship_charts.py for paired observations, reviewed entity keys, supported entity calculations, shared group-panel scales and optional overlays. Exclude pairs with incompatible grains or conflicting entity measurements. Eligible transforms preserve the paired population. Least squares, explicit omissions ranked by Cook’s distance and a tricube-weighted local linear smooth each have their own support criteria. Source values remain inspectable. See the [relationship controls](../README.md#explore-quantitative-relationships).

See time_patterns.py and time_pattern_charts.py. Recurring positions average usable periods equally and preserve gaps in each group’s chronological progression. Heatmaps use the recorded hour by date or day by month, with coverage states and a fixed scale across windows. Horizon rows fold three signed bands around each series mean. Axis positions and source dates remain available. The Hospital ER test reconciles hourly counts to all 9,216 records. Call Center’s date-only precision withholds hourly views. See the [time pattern controls](../README.md#explore-cycles-and-dense-periods).

See time_comparison.py and time_comparison_charts.py. Actual-series panels share their time axis. Item shares reuse the full per-period whole. Indexing requires a meaningful zero and a shared positive baseline. Manual calendar shifts preserve original dates and require at least three overlapping values. Constant-price comparisons use an analyst-confirmed price basis, an index column in the supplied table, and its source and geography at the native grain. External index acquisition is open. T08 remains a candidate. See the [time comparison controls](../README.md#compare-multiple-time-series).

See temporal.py and temporal_charts.py. Moving averages require complete trailing windows and respect the reviewed period coverage. Low, mean and high use the full plotted series at its selected aggregation. Period distributions use valid source measurements, with aligned category panels under Variation within measures. Dates with too few values break the connected median, and group counts are available for interpretation. The period distributions have their own grain eligibility because grouping observations for a box does not require time additivity.

See category_changes.py and category_change_charts.py. The slope uses shared endpoints and keeps one-sided points. The trajectory preserves gaps and recorded observation dates. The metadata controls zero activity, and explicit nulls stay missing. Each supported share uses the full dated whole for its period. Item filtering leaves the whole unchanged. Distinct counts that overlap across items withhold shares for that period. Approved means use valid observations at the native cadence. See the [category change instructions](../README.md#compare-category-changes-over-time).

The app check applies the absence correction and inspects the affected slope, trajectory and whole. On Superstore, 27 of 48 Category profit periods support ordinary shares, including both endpoints. Category order counts can appear as actual values, with shares withheld in periods with overlapping orders.

Start with time_series.py for dated observations and item-specific period coverage, and time_charts.py for the controls. Date history comes from observed source dates. Regular period charts respect the calendar, declared cadence, row and time additivity, and the scoped Process and Absence properties. Preserve observed zeros, explicit nulls, missing item periods and dates missing from the whole table separately. Analysts can override the shared absence rule for an individual item. Only supported event or flow counts and additive totals gain generated zeros when absence means zero activity. Irregular readings use unconnected dots. The Financials and Supply Chain tests cover process distinctions and a single-date table. See the [time series instructions](../README.md#explore-time-series).

See geography.py and geography_charts.py for map eligibility and rendering. Natural Earth 1:110m boundaries bundle offline coverage for matched ISO alpha-3 countries. Filled areas use comparable rates, ratios, percentages, averages or supported normalised calculations. Point maps require a reviewed EPSG:4326 coordinate pair. Valid source positions remain fixed. Confirmed nonnegative amounts and other size-eligible quantities use proportional circles. The area and Bike Sharing tests check metadata corrections, values and unresolved geography. See the [map instructions](../README.md#explore-geographic-variation).

Under **Compare by**, select any eligible category for the measure. Group quantile panels use proportional ranks and a common value scale. Frequency polygons use common intervals and within-group percentages. Grouped boxes reuse the individual whisker rule. Any two groups with at least two values each and a finite combined range support matching linear percentiles from P0 to P100, with observed endpoints. Differences use second group minus first. Withdrawing the category role leaves the individual views available. The unequal-group fixture checks the shared positions, normalisation, pair choices and metadata correction.

See distributions.py for ranked source observations, inclusive quartiles, equal-width intervals and observed whiskers. See distribution_charts.py for per-measure controls. A reviewed number role supports a distribution without a grouping or additivity. Mark a repeated total as **Repeated aggregate** to exclude it. Ties retain source order. Histograms and polygons share intervals. Hiding points outside 1.5 IQR whiskers affects only the strip and is reversible. Mortgage Rates exercises both ungrouped rates and role correction. See the [distribution conventions](../README.md#explore-individual-distributions).

See contributions.py for whole and branch validation, contribution_charts.py for shares, treemaps and Pareto charts, and comparisons.py for signed rankings by category or identified entity. The branch denominator stays fixed even across nested levels. Treemaps are offered for reviewed hierarchies or more than 16 items. Pareto ties use label order. The Superstore checks use reviewed metadata, preserve signed profit rankings and verify Region partitions 5,009 orders while Category overlaps.

The first four sections have charts. Sections 5–7 have navigation and metadata review ready for their chart families. See app.py for section dispatch, bars.py for local fragment controls and scroll.html for per-section offsets. A new upload resets the visit. Filtering keeps peer references on the full set of groups. Contribution drill uses the original whole.

The separate functional Chromium check in tests/scroll_check.py passed with a 1,000-row table, four comparisons and a 640-pixel return offset. The final local run measured 1.47 seconds for expansion and 3.12 seconds for return. Timings vary in this environment. Retain Streamlit. Rerun this check on Streamlit upgrades because scroll restoration depends on the main scroll container.

Start with `metadata_review.analyse`, `Review.groupings`, `comparisons.compare` and `bars.show_comparison`. The calculation engine works at whole-table and category grain. Labels on named ID fields suggest editable entities. Row and time additivity are separate. Grouping overrides, observed populations and matching denominators drive availability. Unresolved and failed reasons are visible. All eligible comparisons are selectable, with up to four aligned at once. The first sets rank unless ordinal order applies. Peer references use the median and inclusive quartiles of defined group results.

Run the app and checks using the [README](../README.md#run-first-look). Use `./check.sh` for type checking and the application suite and `./prototypes/check.sh` for the 32 historical tests. All seven example tables completed local profiling, comparison generation and individual distribution checks. No visual review or live API call was performed. The OpenAI option requires a server key and analyst opt-in. Controlled responses exercise the transport, unsupported answers and outage fallback.

The eight families contain observations, proposed interpretations and unresolved properties. Analyst corrections update role-dependent facts and C01–C04 bindings. Numeric storage alone does not establish a meaningful total or mean. Explicit time, grouping and measure absence overrides are supported. The first implementation uses heuristic role inference and a few explicit description patterns. Broader language interpretation depends on the model. See the [acquisition workflow](metadata-acquisition.md#agreed-workflow).

All seven Wayfinder decisions are closed. [Choose a reusable application and charting stack](https://github.com/kieranadair/first-look2/issues/6#issuecomment-7946623224) records the approved stack. Use the existing answers and avoid further library surveys or edge-case interviews.

**Use `main` for all work.** Check the working tree on resume and preserve local changes.

If Git reports a proxy connection failure on port 8080, retry the same command with escalated sandbox permissions, preserving proxy settings and TLS verification. Only if the checkout is empty, fetch `refs/heads/main:refs/remotes/origin/main` from origin. If the local branch is missing and origin maps only HEAD, use `git checkout --no-track -b main origin/main`. The earlier public corpus publication was approved. Preserve source attributions and documented rights limitations.

Use [working decisions](product-conception.md#working-decisions) for scope and when to ask. Follow [AGENTS.md](../AGENTS.md) for task-specific references. The [earlier history](checkpoint-history.md) is archival. Older “next steps”, open questions and trial proposals in research notes do not override the [resolved decisions](https://github.com/kieranadair/first-look2/issues/1).

## Product and settled direction

Build an analyst workhorse for Few's **lay of the land**: understanding an unfamiliar, prepared, curated flat CSV/Excel table before downstream reports/dashboard/analysis. Joins, cleaning, connectors and source preparation happen elsewhere. Few's seven sections determine investigation coverage. Do not replace that framework with generic EDA, chat-to-chart, a findings feed or significance gating.

Current priority is the **system that establishes dataset properties and drives chart rules**, not the app interface. No predefined business metric catalogue: establish entities, summable/countable values, grain, categories, time, shape, hierarchy and joint structure; derive applicable totals, counts, means, ratios and transformations from reusable operations. Generated calculation records carry meaning/lineage, not individually authored metric definitions.

Use [the agreed workflow](metadata-acquisition.md#agreed-workflow). Optional analyst context, source information, skrub, Python libraries and automated checks come first. The LLM API fills remaining gaps. Present the complete contract for review and correction. Existing subagent interpretations are planning evidence. Live integration belongs to the build.

**All assignments passing their metadata criteria are included.** No top-K or interestingness gate. Statistical evidence can choose useful initial defaults/groupings. Showing every eligible permutation in Few’s sequence is welcome. Use drill-down or selectors when they help inspection. Chart count alone is no reason to hide comparisons. Related small multiples belong in coherent comparison containers.

Base the spec on Few’s investigation sequence, the metadata contract, chart eligibility rules and agreed product decisions. The demo helped select the Analytical Journal feel. Its code, chart selection and controls carry no requirements. The separate analytical exercises illustrate the rules. Neither defines the application structure or requires further work before specification.

The approved stack is Python, Streamlit and Apache ECharts via `streamlit-echarts`. React with TypeScript is a fallback only for material limitations.

## Optional reference material from rule exercises

- `prototypes/operation-inventory/`: reusable operation generator and nine passing tests.
- Input: `docs/research/dataset-property-fixtures.json`, manually normalised from profiles and scoped subagent interpretations, no named metric list.
- Output: `docs/research/operation-inventory.json`, **865 operation/grouping assignments** across seven datasets. Means use valid field-value counts; a computational sum for a mean does not authorise a business activity total. Count ratios are not automatically composition or mean memberships. Twenty field/population total properties withheld (six failed, fourteen unresolved) without blocking their valid means/counts.
- `prototypes/investigation-inventory/`: executable criteria exercise, **23 tests including the follow-up exercises**.
- Output: `docs/research/investigation-inventory.json`, **7,434 assignment/family records: 2,741 pass, 2,403 fail, 2,290 unresolved**. **26 of 48 variants** have passing records. Every variant has coverage records in each dataset, not exhaustive generation of every possible binding.
- Policy: `docs/research/investigation-exercise-policy.json` contains explicitly provisional cardinality, empirical quantile/bin, singleton, window, scale and interaction settings. These are NOT approved product defaults.
- Group-comparison families preserve all supported pair choices without materialising one record per chart. Overlays and interactions are variants too. Counts above are NOT standalone chart counts.
- All passing records retained. Unresolved records include missing metadata/enrichment, unspecified methods/policies and unexecuted assignment logic. Missing implementation is not evidence against a dataset.
- No charts/renderers/visual testing in these exercises. Passing support flags does not mean fitted/transformed display values have been materialised.

Read `docs/research/operation-inventory-report.md` and `docs/research/investigation-inventory-report.md` for exact results and limits. No automatic semantic-classification accuracy or generalisability benchmark exists.

## Verified examples and review corrections

Category order counts in Superstore pass actual comparison but fail ordinary composition because orders overlap categories; Region order composition passes its observed partition. Source negative rows do not automatically invalidate positive grouped contributions.

Date-only contact records fail hourly heatmaps; Hospital recorded clock values support a candidate hourly matrix under recorded-clock/unobserved-cell assumptions. One-date Supply input does not support trend. Geometry/CRS are not invented.

Customer Region is not scalar; Segment is verified scalar. Order ID determines Order/Ship dates and Customer ID. Mixed numeric/categorical Bike profiles can pass while a one-numeric-field table lens fails. Raw observation profiles do not require a business entity aggregate.

Subagent review caught/fixed false failures for mixed profiles and ungrouped frequency polygons, unsupported generic policy assertions, unnamed crossed calculations and unknown-process handling. All criterion/build decisions and unique IDs were separately audited.

## Interaction principles

Assume one prepared table with a manageable number of fields, even when fairly wide. Follow Few’s sequence of predefined graphs. Use ordinary website navigation. Scrolling leaves expanded charts open and returning to a step preserves the analyst’s place and local choices during the visit. Keep selections within the chart and its linked companions. Skip cross-section selection transfer and global dashboard filters. Focus design effort on the metadata and rules that populate the graphs.

Filtering removes data only when removal helps clarity/inspection; it is not a substitute for comparison. Brushing retains surrounding context. Contribution drill retains parents and children against the **same original whole total**. Category-by-region belongs in categorical relationships. Context dimensions can become panels or optional filters when useful. No automatic universal rebasing of percentages or peer references. Time needs absence-as-zero versus unobserved, recorded precision versus cadence, supported grains and scoped coverage.

## Artifact map

- Framework: `docs/investigation-framework.md`; 48 consumers/25 keys: `docs/research/chart-requirements-matrix.json`.
- Enabling properties: `docs/dataset-capabilities.md` and `docs/research/dataset-capabilities.json` (eight families, ten operation templates; all dependencies preserved).
- Contracts: `docs/classification-contract.md`, `docs/metadata-acquisition.md`, `docs/semantic-judgement-contract.md`, `docs/view-population-model.md`, `docs/chart-build-policy.md`.
- Acquisition recipes, semantic schema/specimens and 48-variant criteria: corresponding JSON artifacts under `docs/research/`.
- Semantic agents: `agent-semantic-transactional.json` (29 determinations and 15 fresh checks), `agent-semantic-contrasting.json` (20 determinations), 49 total across seven tables.
- Corpus: 11 collections/23 flat tables with raw sources, hashes and attribution in `data/samples/manifest.json`; `docs/research/sample-dataset-corpus.md`. Publisher usage rights remain unspecified where no grant was found; no claim of a blanket redistribution licence. Preserve source tokens, rows and zeros; no silent cleaning/joins.
- Latest trials: seven tables/98,860 rows in `metadata-acquisition-trials.json`; 22 earlier manually authored expected bindings are separate historical design examples.
- Initial platform/model research: `docs/research/metadata-and-semantic-inference.md`, `tabular-models-and-relevance.md`, `chart-metadata-requirements.md`. Some hosted sources/full papers were blocked; do not claim current vendor interfaces/full papers independently reviewed.

## GitHub wayfinder state

Repo: https://github.com/kieranadair/first-look2

Map: [Map the Few-based data-sensemaking app](https://github.com/kieranadair/first-look2/issues/1).

[Metadata acquisition decision #8](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313) is closed. [Validation decision #7](https://github.com/kieranadair/first-look2/issues/7#issuecomment-7945989282) is closed. Use the seven existing tables and reusable rule logic to check which investigations and controls can appear. Numerical checks belong to prototype and build work. The owner judges usefulness outside the project. [Explore the analytical page and control experience](https://github.com/kieranadair/first-look2/issues/5#issuecomment-7946376736) is closed. The stack decision is also closed. Whole-app prototyping remains paused. Use Wayfinder conversationally without question widgets. Keep the [live map](https://github.com/kieranadair/first-look2/issues/1) authoritative for issue status.

The [blocker review](research/investigation-blocker-review.md) covers the 2,290 unresolved baseline records. The separate category-period exercise below addresses the 738 C05/C06 placeholders. No further inventory work is required for the spec. Last test run passed all 32 tests across the operation and investigation suites (9 and 23).

## Milestone handoff

1. Review the diff and branch status. Update the next action here and link the relevant decision. Mark superseded guidance where future readers might follow it.
2. Run the checks for changed work and record any remaining limits. Keep the checkpoint current on `main`.
3. When publication is authorised, commit the reviewed files, push without force and verify that remote `main` matches the local commit. If work remains local, state exactly what is unsynced in the handoff.

For missing Matt Pocock skills, check the [upstream skills directory](https://github.com/mattpocock/skills/tree/main/skills).

## Reproducing the analytical exercises

```sh
./prototypes/check.sh

# Regenerate evidence only when needed
python prototypes/operation-inventory/generate.py
python prototypes/investigation-inventory/evaluate.py
python prototypes/investigation-inventory/category_period.py
```

Semantic specimen checks use `jsonschema`; dataset evidence scripts are in `data/samples/provenance/`. Do not repeat visual/mobile checks; see the on-demand coding guide.

## Existing private Site

https://first-look-layout-prototype.kieran-adair324288.chatgpt.site

Owner-private; do not change audience or republish as part of resuming. Original A/B/C UI source and old review captures are in `prototypes/analytical-experience/`. The published static export is archived under `prototypes/published-site/`. Exact Site IDs/version are in `docs/site-deployment.json`; separate Sites checkout `/workspace/sites/first-look-prototype` is not automatically synced with GitHub. Original source-page photographs remain in the conversation, not locally archived.

## Follow-up on category changes

The [C05/C06 support exercise](research/investigation-blocker-review.md#follow-up-evidence-for-c05-and-c06) now measures actual category × period values, overlap, gaps and ordinary shares separately from the baseline inventory. Reproduce it with `python prototypes/investigation-inventory/category_period.py` after operation generation. In Superstore, both boundary months support Category profit shares but 21 intermediate months contain negative grouped totals. The endpoint and trajectory rules are settled. Precise default dates and signed-share presentation can wait for chart work.

The user requires item-specific missing-period handling for time series and slopes. The [per-item exercise](research/investigation-blocker-review.md#per-item-coverage-for-time-series-and-slopes) now reports common endpoint support, contiguous runs and gap reasons via category_period.py --detail with optional --range. Florida and Washington have equal monthly counts but different slope support. Tests include controlled gaps in Stocks outside the original fixtures. See the [worked denominator example](research/metadata-decision-guide.md#why-the-denominator-matters) and [chart policy](chart-build-policy.md) for the agreed treatment.
