"""Reconcile the Olist Python baseline in a fresh in-memory DuckDB database."""
import json
from pathlib import Path

import duckdb

from src.audit import TABLES, audit
from src.inspection import ROOT


def reconcile(raw: Path):
    source = audit(raw)
    baseline = json.loads((ROOT / 'outputs/summaries/delivered_kpis.json').read_text())
    with duckdb.connect(':memory:') as db:
        counts = {}
        for table, (file, _, _, key) in TABLES.items():
            db.execute(f'CREATE TABLE {table} AS SELECT * FROM read_csv(?, header=true, all_varchar=true, delim=\',\')',
                       [str(raw / file)])
            db.execute(f'ALTER TABLE {table} ADD PRIMARY KEY ({key.replace(" ", ", ")})')
            counts[table] = db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            if counts[table] != source['tables'][table]['rows']:
                raise ValueError(f'{table}: table count differs from audited source')
        query = '''
        WITH delivered AS (SELECT * FROM orders WHERE order_status = 'delivered'),
        item_totals AS (
            SELECT SUM(CAST(price AS DECIMAL(12,2))) * 100 AS revenue,
                   SUM(CAST(freight_value AS DECIMAL(12,2))) * 100 AS freight
            FROM items JOIN delivered USING (order_id)
        ), frequencies AS (
            SELECT customer_unique_id, COUNT(DISTINCT order_id) AS n
            FROM delivered JOIN customers USING (customer_id)
            WHERE customer_unique_id IS NOT NULL GROUP BY customer_unique_id
        ), delivery AS (
            SELECT CAST(order_delivered_customer_date AS TIMESTAMP) AS actual,
                   CAST(order_estimated_delivery_date AS TIMESTAMP) AS estimated
            FROM delivered
            WHERE CAST(order_delivered_customer_date AS TIMESTAMP) >= CAST(order_purchase_timestamp AS TIMESTAMP)
              AND order_estimated_delivery_date IS NOT NULL
        )
        SELECT (SELECT COUNT(*) FROM orders) AS total_orders,
               (SELECT COUNT(*) FROM delivered) AS delivered_orders,
               CAST(revenue AS BIGINT) AS item_revenue_cents, CAST(freight AS BIGINT) AS freight_cents,
               (SELECT COUNT(*) FROM frequencies) AS unique_delivered_customers,
               (SELECT COUNT(*) FROM frequencies WHERE n > 1) AS repeat_delivered_customers,
               (SELECT COUNT(review_score) FROM reviews JOIN delivered USING (order_id)) AS delivered_review_records,
               (SELECT COUNT(*) FROM delivery) AS delivery_eligible,
               (SELECT COUNT(*) FROM delivery WHERE actual > estimated) AS late_orders,
               (SELECT COUNT(*) FROM delivery WHERE actual <= estimated) AS on_time_orders
        FROM item_totals
        '''
        result = db.execute(query)
        actual = dict(zip([column[0] for column in result.description], result.fetchone(), strict=True))
        differences = {key: {'expected': baseline[key], 'actual': value} for key, value in actual.items()
                       if baseline[key] != value}
        if differences:
            raise ValueError(f'DuckDB KPI mismatch: {differences}')
    return {'engine': f'DuckDB {duckdb.__version__}', 'table_counts': counts, 'matched_kpis': actual}


if __name__ == '__main__':
    print(json.dumps(reconcile(ROOT / 'data/raw'), indent=2))
