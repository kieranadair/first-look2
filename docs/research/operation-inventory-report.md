# Property-driven operation inventory

Status: executable logic prototype, not a chart engine. Source properties are manually normalised from measured profiles and the two delegated semantic assessments. The generator derives operations; it does not infer its own inputs or require a named metric catalogue.

## Results

| Dataset | Generated operation/grouping assignments | Ordinary totals emitted for | Important distinction |
|---|---:|---|---|
| Superstore | 360 | Sales, Profit, Quantity | Discount has a recorded mean but no activity SUM; amounts per order/customer/product are generated from entities |
| Hospital ER | 60 | None under the current supplied total capabilities | Recorded age, wait and score means remain available; wait-time activity-total meaning is unresolved, not a bar on its distribution/mean |
| Call centre | 80 | Recorded contact duration | Satisfaction has a recorded mean but no activity SUM; observations are contacts, not automatically telephone calls |
| Mortgage rates | 5 | None | Both recorded-rate means are generated without rate totals |
| Bike snapshot | 30 | None under the supplied estimated-range total capability | Snapshot counts and recorded range means do not invent travel activity or time evolution |
| Supply OrderList | 252 | Unit quantity | Other magnitudes retain recorded means while their ordinary total interpretations remain unresolved |
| Financials | 78 | None until flow/balance aggregation prerequisites are resolved | Activity and balance populations remain separate; literal zeros are preserved; raw means describe recorded values at those scopes |

Total: **865 operation/grouping assignments** from the same rules. All 865 are derived under the supplied properties, with zero additional identity/prerequisite holds on these seven fixture inputs. This is not an inference accuracy score, a declaration that every operation deserves a standalone chart, or exhaustive coverage of every possible grouping. Some assignments have constant outputs or singleton groups; chart support and purpose must still be evaluated.

Twenty field/population total operations are withheld before expansion across grouping contexts: six have failed ordinary-total meaning and fourteen remain unresolved. The relevant mean/count/distribution capabilities are independent. No arbitrary arithmetic expression, metric name or model-authored formula is seeded into the operation list.

## What is actually generated

For each explicitly supplied population and grouping context:

1. Count source records and distinct recognised entities.
2. Count valid finite measurements and compute recorded means with that measure's valid-value denominator.
3. Emit totals only for values with supported ordinary additivity in this exercise.
4. Divide permitted totals by distinct entity counts, checking numerator records for missing denominator identities.
5. Generate ordered ratios of the recognised counts. Labels preserve literal ratio-of-counts meaning; they do not claim subset proportion or average group membership.

Contexts in this prototype are whole population, each supplied standalone dimension and each supplied entity grain. Coherent entity aggregation is therefore exercised without changing source records. Two-dimensional categorical combinations, temporal buckets and further representation rules remain outside this logic slice.

Each assignment includes its expression inputs, grouping, source evidence, derived interpretation and support summary. The output stores group result summaries rather than all group values; the original input and grouping are available to reproduce those values. A future chart data layer still needs the complete grouped values.

## Verification

Nine automated checks passed: valid-value mean denominators (including missing/invalid/nonfinite values), incomplete entity identity, zero entity denominators, nonadditive measures with valid recorded means, scoped populations with literal zero retention, source-snapshot mismatch rejection, missing field rejection, independently computed Superstore amount-per-order arithmetic, and generic renamed inputs with explicit count-ratio interpretation.

The inventory was also checked against the source assessment IDs and known source fields; operation IDs and source hashes resolve. No visual checks or charts were generated. Run commands and boundaries are in `prototypes/operation-inventory/README.md`.

## What this changes in the design discussion

The property-to-operation step is now executable in this bounded exercise. We no longer need to speculate whether every ordinary average/ratio requires a model or a separate metric definition. The model establishes capabilities; the reusable generator expands them. Specific domains change the inputs and population scope, not the generator's list of named metrics.

The next distinct step is operation-to-investigation evaluation: which generated assignments satisfy each chart's purpose/support criteria, which prepared transformations are needed, and how hierarchy/defaults expose all passing coverage without rendering every option upfront. The 48-variant criteria are not implemented by this prototype, and temporal/shape transformations remain unexecuted.

Follow-up: a separate [investigation inventory](investigation-inventory-report.md) now evaluates criteria using explicit exercise policies, preserving unresolved methods and prerequisites. It does not change the bounded scope of the operation generator above.
