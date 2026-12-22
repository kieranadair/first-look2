# First Look — throwaway interaction prototype

Question: which page organization makes a fully populated Few-based investigation readable and easy to explore while retaining context?

Three structurally different layouts on one route, using Apache ECharts and real values from the downloaded Superstore Orders table:

- `/?variant=A`: analytical journal; sidebar and spacious sequential investigations.
- `/?variant=B`: workbench; horizontal section navigation, denser comparisons and field context rail.
- `/?variant=C`: comparison studio; focused primary investigation with surrounding context in a side column.

Use the floating bottom switcher or left/right arrow keys. `section=metadata`, `categories`, `measures`, `space`, `time`, `quantitative`, `categorical` and `profiles` select representative sections. The State button exposes relevant prototype state. Interaction changes live in memory; variant and section live in the URL.

## Run

From this directory:

```sh
npm install
npm run prototype
```

The foreground server listens on `0.0.0.0:3000`. It needs a manual restart after the Cloud environment sleeps. There is no configured HTTP preview portal in the current environment; do not treat Cloud localhost as a user-accessible URL.

`npm run prepare-data` rebuilds `sample-data.json` from the original local corpus table. It requires the existing Python/pandas environment. The original dataset source and licensing limitations are in `../../docs/research/sample-dataset-corpus.md` and `../../data/samples/manifest.json`. Do not publish the sample data as openly licensed material.

## Implemented for review

- Real totals and shares, contextual peer median/IQR guides; category expansion retains original bars and the original whole-total denominator.
- Distinct orders versus lines and category sales per order; subcategory treemap.
- Full line-level quantile view, bin-width inspection and segment box comparisons.
- Category × Segment, optional Region context or separate region views (the source contains only one country, so no invented country data).
- Monthly sales, local time-span inspection and recorded-day weekday averages, without filling unobserved dates as zero.
- Scatterplots with context-preserving brush selection and customer parallel profiles.
- Prefilled, editable field-role/description examples; role edits affect numeric measurement eligibility in the distribution selector.

## Boundaries

This is an interface study, not a complete implementation of all 48 investigations or a stack decision. Semantic interpretations are manually supplied and visibly labelled as such; no LLM/Jev/statistical selector ran. Monetary units remain unspecified rather than assigning a currency not established in the source. Geographic boundary matching is not connected; the spatial page says so instead of fabricating a map. Metadata edits do not run a general rule engine. No backend persistence, uploads, model APIs or deployment are included.

Source presentation uses a directly served HTML/CSS/JS prototype to make layout comparisons cheap. It does not select vanilla JavaScript over Streamlit/React for production. No variant has been selected. Capture the reviewed prototype on a throwaway branch once a design verdict exists; do not promote this code to production unchanged.

Review captures are under `review/`. Operational checks used installed headless Chromium to render all sections, check local context, retained-parent drill-down, metadata editing, bins, time spans, and 390px overflow. These checks do not validate inference or the analytical rule engine.

The brush check also confirmed that selecting scatter observations leaves all 9,994 source points in the series. Operational browser checks reported no JavaScript page errors.
