# KPI dictionary

Currency: BRL, nominal historical amounts. Trends use the order purchase timestamp, grouped by calendar month as supplied (timezone not assumed). The first and last observed months can be partial. A zero denominator returns NULL/blank. Never join raw items, payments, and reviews together: aggregate each separately before combining at order grain.

| KPI | Formula, grain and source | Population, NULLs and limitations |
|---|---|---|
| Total orders | Distinct `orders.order_id` | All statuses by default; status filters apply. Delivered, canceled and unavailable counts use their exact source status codes. |
| Item revenue | Sum `order_items.price` at item grain | Delivered orders by default; never substitute payments. Orders without items add no item revenue and are counted separately. Missing prices are excluded, not imputed. Not profit. |
| Freight value | Sum `order_items.freight_value` at item grain | Same scope as item revenue. Exclude missing values; freight charged is not actual shipping cost. |
| Item plus freight | Item revenue + freight value | Same scope; blank if either component cannot be computed. Not net revenue or payment settlement. |
| Delivered AOV | Delivered item revenue / distinct delivered orders | Includes delivered orders without items in the overall denominator. On product/seller slices, use only delivered orders with matching items and label as sliced item value per order, not full basket value. |
| Unique customers | Distinct `customers.customer_unique_id` joined through `orders.customer_id` | Delivered orders by default. Exclude blank identity; measures observed purchasing identities rather than people or households. |
| Repeat purchase rate | Customers with >1 distinct qualifying order / distinct qualifying customers | Delivered orders in the same selected purchase window; exclude blank identity. Not a lifetime rate. |
| Average delivery days | Mean of `(actual − purchase)` in seconds / 86,400 | Delivered orders with both timestamps and actual ≥ purchase. Include fractional days; expose excluded count. |
| On-time / late rate | Count actual ≤ estimate / eligible orders; count actual > estimate / same denominator | Delivered orders with actual, purchase and estimate available, and actual ≥ purchase. Compare full stored timestamps, including midnight estimates; not an end-of-day promise interpretation. |
| Average review score | Mean `order_reviews.review_score` at review-pair grain | Reviews for delivered orders, valid scores 1–5, no rating imputation. An order with several reviews contributes several records. For delivery comparisons first average reviews per order to give each reviewed order equal weight. Seller/category slices use distinct matching orders and do not imply individual attribution. |
| Payments by method | Sum `order_payments.payment_value` and count payment records by `payment_type` | All statuses by default, joined by order only for order filters. Count payment records, not purchases; multiple methods can occur on one order. |
| MoM item revenue growth | `(current − prior) / prior` over consecutive calendar months | Delivered item revenue. Use a calendar spine, not the previous observed row; missing comparison or zero prior is blank. Flag partial months. |

## RFM contract

Use all delivered orders in the dataset for customers with a nonblank `customer_unique_id`. Set the reference to one calendar day after the latest qualifying purchase date. Recency is whole calendar days since latest purchase (lower is better); frequency is distinct orders; monetary is summed item price in BRL. Aggregate item value per order first. An order with no item rows still contributes to frequency, but zero to monetary; report the number of such orders separately. For each component use `1 + FLOOR(4 * PERCENT_RANK())`, ordered worst to best (recency descending, frequency and monetary ascending). Keep ties together; a component with no variation scores 1 for everyone. Assign segments in order: **Champions** if R/F/M ≥4; **At risk** if R≤2 and F≥3; **Recent one-time** if R≥4 and frequency=1; **Other** otherwise. These are retrospective descriptive segments, not forecasts or profitability estimates.
