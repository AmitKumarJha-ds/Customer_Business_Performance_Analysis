# Business brief · InsightMart India

InsightMart India is a fictional portfolio case study. Its decision questions are evaluated using historical Brazilian Olist records; they do not describe Indian customers, sales, or market conditions.

| Stakeholder | Decision question | Evidence planned |
|---|---|---|
| Commercial lead | Which categories contribute most to item sales, and how stable is that contribution by month? | Delivered item revenue, order counts, and category shares in BRL |
| Customer lead | How common are repeat purchases, and which historical customer groups merit follow-up? | Distinct customer identities, repeat rate, and RFM segments within the observation window |
| Operations lead | Where should delivery exceptions be investigated first? | Eligible late delivery counts and rates, with denominator sizes |
| Customer service lead | Are delayed orders associated with lower ratings? | Order-level comparison using a documented review aggregation rule and cohort counts |

## Hypotheses to test, not findings

- Orders arriving after their estimated delivery date may have lower review scores. Missing reviews, case mix, and seller differences can bias the observed association; it will not establish causality.
- A small share of customers may account for a disproportionately large share of item revenue. Customer identity uses `customer_unique_id`; this historical window may miss purchases outside the dataset.

## Boundaries

Item price, freight, and payments are separate measures. The data lacks costs, advertising spend, traffic, and demographics; it cannot establish profit, advertising ROI, acquisition cost, conversion, or age/gender segments. The portfolio should publish aggregates, not source records or customer-level exports.
