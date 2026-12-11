# Power BI Desktop handoff

No PBIX or dashboard screenshots exist. The CSV package and model instructions are ready for desktop implementation; DAX has not run in this environment.

1. From the repo root, generate local inputs: `python -m src.bi_export --output data/processed/powerbi-v1`. Keep these CSVs and any unreviewed import-mode PBIX private: they contain row-level records, even without review text. Use the MySQL views only after the database import has been validated.
2. Import seven CSVs as `Orders`, `Items`, `Customers`, `Products`, `Sellers`, `Payments`, and `Reviews` (translation already appears as `Products[category_label]`). Assign ID and ZIP fields Text, BRL amounts Fixed decimal, timestamp fields Date/Time, `purchase_date` Date, `delivery_days` Decimal, and scores Whole Number. Disable automatic relationship creation.
3. Add the relationships below, all active and single direction, from the `1` side to `*`. `Customers` uses `customer_id`, not `customer_unique_id`, for its relationship. Do not connect review or payment records directly to item records.

| 1 side | * side | Column |
|---|---|---|
| Calendar | Orders | Date → purchase_date |
| Customers | Orders | customer_id |
| Orders | Items | order_id |
| Orders | Payments | order_id |
| Orders | Reviews | order_id |
| Products | Items | product_id |
| Sellers | Items | seller_id |

Create `Calendar = CALENDAR(MIN(Orders[purchase_date]), MAX(Orders[purchase_date]))`, mark `Calendar[Date]` as the date-table column, and sort month labels by year-month. Add the [measures](dax_measures.md). Check them with no slicers against the [Python baseline](../outputs/summaries/delivered_kpis.json). Verify date filtering crosses fact tables; product/seller filters affect item metrics only. Do not use product/seller slicers on pages presenting order-grain rates.

## Page specification

1. **Executive Overview:** Order, revenue, freight, delivered AOV, and late-rate cards; monthly revenue trend; purchase date slicer. Note the Brazilian source and BRL.
2. **Sales & Product:** Category and seller revenue, item orders, product mix and MoM trend. Restrict interactions to item measures and show category order-count nonadditivity in tooltips.
3. **Customer & RFM:** Unique delivered and repeat rate cards; optional static segment chart from the aggregate JSON on a disconnected table. Fixed RFM observation date is 2018-08-30 and must not react to date slicers.
4. **Delivery & Satisfaction:** Late rates, average days and average review score; state/date filters. Show eligible and excluded counts. Use the published reviewed-order comparison as a separate static insight, not as a replacement for the review-record KPI.

Use navy headings, teal for baseline, orange for delayed orders, and consistent accessible labels. On Desktop validate slicers, tooltip denominators, and relationship interactions; capture only genuine, non-identifying screenshots. Do not commit a PBIX embedding source rows under the current data policy.

For copy-ready CSV queries and unsliced acceptance targets, see the [Power Query setup](power_query.md).

### Apply the report theme

In Desktop, choose **View → Themes → Browse for themes** and select [`InsightMart_Olist.theme.json`](InsightMart_Olist.theme.json). Assign teal to on-time and burnt orange to late explicitly; a theme palette alone does not guarantee stable category colors across visuals. Show outcome names or values alongside color. Use the subtitle **Brazilian Olist transactions · BRL** on the executive page to distinguish the data from the fictional company. Desktop import of the theme remains unverified here.
