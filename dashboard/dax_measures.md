# DAX measure definitions (desktop validation pending)

Create each definition as a separate measure. Status-qualified measures override an order-status slicer to retain their declared delivered population.

```dax
Total Orders = DISTINCTCOUNT(Orders[order_id])
Delivered Orders = CALCULATE([Total Orders], Orders[order_status] = "delivered")
Item Revenue = CALCULATE(SUM(Items[price]), Orders[order_status] = "delivered")
Freight = CALCULATE(SUM(Items[freight_value]), Orders[order_status] = "delivered")
Average Order Value = DIVIDE([Item Revenue], [Delivered Orders])
Unique Customers =
VAR Ids = CALCULATETABLE(VALUES(Customers[customer_unique_id]), Orders[order_status] = "delivered",
    CROSSFILTER(Customers[customer_id], Orders[customer_id], BOTH))
RETURN COUNTROWS(FILTER(Ids, NOT ISBLANK(Customers[customer_unique_id])))
Repeat Purchase Rate =
VAR People = FILTER(VALUES(Customers[customer_unique_id]), NOT ISBLANK(Customers[customer_unique_id]))
VAR RepeatPeople = COUNTROWS(FILTER(People, [Delivered Orders] > 1))
RETURN DIVIDE(COALESCE(RepeatPeople, 0), [Unique Customers])
Average Review Score = CALCULATE(AVERAGE(Reviews[review_score]), Orders[order_status] = "delivered")
Average Delivery Days = CALCULATE(AVERAGE(Orders[delivery_days]), Orders[order_status] = "delivered")
Eligible Deliveries = CALCULATE([Delivered Orders], Orders[delivery_outcome] IN {"On time", "Late"})
Late Deliveries = CALCULATE([Delivered Orders], Orders[delivery_outcome] = "Late")
On-time Delivery Rate = DIVIDE(CALCULATE([Delivered Orders], Orders[delivery_outcome] = "On time"), [Eligible Deliveries])
Late Delivery Rate = DIVIDE([Late Deliveries], [Eligible Deliveries])
MoM Revenue Growth =
VAR Prior = CALCULATE([Item Revenue], DATEADD('Calendar'[Date], -1, MONTH))
RETURN IF(NOT ISBLANK([Item Revenue]) && NOT ISBLANK(Prior), DIVIDE([Item Revenue] - Prior, Prior))
```

Evaluate MoM on a complete year-month axis and flag boundary months. Confirm no-filter results against the aggregate JSON before publishing. Average Order Value is order-grain; do not use it with category or seller filters. Use an explicitly sliced distinct-item-order denominator for a category-level per-order measure.
