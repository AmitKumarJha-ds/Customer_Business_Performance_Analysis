# Source data dictionary

CSV inputs use the exact headers below. Types describe cleaned frames; the relational mapping is in the [schema](database_schema.md). ZIP prefixes and identifiers remain text. Raw field blanks are preserved.

## Customers

`olist_customers_dataset.csv` — 99,441 verified rows. Key: `customer_id`.

| Field | Cleaned type |
|---|---|
| `customer_id` | Text |
| `customer_unique_id` | Text |
| `customer_zip_code_prefix` | Text |
| `customer_city` | Text |
| `customer_state` | Text |

## Items

`olist_order_items_dataset.csv` — 112,650 verified rows. Key: `order_id, order_item_id`.

| Field | Cleaned type |
|---|---|
| `order_id` | Text |
| `order_item_id` | Nullable integer |
| `product_id` | Text |
| `seller_id` | Text |
| `shipping_limit_date` | Timestamp, second precision |
| `price` | Decimal BRL, 2 places |
| `freight_value` | Decimal BRL, 2 places |

## Payments

`olist_order_payments_dataset.csv` — 103,886 verified rows. Key: `order_id, payment_sequential`.

| Field | Cleaned type |
|---|---|
| `order_id` | Text |
| `payment_sequential` | Nullable integer |
| `payment_type` | Text |
| `payment_installments` | Nullable integer |
| `payment_value` | Decimal BRL, 2 places |

## Reviews

`olist_order_reviews_dataset.csv` — 99,224 verified rows. Key: `review_id, order_id`.

| Field | Cleaned type |
|---|---|
| `review_id` | Text |
| `order_id` | Text |
| `review_score` | Nullable integer |
| `review_comment_title` | Text |
| `review_comment_message` | Text |
| `review_creation_date` | Timestamp, second precision |
| `review_answer_timestamp` | Timestamp, second precision |

## Orders

`olist_orders_dataset.csv` — 99,441 verified rows. Key: `order_id`.

| Field | Cleaned type |
|---|---|
| `order_id` | Text |
| `customer_id` | Text |
| `order_status` | Text |
| `order_purchase_timestamp` | Timestamp, second precision |
| `order_approved_at` | Timestamp, second precision |
| `order_delivered_carrier_date` | Timestamp, second precision |
| `order_delivered_customer_date` | Timestamp, second precision |
| `order_estimated_delivery_date` | Timestamp, second precision |

## Products

`olist_products_dataset.csv` — 32,951 verified rows. Key: `product_id`.

| Field | Cleaned type |
|---|---|
| `product_id` | Text |
| `product_category_name` | Text |
| `product_name_lenght` | Nullable integer |
| `product_description_lenght` | Nullable integer |
| `product_photos_qty` | Nullable integer |
| `product_weight_g` | Nullable integer |
| `product_length_cm` | Nullable integer |
| `product_height_cm` | Nullable integer |
| `product_width_cm` | Nullable integer |

## Sellers

`olist_sellers_dataset.csv` — 3,095 verified rows. Key: `seller_id`.

| Field | Cleaned type |
|---|---|
| `seller_id` | Text |
| `seller_zip_code_prefix` | Text |
| `seller_city` | Text |
| `seller_state` | Text |

## Translations

`product_category_name_translation.csv` — 71 verified rows. Key: `product_category_name`.

| Field | Cleaned type |
|---|---|
| `product_category_name` | Text |
| `product_category_name_english` | Text |
