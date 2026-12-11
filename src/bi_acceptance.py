"""Generate Desktop filter acceptance targets from the local Power BI CSVs."""
import argparse
import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


def acceptance(folder):
    def rows(table):
        with (folder / f'{table}.csv').open(encoding='utf-8', newline='') as stream:
            yield from csv.DictReader(stream)

    month = '2018-05'
    category = 'health_beauty'
    orders = {row['order_id']: row for row in rows('orders') if row['purchase_date'].startswith(month)}
    delivered = {key: row for key, row in orders.items() if row['order_status'] == 'delivered'}
    customer_ids = {row['customer_id']: row['customer_unique_id'] for row in rows('customers')}
    frequencies = Counter(customer_ids[row['customer_id']] for row in delivered.values())
    product_ids = {row['product_id'] for row in rows('products') if row['category_label'] == category}
    outcomes = Counter(row['delivery_outcome'] for row in delivered.values())
    selected_orders = set()
    revenue = freight = category_revenue = 0
    for row in rows('items'):
        if row['order_id'] not in delivered:
            continue
        price = int(Decimal(row['price']) * 100) if row['price'] else 0
        revenue += price
        freight += int(Decimal(row['freight_value']) * 100) if row['freight_value'] else 0
        if row['product_id'] in product_ids:
            category_revenue += price
            selected_orders.add(row['order_id'])
    return {
        'purchase_month': month,
        'month_only': {'total_orders': len(orders), 'delivered_orders': len(delivered),
                       'item_revenue_cents': revenue, 'freight_cents': freight,
                       'unique_customers': len(frequencies), 'repeat_customers': sum(v > 1 for v in frequencies.values()),
                       'late_deliveries': outcomes['Late'], 'eligible_deliveries': outcomes['Late'] + outcomes['On time']},
        'month_and_category': {'category_label': category, 'item_revenue_cents': category_revenue,
                               'delivered_item_orders': len(selected_orders),
                               'unchanged_order_level_metrics': ['total_orders', 'delivered_orders', 'eligible_deliveries', 'late_deliveries']},
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(acceptance(parser.parse_args().folder), indent=2))
