# Power Query CSV import

This setup uses the verified Python export and does not depend on MySQL being online. M definitions are provided for Power BI Desktop; they have not been executed in this workspace.

Run `python -m src.bi_export --output data/processed/powerbi-v1` unless the package already exists. In Power Query, make a Text parameter `OlistFolder` containing the absolute path to that folder, without a trailing slash. Create a blank query named `ReadOlist` and paste this function into Advanced Editor:

```powerquery
(fileName as text, fieldTypes as list) as table =>
let
    Raw = Csv.Document(File.Contents(OlistFolder & "/" & fileName),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars = true]),
    Selected = Table.SelectColumns(Headers, List.Transform(fieldTypes, each _{0})),
    Blanks = Table.ReplaceValue(Selected, "", null, Replacer.ReplaceValue, Table.ColumnNames(Selected)),
    Typed = Table.TransformColumnTypes(Blanks, fieldTypes, "en-US")
in
    Typed
```

Create seven more blank queries using the names and expressions below. Keep `ReadOlist` as a function, not a loaded table. The explicit field list keeps postal prefixes as text and leaves unused columns out of the model.

### Orders
```powerquery
ReadOlist("orders.csv", {{"order_id", type text}, {"customer_id", type text},
    {"order_status", type text}, {"purchase_date", type date},
    {"delivery_days", type number}, {"delivery_outcome", type text}})
```
### Customers
```powerquery
ReadOlist("customers.csv", {{"customer_id", type text}, {"customer_unique_id", type text},
    {"customer_zip_code_prefix", type text}, {"customer_city", type text}, {"customer_state", type text}})
```
### Items
```powerquery
ReadOlist("items.csv", {{"order_id", type text}, {"order_item_id", Int64.Type},
    {"product_id", type text}, {"seller_id", type text}, {"price", Currency.Type}, {"freight_value", Currency.Type}})
```
### Products
```powerquery
ReadOlist("products.csv", {{"product_id", type text}, {"product_category_name", type text}, {"category_label", type text}})
```
### Sellers
```powerquery
ReadOlist("sellers.csv", {{"seller_id", type text}, {"seller_zip_code_prefix", type text},
    {"seller_city", type text}, {"seller_state", type text}})
```
### Payments
```powerquery
ReadOlist("payments.csv", {{"order_id", type text}, {"payment_sequential", Int64.Type},
    {"payment_type", type text}, {"payment_installments", Int64.Type}, {"payment_value", Currency.Type}})
```
### Reviews
```powerquery
ReadOlist("reviews.csv", {{"review_id", type text}, {"order_id", type text}, {"review_score", Int64.Type}})
```

Apply changes; add the relationships, calendar, and measures from the [model guide](data_model.md). Check these unsliced targets before building visuals:

| Measure | Expected |
|---|---:|
| Total Orders | 99,441 |
| Delivered Orders | 96,478 |
| Item Revenue | BRL 13,221,498.11 |
| Freight | BRL 2,198,275.64 |
| Average Order Value | BRL 137.04 displayed |
| Unique Customers | 93,358 |
| Repeat Purchase Rate | 3.00% displayed |
| Average Review Score | 4.16 displayed |
| Eligible Deliveries | 96,470 |
| Late Delivery Rate | 8.11% displayed |
| On-time Delivery Rate | 91.89% displayed |
| Average Delivery Days | 12.56 displayed |

After the baseline matches, test a single purchase month against the monthly worksheet in `Business_KPI_Summary.xlsx`. A category selection should change item revenue but should not change order-level delivery measures. Keep the resulting import-mode PBIX local because it embeds source-level rows.
