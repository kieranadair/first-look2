# Classification contract: worked dataset cases

Status: manual expected-output/design examples for the [draft contract](classification-contract.md). Dataset facts come from the [corpus report](research/sample-dataset-corpus.md), preserved observations and local CSV inspection. Proposed semantic interpretations below are explicitly conditional. No LLM/Jev classification, automated chart selection or end-to-end validation has been run.

## 1. Superstore Orders: one table, several meaningful grains

Observed input: 9,994 rows; Row ID unique; 5,009 distinct Order IDs; 793 customers; 1,862 products. Proposed interpretation: sales line observations, with orders/customers/products recurring. Numeric Row ID and Postal Code are identifiers/codes, not quantitative measures. Date serialization at midnight does not establish intraday recording resolution. Monetary units and precise source business definitions need evidence; the examples below assume compatible line-level Sales and Profit amounts, not a verified currency assignment.

| Required classification / calculation | Expected judgement under that interpretation | Prepared bindings it supports |
|---|---|---|
| Sales and Profit: line-level financial flows | Sum by meaningful categorical groups and Order Date periods when amounts share a compatible currency/basis. Profit remains signed. | C02 totals; X01/X02 crossed groups; T01/T15 temporal views |
| Quantity: item count | Sum describes item units, with heterogeneous products explicit. It is not interchangeable with sales contribution or homogeneous physical volume. | C02 quantities; product-context distributions and profiles |
| Discount: supplied fractional rate candidate, range 0–0.8 | Do not sum. Distribution and appropriately labelled mean row discount can describe line discounts. Sales-weighting is not automatically the source’s overall discount formula. | D01–D05, R01; aggregate discount requires defined denominator/weights |
| Orders versus rows | `COUNTD(Order ID)` counts orders; row count counts line observations. Preserve both meanings. | C02 counts; customer/product profiles with named order counts |
| Sales per order / customer | `SUM(Sales)/COUNTD(Order ID)` or `/COUNTD(Customer ID)` within the named population. These are separate calculations from mean line Sales. Missing-key handling must be explicit. | C02 aligned totals/counts/derived averages; X02 |
| Units per order / orders per customer | `SUM(Quantity)/COUNTD(Order ID)` and `COUNTD(Order ID)/COUNTD(Customer ID)` with compatible scope | Additional meaningful C02 calculations, not discarded merely because sales ratios also exist |
| Margin candidate | `SUM(Profit)/SUM(Sales)` is a candidate business margin if source definitions agree and denominator valid. Preserve its output as a rate, not an additive amount. | C02 derived ratio; profiles; meaningful comparisons |
| Delivery elapsed time candidate | Ship Date minus Order Date, with unit/calendar meaning explicit. Row-level elapsed days can be explored; an order-level duration additionally requires dates to be consistent within an order. | D01–D10 where comparison supported; R01; category/time distributions |

### The same entity count has different membership across dimensions

- 1,717 orders span categories. Category distinct-order counts total 7,050 rather than 5,009. Absolute group counts are meaningful; they do not partition all orders.
- No order spans regions in this snapshot. Region distinct-order counts total 5,009 and can support a percentage composition of orders here.
- 772 customers span categories and 766 span regions. Category customer counts total 2,182; regional counts total 2,501. Neither partitions 793 unique customers.
- Each Sub-Category maps to one Category in this snapshot. Record observed dependency separately from intended drill semantics. State/city identities need geographic context; names alone are not global keys.

These facts belong to scoped entity–dimension relationships, not one dataset-wide `exclusive` property. Re-evaluate support after filtering; do not promote snapshot observations to universal business constraints.

### Follow the complete framework

