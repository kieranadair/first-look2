# Decision #8 discussion guide

[Initial analysis](https://github.com/kieranadair/first-look2/issues/8#issuecomment-7945677313) is settled. This guide records the reasoning behind the choices. The [coverage exercise](investigation-blocker-review.md#per-item-coverage-for-time-series-and-slopes) provides examples. Its defaults are provisional.

## Agreed in round one

Use metadata to resolve recurring analytical choices. Keep data preparation upstream and avoid per-file repair rules. The [classification contract](../classification-contract.md) describes the zero or null decision. The [chart policy](../chart-build-policy.md) preserves common endpoints, interior gaps and the full period whole. The examples below use the recorded data with unknown absence meaning.

### Why the denominator matters

Count distinct Order ID by State in the [Orders snapshot](../../data/samples/flat/tableau_superstore__orders.csv), grouped by calendar month of Order Date. The first and last observed months serve as a diagnostic pair. Orders partition across states in each month. The 17 states present at both dates form the paired set.

| Florida's share | January 2018 | December 2021 | Change |
|---|---:|---:|---:|
| All recorded orders | 1 / 32 = 3.125% | 7 / 224 = 3.125% | 0 percentage points |
| Only orders from paired states | 1 / 27 ≈ 3.704% | 7 / 166 ≈ 4.217% | +0.513 percentage points |

Both calculations use the same Florida observations. The second excludes five orders at the start and 58 at the end. Neither calculation establishes complete business reporting. Round one selected the full recorded total for each period.

## Confirmed in round two

[Automate the whole contract](../metadata-acquisition.md#agreed-workflow). An optional description helps interpretation. The populated review interface lets the analyst check the result and correct errors. Amendments update dependent calculations and investigations.

## Agreed division of work

Use supplied context, source metadata, profiling and tests wherever they can answer the question. The LLM fills the remaining gaps. The [transactional assessment](agent-semantic-transactional.json) and [contrasting assessment](agent-semantic-contrasting.json) supply 49 examples across seven tables. The current exercise uses those records. API key setup, request contents and live integration belong to the application build.

## Validation for the specification

[Decision #7](https://github.com/kieranadair/first-look2/issues/7#issuecomment-7945989282) uses the seven exercise tables and logical checks. Identify the property that changes eligibility and explain which views and controls become available or unavailable. For example, overlapping orders prevent ordinary Category shares while actual counts remain available. A partition supports shares under the same rule. Additional datasets and an application build are unnecessary for this assessment.

Numerical correctness checks belong to prototyping and implementation. The product owner assesses usefulness outside this project.
