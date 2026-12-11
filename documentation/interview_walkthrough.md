# Recruiter demo · five minutes

## 0:00 — Frame the decision

“InsightMart India is a fictional academic case. The evidence is historical Brazilian Olist marketplace data. I wanted to separate commercial scale, repeat purchases, and delivery exceptions so each question used the right denominator.” Open the [portfolio report](../reports/Final_Project_Report.pdf).

## 0:45 — Explain one data quality decision

Open the [quality workbook](../reports/Data_Quality_Summary.xlsx). Explain that 99,224 review rows had only 98,410 distinct `review_id` values, but the review–order pair was unique. Eight orders marked delivered were missing their actual delivery timestamp; those orders still count as delivered but cannot contribute to the delivery-time measures. Show how the [cleaning pipeline](../src/data_cleaning.py) preserves missing positions and tests reloaded values.

## 1:45 — Defend the grain

Point to the [ER diagram](database_schema.md). One order can have several items, payments, or reviews. Joining those child tables directly could multiply rows and inflate sales. The Python baseline sums delivered-order item prices at item grain and counts distinct orders for AOV. BRL 13,221,498.11 is item revenue, not payment settlement or profit; freight is reported separately.

## 2:45 — Explain one decision, not just a number

Open the [findings](findings_and_recommendations.md). Late reviewed orders averaged 2.57/5 versus 4.29/5 for on-time reviewed orders. Multiple reviews were averaged per order first. Review coverage differed between groups and seller, region, or product mix may confound the comparison. Recommend comparing high-volume delivery lanes before deciding where to intervene; do not claim that resolving delays would raise ratings by 1.73 points.

## 3:45 — Show what is reproducible

Open the [reproducibility guide](reproducibility_guide.md). A clean run verifies input hashes, checks counts and keys, reloads the cleaned files, and regenerates the reports. The live MySQL import and Power BI Desktop checks are pending. The portable SQL reconciliation is not live MySQL evidence, and the Power BI handoff is not a completed dashboard.

## Likely follow-ups

- **Why not count `customer_id` for repeat purchases?** It identifies an order-associated customer record. `customer_unique_id` links observed purchases across records.
- **Why are there many RFM customers in Other?** The rules preserve tied frequency ranks instead of arbitrarily splitting customers. The large residual segment is a limitation of the descriptive rules.
- **Why isn't conversion rate in the dashboard plan?** The source has orders, but not visits or sessions. There is no valid denominator.
- **What would you test next?** Compare SQL totals and KPIs in a fresh MySQL 8 schema, then use the [two-case Desktop test](../dashboard/power_query.md#desktop-filter-acceptance-test) to confirm the calendar filters both grains but the product dimension filters only items.