| Section and IDs | Example expected binding | Prerequisite or limitation to preserve |
|---|---|---|
| Categories C01–C06 | Category Sales share; regional order share; aligned total/count/ratio panels; product/customer contribution; category endpoints/trajectory | Explicit whole; valid units/additivity; signed Profit handling; comparable complete periods. Treemap size can use nonnegative Sales while colour uses signed Profit. |
| Measures D01–D10 | Detailed line Sales/Profit/Discount distributions; grouped summaries; compatible Sales distributions by Segment, then Q-Q/differences | Label line observations versus order-level aggregates. Group sample sizes can differ. Distribution comparison needs no matching customers. Quantile/bin conventions remain template policy. |
| Space G01–G02 | Aggregated state Sales or order counts, mapped at matched state level | Geometry/matching and meaningful spatial comparison required; 11 empty postal codes remain visible. Do not manufacture precise points from arbitrary city names. |
| Time T01–T16 | Order-date Sales trends; weekday daily-total cycles; changing line Profit distributions; stacked Sales/Profit; indexed eligible series | Coverage and missing/zero interpretation; timezone/calendar context. Hour-of-day heatmap unsupported by date-only meaning. Horizon/lag candidates need their additional density/context conditions. Inflation needs currency/basis/index. |
| Quantitative R01–R06 | Line Sales versus Profit; customer Sales versus order count; table lens of coherent customer metrics | Points must use one declared grain. Derived margin versus its own numerator/denominator has mathematical coupling to record. |
| Categorical X01–X03 | Category within Region bars; aligned Sales/Profit/orders; line scatter facets across Category × Region | Same calculation scope/axes; sparse combinations visible. A parent-child breakdown differs from crossing independent dimensions. |
| Profiles M01–M05 | Customer profile: total Sales, Profit, order count, units/order and Segment where consistent | Construct one row per customer; do not assign one Region to customers spanning regions. Use customer-region profiles instead only with their new grain explicit. Brushing/filter linkage needs stable profile identity. Clustering remains a candidate. |

## 2. Hospital ER: observation meaning, literal categories and finer time

Observed input: 9,216 rows with `date`, `patient_id`, demographics, satisfaction, admission flag, wait time and referral. The first inspected timestamp includes seconds. There are 5,400 literal `None` referral values, distinct from empty cells. Proposed row meaning is an ER encounter; whether `patient_id` identifies a person or encounter needs evidence, not assumption from its name.

Expected classifications and consequences:

- Keep literal `None` available for interpretation as no referral. Erasing it during parsing changes groups and denominators before analysis.
- Wait time and age are measurement candidates; establish their units. Satisfaction is a score with missingness and possibly ordered/discrete meaning, not automatically a continuous additive amount.
- Encounter count is row count only under the encounter-grain interpretation. Distinct people require a suitable person identity. Admission proportion can derive from admitted encounters / eligible encounters once true/false/unknown semantics are established.
- D01 detailed wait-time quantiles first, then D02/D03 bins and D05 grouped boxes; compare compatible distributions across referrals/admission groups. Missing satisfaction does not eliminate wait-time views.
- T12 hour-by-date counts become candidates because fine timestamps exist, **conditional on** relevant timezone, encounter process, coverage and cell semantics. T10/T11 can use daily encounter totals with comparable exposure. Averaging encounter rows is not an average daily encounter count.
- D06/T04 can retain within-period wait-time distributions. R01 age versus wait time uses paired encounters. X01–X03 use meaningful demographic/referral combinations with support.
- No supplied geography means no invented patient map. Patient-profile aggregation cannot proceed just because a column is called `patient_id`.

This example tests how source tokens, score roles, count entities and time process feed several sections together.

## 3. Financials: monetary fields need contextual operations

Observed input: 36,046 rows, 12 columns. Month + Cost Center + Company has 36,014 distinct combinations, so it is not a unique observed key. Two full rows repeat. Fields include Sales/expenses and Assets/Liabilities. Precise accounting definitions, currency and intended grain are not supplied in the inspected publisher description.

Expected classification must retain those gaps. Do not silently aggregate duplicates, infer row uniqueness, or authorize all monetary sums.

Under a **hypothetical documented interpretation** of monthly flows and non-overlapping closing balances:

- Monthly Sales can sum over periods with compatible scope and currency.
- A closing balance can sum across disjoint entities at one compatible as-of date; it cannot sum successive month ends into a period-total balance.
- A coarser closing balance requires defined snapshot selection per entity. If rows are company totals repeated against cost centres, summing cost centres would double-count; current grain evidence does not rule this out.
- Supplied balance observations can still have a labelled distribution. That distribution describes balances at the selected entity-time grain, not independent transactions.
- C02/X02 and temporal bindings consume different calculation contracts for flows and balances. R01/R06/M01 require coherent paired/profile grain. T16 additionally needs nominal/real basis and an appropriate index.

This is a manual conditional case, not a claim that these business definitions have been established for the downloaded file.

## 4. Social media: supplied ratio and recomputed ratio are distinct

Observed input: 1,181 rows with post text/ID/time, impressions, engagements and supplied engagement rate. Among 1,179 rows eligible for the preserved components check, 1,168 agree with engagements/impressions within 1e-6, 11 disagree; two rows are excluded. UTC offsets occur in the time strings.

