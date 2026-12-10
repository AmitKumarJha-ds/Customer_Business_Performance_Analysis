# Verified Python baseline · Brazilian Olist records

Source: [aggregate KPI output](../outputs/summaries/delivered_kpis.json), with calculation rules in the [KPI dictionary](kpi_dictionary.md). Results are historical and descriptive; they are not a forecast or evidence about InsightMart India.

| Question | Result | Decision and limitation |
|---|---|---|
| What is the scale of delivered commerce? | 96,478 of 99,441 orders were delivered. Delivered item revenue was BRL 13,221,498.11, freight was BRL 2,198,275.64, and item AOV was BRL 137.04. | Track freight separately and use the [monthly chart](../outputs/figures/delivered_item_revenue.png) to select months for investigation. Neither item sales nor freight is profit; boundary months may be partial. |
| How often did customers buy again? | 2,801 of 93,358 observed delivered purchasing identities placed more than one delivered order (3.00%). | Compare repeat rates by acquisition cohort before choosing a retention intervention. The observation window does not capture lifetime purchases. |
| How common were delivery delays? | 7,826 of 96,470 eligible delivered orders arrived late (8.11%); eight delivered orders were excluded for missing actual delivery timestamps. | Prioritize delivery diagnostics on lanes or sellers with adequate volumes. Compare full stored timestamps rather than assuming estimates are end-of-day promises. |
| How did delivered orders score? | Mean score was 4.16/5 across 96,361 review records on delivered orders. | Use ratings alongside coverage and operational measures. Review availability may be selective and the mean gives each review record, not each order, equal weight. |

These figures are not yet reconciled against a live MySQL server or DAX. No intervention or commercial improvement was measured.

## Category, seller and RFM follow-up

Source: [segment and concentration aggregates](../outputs/summaries/segmentation.json) and [category chart](../outputs/figures/top_delivered_categories.png).

- **Category:** Health and beauty led delivered item revenue at **BRL 1,233,131.72** across **8,647 distinct orders**. Investigate assortment and delivery outcomes for high-revenue categories before reallocating resources. An order can appear in more than one category; category order counts are not additive.
- **Seller concentration:** The top ten of **2,970 sellers with delivered items** accounted for **BRL 1,754,800.00**, about **13.27%** of delivered item revenue. Review exposure by seller and product category together; a revenue ranking does not show seller profitability or service quality.
- **RFM:** Using **2018-08-30** as the reference date, the rules identified **22,416 Recent one-time**, **1,266 At risk**, **493 Champions**, and **69,183 Other** customers. Use these groups to frame a retrospective retention analysis, not as present-day outreach lists. The large Other segment and many tied frequencies limit the granularity of these rules. “At risk” is a descriptive label, not a validated churn prediction.

## Delivery and review comparison

In the [order-level comparison](../outputs/summaries/delivery_reviews.json), late reviewed orders averaged **2.57/5** versus **4.29/5** for on-time reviewed orders, a difference of **−1.73 points**. Medians were 2 and 5, respectively. Review coverage was **97.89%** among 7,826 eligible late orders and **99.46%** among 88,644 eligible on-time orders. Multiple review records were averaged per order first. These are descriptive differences for the observed dataset, not a causal estimate. Investigate seller, region, time, and product mix before attributing the gap to delivery alone.

## Delivery duration outliers

In the [business KPI workbook](../reports/Business_KPI_Summary.xlsx), the median purchase-to-delivery duration was **10.22 days** across **96,470** eligible delivered orders; the 95th percentile was **29.27 days**. The descriptive 1.5×IQR upper fence flagged **4,896 orders** above **29.15 days**. No orders were removed on that basis. Investigate the long tail by date, state, and seller before treating the fence as a service-level target.
