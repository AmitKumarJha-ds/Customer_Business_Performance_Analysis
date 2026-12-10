"""Check the eight-file Olist portfolio scope without printing source records."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

# Filename suffix, baseline count, ordered columns, primary-key columns.
TABLES = {
    'customers': ('olist_customers_dataset.csv', 99441, 'customer_id customer_unique_id customer_zip_code_prefix customer_city customer_state', 'customer_id'),
    'items': ('olist_order_items_dataset.csv', 112650, 'order_id order_item_id product_id seller_id shipping_limit_date price freight_value', 'order_id order_item_id'),
    'payments': ('olist_order_payments_dataset.csv', 103886, 'order_id payment_sequential payment_type payment_installments payment_value', 'order_id payment_sequential'),
    'reviews': ('olist_order_reviews_dataset.csv', 99224, 'review_id order_id review_score review_comment_title review_comment_message review_creation_date review_answer_timestamp', 'review_id order_id'),
    'orders': ('olist_orders_dataset.csv', 99441, 'order_id customer_id order_status order_purchase_timestamp order_approved_at order_delivered_carrier_date order_delivered_customer_date order_estimated_delivery_date', 'order_id'),
    'products': ('olist_products_dataset.csv', 32951, 'product_id product_category_name product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm', 'product_id'),
    'sellers': ('olist_sellers_dataset.csv', 3095, 'seller_id seller_zip_code_prefix seller_city seller_state', 'seller_id'),
    'translations': ('product_category_name_translation.csv', 71, 'product_category_name product_category_name_english', 'product_category_name'),
}
LINKS = (
    ('orders', 'customer_id', 'customers'), ('items', 'order_id', 'orders'),
    ('items', 'product_id', 'products'), ('items', 'seller_id', 'sellers'),
    ('payments', 'order_id', 'orders'), ('reviews', 'order_id', 'orders'),
    ('products', 'product_category_name', 'translations'),
)


def audit(raw):
    report, rows_by_table, keys_by_table = {}, {}, {}
    for table, (filename, baseline, header, pk) in TABLES.items():
        path = raw / filename
        columns = header.split()
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != columns:
                raise ValueError(f'{filename}: unexpected header or column order')
            rows = []
            for row in reader:
                if len(row) != len(columns):
                    raise ValueError(f'{filename}: wrong field count at physical line {reader.line_num}')
                rows.append(tuple(row))
        indices = [columns.index(key) for key in pk.split()]
        keys = {tuple(row[i] for i in indices) for row in rows}
        if len(rows) != baseline or len(keys) != len(rows) or any('' in key for key in keys):
            raise ValueError(f'{filename}: baseline row count or primary key check failed')
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        report[table] = dict(rows=len(rows), columns=len(columns), sha256=digest,
                             blank_cells={col: sum(row[i] == '' for row in rows) for i, col in enumerate(columns)})
        rows_by_table[table], keys_by_table[table] = rows, keys
    unmatched = {}
    for child, field, parent in LINKS:
        index = TABLES[child][2].split().index(field)
        missing = sum((row[index],) not in keys_by_table[parent] for row in rows_by_table[child]
                      if child != 'products' or row[index] != '')
        unmatched[f'{child}.{field} -> {parent}'] = missing
        if missing and child != 'products':
            raise ValueError(f'{child}.{field}: {missing} missing parent matches in {parent}')
    review_ids = len({row[0] for row in rows_by_table['reviews']})
    return dict(tables=report, unmatched=unmatched, distinct_review_ids=review_ids)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=Path(__file__).resolve().parents[1] / 'data' / 'raw')
    print(json.dumps(audit(parser.parse_args().raw), indent=2))
