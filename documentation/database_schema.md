# Relational model · MySQL 8

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : customer_id
    ORDERS ||--o{ ITEMS : order_id
    ORDERS ||--o{ PAYMENTS : order_id
    ORDERS ||--o{ REVIEWS : order_id
    PRODUCTS ||--o{ ITEMS : product_id
    SELLERS ||--o{ ITEMS : seller_id
    TRANSLATIONS o|..o{ PRODUCTS : optional_category_lookup
```

| Table | Grain and primary key |
|---|---|
| `customers` | Order-associated customer record, `customer_id`; group by `customer_unique_id` for repeat behavior |
| `orders` | Order, `order_id` |
| `items` | Order line, `(order_id, order_item_id)` |
| `payments` | Payment sequence per order, `(order_id, payment_sequential)` |
| `reviews` | Review-order pair, `(review_id, order_id)` |
| `products` | Product, `product_id` |
| `sellers` | Seller, `seller_id` |
| `translations` | Portuguese category, `product_category_name` |

The six required foreign keys had no orphans in the source audit. The dashed translation relationship is a lookup, not an enforced foreign key: 13 products with nonblank source categories have no match. Use a left join and preserve the Portuguese value. For analytical models, keep separate order, item, payment and review grains and filter child facts one way from orders. Connect a calendar to the purchase date; seller and product filters qualify item rows, not all payments or reviews automatically.

The [DDL](../sql/01_database_setup.sql) uses binary collation for consistent identifier joins, nullable dates and product measurements, and fixed-scale monetary amounts. InnoDB supports foreign-key indexes; explicit secondary indexes support customer identity, category lookup and purchase-date analysis. The DDL is a design artifact until executed against MySQL 8. A fresh schema is required; this script does not drop or truncate anything.
