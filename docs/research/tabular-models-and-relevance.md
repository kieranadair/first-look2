# Tabular foundation models and relevance screening for structured sensemaking

## Scope and evidence

Research for the Few-based app, not a selected implementation. The app accepts a prepared flat CSV/Excel table; cleaning and joins happen elsewhere. Few supplies analytical coverage and fixed chart templates. Statistics and models can guide field selection within that coverage. Analysts use a workhorse exploratory environment before downstream dashboarding, reporting or analysis; chat is not required.

The following sources were actually downloaded and inspected from official repositories. These are moving branch snapshots, preserved under `/workspace/scratch/relevance-sources/`; pin package and checkpoint versions before implementation. No packages/models were installed, no model inference or benchmark was run, and no performance comparison was independently verified. Manufacturer runtime/accuracy claims below remain claims, not measurements. This report complements the metadata research; it does not replace semantic eligibility rules.

## Main finding

**Use deterministic semantic eligibility first, inexpensive descriptive screening second, and optional model-based investigation third.** This ordering is a design recommendation, not a settled product decision. Tabular foundation models can rapidly estimate predictive relationships and offer experimental unsupervised tools, but they do not intrinsically establish a field's business meaning, valid aggregation or whether a chart answers a useful question.

The user's phrase “quick passing of data” plausibly refers to in-context prediction: a pretrained model consumes training examples and test rows without training a new neural network from scratch for every dataset. That is distinct from parsing a file, profiling it, or inferring semantic metadata.

## Strong foundation-model candidates

| Candidate | Verified capability | Potential role here | Qualification |
|---|---|---|---|
| TabPFN | scikit-learn-style classification/regression using pretrained checkpoints; local PyTorch execution and separate hosted client [1] | Explore nonlinear relationships, prediction residuals, and target-specific feature relevance | Core use requires choosing a target and valid observations. GPU and memory matter; fast fit does not make every large prediction or repeated pairwise experiment cheap |
| TabPFN extensions | Experimental outlier detection, probabilistic imputation, synthetic generation, embeddings, SHAP/feature selection and conditional-randomisation feature testing [2–4] | Candidate richer anomaly/profile investigation and model-assisted field prioritisation | Repository explicitly warns extensions are less rigorously tested and APIs may change. Imputed/generated values must remain distinguishable from observations |
| TabICL | In-context classification/regression; caching; local inference; current README also documents forecasting [5] | Alternative rapid model for relationships and residual-based exploration | Documentation's larger-scale performance claims are hardware-specific. Defaults include imputation, outlier processing and normalisation: keep model input preparation separate from displayed source data |

### Practical interpretation

A supervised model could ask “how well do other fields predict this measure?” or “which observations are unusual conditional on their peers?” This can reveal nonlinear or multivariate structure missed by a single correlation coefficient. It is **not** a universal target-free ranking of what matters. Running a separate model for every possible target, subgroup and filter introduces latency, leakage and selection problems.

TabPFN's unsupervised implementation explicitly provides `impute` and `outliers`, making it relevant even without an analyst-defined prediction target. Its modelling assumptions and anomaly rankings still need testing against simple baselines. An outlier is unusual under a model, not necessarily erroneous or useful to the analyst. Embeddings could support grouping, but must be assessed for whether their distances preserve relationships relevant to this framework. [2–3]

TabICL's README describes classification and regression via `fit`/`predict`, optional KV caching, and preprocessing of mixed tables. It reports GPU speed and scaling results; these are not guarantees for our curated dataset corpus. Its own FAQ notes dependence on row/feature regimes and possible degradation outside them. No exact capacity number should be treated as universal across checkpoints. [5]

### Licensing and execution

TabPFN's inspected README separates Apache-2.0 code from checkpoint licences. It marks newer model weights non-commercial and describes older v2 weights under a different Prior Labs licence. The actual checkpoint and intended deployment therefore require a version-specific licence check. Local execution after downloading weights is distinct from the hosted client, which sends data for remote inference. TabPFN extensions are Apache-2.0 but do not override underlying weight terms. [1–2]

