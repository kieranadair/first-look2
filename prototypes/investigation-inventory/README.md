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

## C05 and C06 evidence

Run from the repository root after generating the operation inventory.

```sh
python prototypes/investigation-inventory/category_period.py
python prototypes/investigation-inventory/category_period.py --detail d98f24a662770ee0d717 'Order Date' month
```

The first command writes docs/research/category-period-support.jsonl with one context per line and explicit unassigned roles. The second prints the full series for a grouped operation ID, date field and grain. The example uses Superstore Profit totals by Category. See [the evidence review](../../docs/research/investigation-blocker-review.md#follow-up-evidence-for-c05-and-c06).

Within support, values and shares count named items separately. The at_least_two and at_least_three counts cover any observed periods. Both, first_only and last_only compare the two recorded boundaries. With_interior counts paired items with an intervening value. Every_calendar_period counts paired items observed throughout. Missing_periods counts absent calendar buckets across the entire context. In detail output an absent key means no observation, null means an undefined value, and zero is numeric. Check composition before interpreting an empty shares object. Input operation status is inherited and does not establish temporal eligibility.

### Per-item calendar and endpoint evidence

```sh
python prototypes/investigation-inventory/category_period.py --detail 13d23cd62cf2dd894677 'Order Date' month --range 2018-01 2021-12
```

The optional inclusive range uses YYYY, YYYY-MM or YYYY-MM-DD matching the grain. Without it, the first and last recorded periods across the population supply diagnostic boundaries. Only coverage uses the selected interval. Observations and support retain the full source context.

In operations[0].coverage, values and shares each have an items map. Each named source item retains endpoint states and values, a slope pairing status, inclusive runs of adjacent available periods, gaps by period and counts of available observations and interior observations. Items seen only outside the selected range remain identifiable. The series may use the observed runs even if the slope lacks a pair. A recorded pair still requires semantic comparability. See [the State and Stocks checks](../../docs/research/investigation-blocker-review.md#per-item-coverage-for-time-series-and-slopes).

The fixture’s `absence_meaning` drives detail coverage. With `zero_activity`, counts and totals use zero for absent records. The `derived_zeros` list distinguishes those periods from observed values. Shares use zero only with a valid whole. With `no_observation` or `unknown`, absence stays null. The JSONL summary and observations always describe source support before applying this meaning.
