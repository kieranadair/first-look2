# Operation inventory logic prototype

Throwaway, nonvisual exercise of property-driven operation generation. Run from the repository root:

```sh
python prototypes/operation-inventory/generate.py
python -m unittest discover -s prototypes/operation-inventory -p 'test_*.py'
```

Input: `docs/research/dataset-property-fixtures.json`, manually normalised from the existing seven-dataset profiles and scoped subagent interpretations. It declares entities, dimensions, measure capabilities, evidence references and applicable source populations. It contains no list of named business metrics.

Output: `docs/research/operation-inventory.json`. The same generator constructs row/valid/distinct counts, supported totals, recorded means, sums per distinct entity and count ratios at whole-population, single-dimension and entity grouping contexts. Each result carries lineage, grouping, support summaries and interpretation. Source hashes are checked; original records and literal zeros remain intact. No chart or UI is generated.

An internal sum can compute a recorded mean without becoming a meaningful standalone activity total. Missing measure values are excluded from that field's recorded-mean denominator. Numerator values lacking denominator entity identity leave per-entity calculations conditional. Count ratios mean literal ratios of observed aggregate counts; they are not automatically shares or average memberships.

This prototype does not infer its property inputs, implement temporal transforms, generate all component ratios, evaluate all 48 chart flags or select visual defaults. Grouping contexts are an explicit exercise subset, not proof of exhaustive combination coverage. A generated operation is not automatically a passing chart. Raw statistical summaries retain the scoped source-record meaning; they do not recover unknown underlying aggregate weights.