TabICL's repository licence is BSD-3-Clause; checkpoint distribution terms must also be verified for the exact artefact chosen. Its documented local execution avoids requiring a hosted prediction service. Saving fitted contexts/caches creates derived data artefacts that should be treated as part of the uploaded dataset's state, not assumed anonymous. [5–6]

## Useful simpler tools

| Framework area | Candidate computations | How they can guide views |
|---|---|---|
| Initial profiling | ydata-profiling or skrub TableReport: types, missingness, uniqueness, distributions, duplicates and associations | Recognise useful field roles and data limitations; provide a baseline against which additional models must earn their cost |
| Categorical variation | Group sizes, shares, distinct-count overlap, concentration, signed contribution and cardinality | Choose valid measures and dimensions, preserve category ordering/hierarchy, decide when treemaps or contribution views are appropriate |
| Measure distributions | Quantiles, spread, robust summaries, zeros/signs, group sample sizes, distribution differences | Configure rank/quantile, frequency, strip, box and Q–Q views; identify interpretable contrasts |
| Quantitative relationships | Pearson for linear association; Spearman/Kendall for monotone relationships; mutual information for broader dependence; effect sizes and uncertainty | Guide candidate scatterplot pairings without reducing relevance to a p-value |
| Categorical relationships | Contingency counts, expected counts, Cramér's V, sparse-cell inspection | Choose informative comparisons while identifying sparse groups and unreliable association estimates |
| Time | Coverage/cadence, gaps, rolling variability, autocorrelation, decomposition and seasonality checks | Guide time granularity and cycle views only after time semantics and sufficient coverage are established |
| Profiles/groups | K-means baseline; density-based or hierarchical alternatives; stability and silhouette diagnostics | Supply optional groups for parallel coordinates and comparisons, while checking whether the representation supports meaningful distance |
| Anomalies | Robust univariate rules; Isolation Forest/Local Outlier Factor; conditional model residuals | Offer different kinds of unusual observations without equating anomaly scores with errors |

Sources: ydata-profiling [7], SciPy [8–9], scikit-learn [10–13], statsmodels [14–15]. skrub is covered in the separate metadata report. ydata-profiling already supplies univariate and multivariate summaries, missingness, duplicates, alerts and time-series features; its inspected licence is MIT. This makes it a useful baseline/component, not a replacement for Few's guided analytical structure. [7]

## Conditions that relevance screening must respect

- **Semantic validity precedes scoring.** A strong association between an identifier and another field does not make an identifier a meaningful quantitative axis. Ratios, repeated totals and balances still require correct grain and aggregation.
- **Effect size and support matter.** Large datasets can make negligible associations statistically significant. Tiny groups, sparse contingency cells and unstable estimates need distinct handling. SciPy documents assumptions and constant-input issues; Spearman's asymptotic p-value is specifically cautioned for smaller samples. [8–9]
- **Screening many combinations changes the inference problem.** If formal hypothesis-test claims are shown, define the family of tests and choose a correction suitable for dependence (statsmodels exposes BH/BY and other procedures). Corrected significance still does not establish practical importance or causality. Descriptive sorting can avoid significance claims but should still be checked for instability and selection artefacts. [14]
- **Model explanations are model-specific.** Evaluate predictive quality on held-out data before using permutation importance. Correlated predictors can distribute or mask importance. SHAP and feature importance explain a fitted prediction, not causal mechanisms or all forms of analytical interest. [12]
- **Protect temporal/entity structure.** Repeated records and autocorrelated time points are not interchangeable independent observations; use meaningful splits and avoid future information. Classical seasonal decomposition in the inspected statsmodels implementation requires two complete cycles and rejects missing/nonfinite observations. Imputation is not a neutral answer to gaps. [15]
- **Clustering is representation-dependent.** K-means assumes convex/isotropic groups under its chosen distance; feature scaling, categorical encoding, cluster counts and seed affect results. Stability under resampling and modest changes of preprocessing is useful evidence, not proof of real-world segments. [10]
- **High cardinality and derived fields can dominate.** Exclude inappropriate keys and obvious mathematical duplicates from model-based prioritisation while keeping useful descriptive coverage. Different association measures are not necessarily on directly comparable scales.
- **Preserve framework coverage.** Keep useful distributions and comparisons even if they contain no striking anomaly or strong association. The app provides the lay of the land, not only a gallery of statistically selected surprises.

