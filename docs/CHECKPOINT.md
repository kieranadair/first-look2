# Resume checkpoint — First Look

## Start here

The user requested a GitHub checkpoint before a fresh conversation. **Publication succeeded:** the canonical documents, corpus and generated evidence are on GitHub `main`; all throwaway source studies are on `prototype/analytical-and-rule-exercises`. Check out the prototype branch to run the scripts. Both branches include this documentation baseline. The user explicitly approved public publication of the full corpus/generated artifacts after the earlier automatic-review rejection; that block is resolved, not a pending permission request. Source attributions and unspecified-rights limitations remain documented; approval is not a new third-party licence grant.

Start from https://github.com/kieranadair/first-look2/blob/main/docs/CHECKPOINT.md . Prototype source: https://github.com/kieranadair/first-look2/tree/prototype/analytical-and-rule-exercises . A local Git bundle at `/workspace/first-look2-checkpoint.bundle` is an additional backup. This save/handoff does not approve unresolved designs or close the active decision.

Read `AGENTS.md`, this file, `docs/product-conception.md`, `docs/investigation-framework.md`, then `docs/dataset-capabilities.md`. Load `docs/coding-guide.md` when coding. The earlier detailed context is preserved in `docs/checkpoint-history.md`; this checkpoint supersedes its stale current-state and uncommitted-status claims.

## Product and settled direction

Build an analyst workhorse for Few's **lay of the land**: understanding an unfamiliar, prepared, curated flat CSV/Excel table before downstream reports/dashboard/analysis. Joins, cleaning, connectors and source preparation happen elsewhere. Few's seven sections determine investigation coverage. Do not replace that framework with generic EDA, chat-to-chart, a findings feed or significance gating.

Current priority is the **system that establishes dataset properties and drives chart rules**, not the app interface. No predefined business metric catalogue: establish entities, summable/countable values, grain, categories, time, shape, hierarchy and joint structure; derive applicable totals, counts, means, ratios and transformations from reusable operations. Generated calculation records carry meaning/lineage, not individually authored metric definitions.

Scripts measure; user-authorised subagents interpret gaps using evidence. Preserve origins and scope. Existing agent judgements are useful exercise inputs, not independent expert truth or a deployed external LLM/Jev pipeline.

**All assignments passing their metadata criteria are included.** No top-K or interestingness gate. Statistical evidence can choose useful initial defaults/groupings. Hierarchy drill and selectors can reduce upfront rendering while retaining all eligible coverage. Related small multiples belong in coherent comparison containers.

Whole-app prototyping is paused. Analytical Journal (variant A) won the overall feel, but chart coverage/presentation/interactions were far from the target. Future visual prototypes should work section by section, using chart examples the user can supply. Do not restart layout selection or broad purpose grilling. Streamlit/ECharts preferred; final stack still open.

## Current executable exercise

- `prototypes/operation-inventory/`: reusable operation generator and nine passing tests.
- Input: `docs/research/dataset-property-fixtures.json`, manually normalised from profiles and scoped subagent interpretations, no named metric list.
- Output: `docs/research/operation-inventory.json`, **865 operation/grouping assignments** across seven datasets. Means use valid field-value counts; a computational sum for a mean does not authorise a business activity total. Count ratios are not automatically composition or mean memberships. Twenty field/population total properties withheld (six failed, fourteen unresolved) without blocking their valid means/counts.
- `prototypes/investigation-inventory/`: executable criteria exercise, **15 passing tests**.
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

Active OPEN/claimed decision: [Define how initial analysis establishes analytical metadata](https://github.com/kieranadair/first-look2/issues/8). Preserve it as open. Working information/model/statistical-role baselines are closed decisions 2–4, not empirical validation. Prototype decision 5 stays open/paused. Stack 6 and validation 7 stay open. No production implementation tickets.

Next: inspect the meaningful passing/unresolved inventory outcomes, determine which remaining blockers are acquisition, reusable policy or missing evaluation logic, and advance those against Few's questions. Do not treat raw assignment counts as success, seed bespoke sample metrics, reopen settled purpose or resume whole-app UI. Use Wayfinder/grill-with-docs conversationally; no Codex question widgets. Do not ask questions that existing notes/data can answer.

Skill location in this environment: `/home/agent/.codex/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/`. If absent in a fresh environment, discover the installed skill rather than assuming this absolute path.

## Run after checkout of the prototype branch

```sh
python prototypes/operation-inventory/generate.py
python -m unittest discover -s prototypes/operation-inventory -p 'test_*.py'
python prototypes/investigation-inventory/evaluate.py
python -m unittest discover -s prototypes/investigation-inventory -p 'test_*.py'
```

Semantic specimen checks use `jsonschema`; dataset evidence scripts are in `data/samples/provenance/`. Do not repeat visual/mobile checks; see the on-demand coding guide.

## Existing private Site

https://first-look-layout-prototype.kieran-adair324288.chatgpt.site

Owner-private; do not change audience or republish as part of resuming. Original A/B/C UI source and old review captures are on the prototype branch. Published static export is also archived there under `prototypes/published-site/`. Exact Site IDs/version are in `docs/site-deployment.json`; separate Sites checkout `/workspace/sites/first-look-prototype` is not automatically synced with GitHub. Original source-page photographs remain in the conversation, not locally archived.
