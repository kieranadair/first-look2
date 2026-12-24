# Establishing analytical metadata

## Agreed workflow

Automatically establish each applicable part of the [classification contract](classification-contract.md). The analyst can supply an optional description with the upload. Use available source facts, analyst context, Python checks, and skrub first. Send unresolved semantic questions to the optional model. Show remaining unknowns and let the analyst correct the result directly. Derive calculations and view eligibility from the reviewed meanings and measured support. [Metadata acquisition decision](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313)

Preserve source tokens. A dependence between two fields is evidence for a mapping and can inform a hierarchy proposal. Business meaning still needs an interpretation. Keep observed precision, expected cadence, observation process, and scoped absence distinct. Zero activity can fill a missing period for a supported count or additive total. An empty measurement in a recorded row retains its missing status. See the [category change policy](chart-build-policy.md#category-time-series-and-slope-comparisons).

## Implementation

- [`metadata_review.py`](../metadata_review.py) reads the table, profiles observed values, and builds scoped facts. `Review` records value, origin, status and evidence. It refreshes derived facts after an edit. Analysis with updated context retains analyst amendments for the same table.
- [`interpretation.py`](../interpretation.py) implements the optional OpenAI adapter. When enabled, it sends the upload description, filename, row count, field summaries and unresolved editable questions. Exact levels are included for order questions with at most 30 observed levels. Model answers become proposals and pass the same property validation. Invalid answers are skipped. A failed request leaves local analysis available.
- [`app.py`](../app.py) shows the eight metadata families, accepts scoped corrections, and dispatches each investigation. The rule modules use this metadata and check support at the binding’s grain. Reusable template decisions such as bin conventions, quantile estimators and reference scales belong with the chart rules.

See the [setup and sharing details](../README.md#optional-model-assistance). Controlled tests cover the model transport and failure path. Live API use has yet to be verified. The [integration report](integration-verification.md) shows how metadata corrections change available calculations and views.