TabPFN-CRT is a research candidate for conditional feature relevance. Its README describes approximating each feature's conditional distribution and resampling from it. Formal CRT validity depends on that conditional sampling problem, so the README's “calibrated p-values” language is not an empirical guarantee for arbitrary uploaded datasets. This extension should not become a default gate for chart visibility without a separate evaluation. [4]

## Proposed evaluation, not results

Compare a deterministic profiling baseline, baseline plus classical screening, and baseline plus TFMs on held-out dataset families. Evaluate field-selection usefulness against expert-labelled candidate views, coverage of each applicable Few section, analytical error severity, stability under resampling/column renaming, correction burden, latency and hardware cost. Use identical semantic rules so gains do not come from comparing different aggregations.

Include flat tables with nonlinear relationships, monotone trends, confounding, overlapping entities, sparse categories, unbalanced groups, irrelevant IDs, ratio fields, missingness patterns and irregular time coverage. Include datasets with **no notable relationships**. Test whether large-group dominance and model-generated transformations obscure important small groups or source distributions. Any predictive evaluation needs meaningful entity/time splits and a simple baseline.

No statistical or model threshold is selected here. Open decisions are which views should be ordered versus omitted, whether predictions have a role beyond field selection, acceptable initial-load latency/hardware, exact model/version licences and how relevance evidence should appear in the interface.

## Sources inspected

1. [PriorLabs TabPFN README](https://github.com/PriorLabs/TabPFN/blob/main/README.md): usage, local/client division, runtime guidance, code/weight licence separation.
2. [Official TabPFN extensions README](https://github.com/PriorLabs/tabpfn-extensions/blob/main/README.md): capabilities, experimental status, backend exceptions.
3. [Official unsupervised implementation](https://github.com/PriorLabs/tabpfn-extensions/blob/main/src/tabpfn_extensions/unsupervised/unsupervised.py): imputation and outlier interfaces.
4. [Official TabPFN-CRT README](https://github.com/PriorLabs/tabpfn-extensions/blob/main/src/tabpfn_extensions/pval_crt/README.md): conditional randomisation procedure and intended scope.
5. [Official TabICL README](https://github.com/soda-inria/tabicl/blob/main/README.md): current models, ICL, caching, preprocessing, forecasting, runtime/capacity qualifications.
6. [TabICL licence](https://github.com/soda-inria/tabicl/blob/main/LICENSE): BSD-3-Clause.
7. [ydata-profiling README](https://github.com/ydataai/ydata-profiling/blob/develop/README.md) and [licence](https://github.com/ydataai/ydata-profiling/blob/develop/LICENSE).
8. [SciPy statistics source/documentation](https://github.com/scipy/scipy/blob/main/scipy/stats/_stats_py.py): Pearson, Spearman, Kendall, ANOVA and documented assumptions.
9. [SciPy contingency source/documentation](https://github.com/scipy/scipy/blob/main/scipy/stats/contingency.py): expected counts, contingency tests and association.
10. [scikit-learn clustering guide](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/clustering.rst).
11. [scikit-learn feature-selection guide](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/feature_selection.rst): mutual information and target-dependent selection.
12. [scikit-learn permutation-importance guide](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/permutation_importance.rst).
13. [scikit-learn anomaly-detection guide](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/outlier_detection.rst).
14. [statsmodels multiple-testing implementation](https://github.com/statsmodels/statsmodels/blob/main/statsmodels/stats/multitest.py).
15. [statsmodels seasonal decomposition](https://github.com/statsmodels/statsmodels/blob/main/statsmodels/tsa/seasonal/_seasonal.py).

Two guessed TabDPT repository URLs returned 404; no TabDPT capability claims are made. No hosted model endpoint or commercial checkpoint was tested. These sources establish plausible tools and methodological constraints, not that any particular screening policy already improves this app.
