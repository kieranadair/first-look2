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

Choose up to three calculations together for each category. Every supported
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
