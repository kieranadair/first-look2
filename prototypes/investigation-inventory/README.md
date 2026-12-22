# Investigation inventory logic prototype

Throwaway, nonvisual evaluation of operation/property assignments against all 48 investigation variants. Run from the repository root:

```sh
python prototypes/operation-inventory/generate.py
python prototypes/investigation-inventory/evaluate.py
python -m unittest discover -s prototypes/investigation-inventory -p 'test_*.py'
```

Inputs are the existing property fixtures, operation inventory, chart-criteria registry and `docs/research/investigation-exercise-policy.json`. Output is `docs/research/investigation-inventory.json`. Each binding contains its context, exact criterion IDs, evidence references, true/false/unresolved outcomes and a build flag. All flags must be true for build to be true. Source/property/operation snapshot mismatches are rejected.

The exercise policy supplies provisional cardinality, empirical distribution, scale and interaction conventions. These are explicit assumptions for this logic exercise, not final product decisions or visual validation. Candidate-template methods without definitions remain unresolved.

Distribution comparison families retain all supported group-pair choices rather than serialising every pairing into a separate initial chart. No top-K ranking or significance filter is used. Group support, singleton observations and zero-support groups remain explicit. Ordinary counts/means, raw quantitative pairs, crossed-category counts/recorded means, observed temporal summaries and raw/entity profile assignments are exercised.

All 48 variants receive coverage records for every dataset, but their assignment generation is not exhaustive. Some methods, category endpoint construction, cycle exposure, multi-series alignment and enrichment prerequisites remain unresolved. Missing implementation is not evidence that a dataset cannot support an investigation. No charts, fitted values, geographic enrichment or production inference pipeline are built by this prototype.
