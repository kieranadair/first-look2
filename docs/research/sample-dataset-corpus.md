# Initial analyst dataset corpus

## What was collected

Eleven distinct source families are downloaded under `data/samples/`, with 23 separate flat CSV tables including auxiliary worksheets. This is an initial corpus for defining and challenging metadata requirements, not evidence that selection rules already generalise. No chart engine or model was run.

The verified Real World Fake Data source is [MBradbourne/real-world-fake-data](https://github.com/MBradbourne/real-world-fake-data). Its README describes industry-specific, business-ready dashboard examples for the Tableau community. The earlier guessed `MarkBradbourne/RealWorldFakeData` URL returned 404 and is not the source. The second publisher is the [Workout Wednesday data archive](https://github.com/Workout-Wednesday/data), whose README identifies it as the current and previous challenge dataset collection.

Files are pinned to the exact source commit and URL in [the machine-readable manifest](../../data/samples/manifest.json). Repository metadata and publisher READMEs are saved in `data/samples/provenance/`. Downloads are in `raw/`; individual tables are in `flat/`. Raw and extracted files have SHA256 checksums in the manifest.

## Sources and useful cases

Rows and columns describe each primary input; other sheets are preserved separately.

| Source family | Primary input | Rows × columns | What it contributes | Readiness / interpretation |
|---|---|---:|---|---|
| RWFD Call Center | `rwfd_call_center.csv` | 32,941 × 12 | Duration, satisfaction, sentiment, SLA categories, channel, cities/states | Useful contact-level candidate; missing satisfaction and categorical semantics. `call_timestamp` contains date strings rather than necessarily time-of-day observations. |
| RWFD Hospital ER | `rwfd_hospital_er.csv` | 9,216 × 11 | Age/wait distributions, admission flag, referral groups, timestamps supporting hour/day investigation | Useful flat visit-level candidate. Missing satisfaction and literal `None` referral values require different treatment. |
| RWFD Human Resources | `rwfd_human_resources.csv` | 37,408 × 13 | Personnel categories, several date roles, geography, open-ended employment | Raw boundary case: many empty/duplicate records; not a clean curated-input benchmark as downloaded. Preserve it as a profiling challenge rather than silently clean it. |
| RWFD Financials | `rwfd_financials.csv` | 36,046 × 12 | Assets/liabilities versus sales/expenses, company/cost-centre context | Useful stock/flow and grain challenge. Exact accounting definitions and currency are not supplied by the inspected README. |
| RWFD Social Media | `rwfd_social_media.csv` | 1,181 × 21 | Additive counts, named engagement rate, UTC time, sparse measures, large numeric IDs | Useful ratio and consistency challenge; candidate formula has counterexamples. |
| RWFD Supply Chain | `rwfd_supply_chain__orderlist.csv` | 9,215 × 14 | Quantity/weight, carrier/customer/product, numeric-looking order IDs, service categories | OrderList is already flat. Only one distinct order date in this snapshot: a date field does not justify temporal investigation. Other sheets remain independent. |
| WoW Stocks | `wow_stocks.csv` | 152 × 9 | Company/month price and volume series, multiple financial measures | Prices and volume have different aggregation behaviour; `Sales` equals `Close` throughout this file. Source currency/business definitions need confirmation. |
| WoW Mortgage Rates | `wow_mortgage_rates__mortgage_rates.csv` | 523 × 3 | Dated 15-/30-year mortgage rate observations | Compact rate-series input; useful for testing that numeric rates are not summed. |
| WoW DC Bike Sharing | `wow_bike_sharing__free_bike_status.csv` | 925 × 8 | Coordinates, range in metres, flags and vehicle IDs | Flat snapshot suitable for spatial/profile candidates. Station status/info and vehicle types are preserved separately; no join performed. Not trip-event data or a longitudinal station history. |
| WoW Denver Weather | `wow_denver_weather__temps.csv` | 7 × 3 | High/low temperatures by date | Deliberately short coverage: useful for eligibility/support checks, not a basis for estimating annual seasonality. Location is an auxiliary one-row table; units are not encoded in the column labels. |
| Tableau Sample Superstore, archived by WoW | `tableau_superstore__orders.csv` | 9,994 × 21 | Order lines, overlapping entities, hierarchy, signed profit, discount, geography, multiple date roles | Strong general starting case. Orders is the primary input. People and Returns remain separate auxiliary sheets. Dates in this particular workbook are 2018–2021, not dates from another Superstore edition. |

Exact source filenames, publisher repositories, pinned commits, source URLs, retrieval times, all worksheet dimensions, field names/types, distinct counts, missing counts, numeric ranges/signs and per-file transformations are in the manifest. Candidate grains in that manifest are research interpretations, not verified source declarations.

## Concrete requirements exposed by the downloaded files

### Superstore: counts and shares need entity/relationship knowledge

Direct checks of this workbook's Orders sheet found:

- 9,994 lines, 5,009 distinct orders, 793 customers and 1,862 products; Row ID is unique.
- 1,717 orders span multiple categories. Summing category distinct-order counts gives 7,050, exceeding the 5,009 overall orders.
- 772 customers span multiple categories. Summing category distinct-customer counts gives 2,182, exceeding 793 overall customers.
- No order spans multiple regions in this snapshot; region distinct-order counts sum to 5,009.
- Each subcategory maps to one category in this snapshot.
- Profit is negative on 1,871 lines; Discount ranges from 0 to 0.8; 11 postal codes are empty.
- Order dates span 2018-01-03 through 2021-12-30, while shipping extends through 2022-01-05.

These are observed snapshot properties, not universal facts about orders. They motivate contextual count/denominator rules, hierarchy, different date roles, signed contribution handling and numeric identifiers/geographic codes. Discount's intended rate meaning requires semantic evidence; its numeric storage does not justify summation. See [the exact observations](../../data/samples/superstore-observations.json).

### Other sources: metadata must separate observed facts from interpretations

- **HR:** 22,214 nonempty distinct IDs, 15,194 records missing ID, 15,141 entirely empty parsed records and 15,190 repeated full rows. Do not claim the downloaded source is an already curated personnel table. No rows were removed.
- **Financials:** Month + Cost Center + Company produces 36,014 distinct combinations among 36,046 rows; those fields are not an observed unique key. There are two repeated full rows. Assets and Sales suggest different time-additivity semantics, but names alone do not verify intended formulas or grain.
- **Social media:** of 1,179 rows with all three numeric values and impressions > 0, 1,168 agree with the candidate formula engagements/impressions within 1e-6; 11 disagree, and two rows are excluded from that check. This is a consistency test of a candidate formula, not proof of the source's intended rate definition. Values remain unchanged.
- **Hospital:** 5,400 referral values are the literal string `None`, with zero empty referral cells under the chosen parser policy. A default pandas read treats `None` as missing, conflating absent referral with empty data before semantics are established.
- **Stocks:** Sales and Close are numerically identical on every row, so field-name differences alone would generate redundant comparisons.

See [source observations](../../data/samples/source-observations.json). The profiles are direct file inspections; they do not validate every business definition.

## Extraction and verification

CSV inputs have byte-for-byte copies in `flat/`; their original encoding is recorded. Excel worksheets were read using the installed pandas/openpyxl/xlrd readers and exported individually to UTF-8 CSV. Headers and rows were retained; dates were serialised in ISO form. No joins, deduplication, imputation, outlier removal or model transformations were performed. No downloaded executable code or macros were run.

For profiling and worksheet extraction, only empty values are treated as missing (`keep_default_na=False`, `na_values=['']`); tokens such as `None` or `NA` remain visible categories. Their semantic interpretation is a later metadata determination. Workbook numeric cell storage, including numeric-looking identifiers and postal codes, is retained rather than silently reclassified. CSV is a serialised view, not a lossless replacement for Excel cell formatting; raw workbooks remain authoritative.

Verification checked every extracted CSV's dimensions against its recorded source table dimensions and checked every extracted checksum. Extraction/fetch scripts are preserved in `data/samples/provenance/` for inspection and reproduction. The fetch script retrieves current publisher main-branch commits when rerun; the current manifest pins the actual downloaded snapshots. Rerunning it replaces the manifest, so preserve/version the existing manifest before refreshing.

## Usage rights and source limitations

Neither publisher repository reported a licence through GitHub metadata, and neither inspected README supplied a dataset licence. These files are publicly downloadable and offered for community analytical examples, but **public availability is not an open licence or permission to redistribute commercially**. All manifest entries explicitly mark licensing as unspecified. Obtain/verify applicable rights before publishing the corpus as part of a distributed product. This does not affect its current status as the user's requested local research corpus.

The direct Tableau-hosted Superstore sample URL and Workout Wednesday website were blocked by this environment's network gateway. The Superstore workbook was therefore obtained from the official Workout Wednesday archive, not represented as a fresh direct download from Tableau. The version is identified and preserved in the manifest. WoW is the immediate archive publisher; original sources/licences for its non-Superstore files were not independently established from challenge pages in this pass. No other challenge community's repost was substituted.

## Coverage still to add

This corpus covers transactional overlap, signed contribution, raw distributions, categorical comparisons, multiple date roles, rates, balances/flows, spatial snapshots, sparse values and source quality issues. It does not yet provide independently verified business-context labels for every field, holiday/fiscal-calendar truth, inflation-index selection, well-documented irregular measurement processes, or known multivariate cluster truth. Several files intentionally challenge the curated-input assumption; keep clean primary cases and raw boundary cases distinct during evaluation.

Next use: populate the chart-to-required-information matrix against these source families, explicitly identify unsupported investigations and missing context, and label a small expert-reviewed reference set. Do not count downloaded datasets or rendered charts as validation of analytical correctness.