Expected contract:

- Treat ID as identity, not a magnitude or clustering feature. Establish whether counts refer to comparable measurement windows; the posting timestamp alone does not prove the counts occurred on that date.
- Preserve the supplied rate and the candidate formula as separate expressions with contradiction evidence. Do not overwrite 11 values or claim that numerical agreement establishes the intended definition.
- D01/D05 can describe supplied per-post rates as recorded, with their interpretation visible. A recomputed per-post ratio describes another candidate measure.
- `SUM(engagements)/SUM(impressions)` can describe a derived aggregate under compatible event/window and denominator meanings. It is not `AVG(supplied engagement rate)` and not a validated reconstruction of that field.
- Date-grouped sum of supplied lifetime engagements means engagements attributed to posts by posting cohort, if lifetime interpretation is established; it does not establish daily engagement activity. T01/T10–T12 therefore need the observation/window meaning, beyond timestamp resolution.
- Post-level R01/R06/M01 candidates need meaningful counts/rates and redundant components identified. A descriptive correlation between a rate and its components is not independent confirmation of a business relationship.

User correction: this numerical discrepancy is a quirk of the sample, not a product decision to resolve now. Curated inputs will more likely contain the selected ratio or components. Keep the observation as research evidence; do not build an exception workflow around it. A meaningful ratio belongs in the sums/counts/averages section, while other useful views can coexist. Construction-time defaults or toggles are possible later mechanisms, not requirements selected by this example.

## 5. Contrasting shapes: rates, snapshots and limited coverage

| Input and observations | Expected classification and calculation limits | Candidate bindings / excluded inference |
|---|---|---|
| Mortgage rates: 523 dated rows, 15- and 30-year FRM columns | Two rate series; establish percent versus fraction and reporting/averaging basis. No sum of interest rates. Compatible date pairing supports a percentage-point spread. | T01/T15 and R01 candidates; D01 distributions of dated rates; T07 relative rate index differs from percentage-point change. No entity-composition story from numeric rate columns. |
| Bike status: 925 rows with bike ID, range in metres, flags, coordinates/type code; no observation timestamp in this flat input | Spatial snapshot candidate; type/flags are categories, range a measurement. Establish bike-key uniqueness and flag semantics. Coordinates need validation/CRS. | G02 points; C02 valid counts; D01 range distributions; coherent bike profiles. No trip counts, trip duration or temporal change invented from a snapshot. No auxiliary joins. |
| Call centre: timestamp-named column contains 31 distinct date strings | Parsed day resolution, not hour precision. Establish contact grain, duration/score units and date process. | Daily totals/cycles and distributions candidates; no hourly heatmap fabricated from the column name. |
| Supply chain OrderList: one distinct order date | Date role exists; temporal variation is absent in this snapshot. Other quantity/category/geographic meanings still need classification. | Category/distribution/relationship/profile coverage can remain broad. No trend or recurring-cycle view based solely on that date. |
| Denver weather: seven temperature rows | Establish temperature unit, interval-scale semantics and date process. Relative ratios/indexing of Celsius/Fahrenheit temperatures are not meaningful just because division executes. | Short-term plotted observations/distributions, paired high/low values. No annual seasonality inference. |
| Stocks: 152 rows; Sales equals Close on every row | Preserve duplicate-equivalence evidence without assuming identical business meaning. Prices versus traded volume have different temporal operations; establish series/unit basis. | Retain useful multi-measure/time coverage without duplicate views solely from different labels. Price sums are not ordinary period totals. |
| Raw HR: 15,141 entirely empty records and substantial duplicates | Boundary case outside prepared-input ideal. Profile/flag what is present without silent repair or changing the product into a cleaning tool. | Evaluate assumption visibility; do not score all rendered HR charts as valid curated-table coverage. |

## What these cases establish and leave open

They instantiate why the contract needs meaning, scoped operation rules, relationships, time process, support and provenance together. They provide candidate expectations for all seven Few sections and expose legitimate unsupported bindings. They do not test every variant or choose numeric thresholds, formula providers, percentile conventions or layout.

Next validation work should turn documented semantic interpretations into a labelled reference set. Do not use this sample's contradictory formula as the next grilling topic. Continue the generalisable classification work, including the user-confirmed temporal requirements: meaning of absent records, typical recording increment and contextually allowable granularities. Signed composition and percentage-reference defaults remain separate view-policy decisions already noted in the catalogue.
