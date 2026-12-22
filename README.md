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

This first slice uses provisional roles. Repeated text labels suggest a
category, while unique labels, likely identifiers, ordinary measurements and date-like values
are withheld. Low to high and negative to positive scales retain their natural order. Full metadata
acquisition and editable review follow in [#11](https://github.com/kieranadair/first-look2/issues/11).
