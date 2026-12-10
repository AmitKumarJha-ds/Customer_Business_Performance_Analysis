"""Independent standard-library reconciliation of portfolio KPI aggregates."""
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
import unittest

from src.audit import TABLES
from src.inspection import ROOT
from src.metrics import run


def source_rows(raw, table):
    with (raw / TABLES[table][0]).open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


class MetricsTests(unittest.TestCase):
    def test_independent_source_reconciliation(self):
        raw = ROOT / 'data/raw'
        if not all((raw / spec[0]).is_file() for spec in TABLES.values()):
            self.skipTest('Local Olist source files required')
        result, monthly = run(raw)
        orders = list(source_rows(raw, 'orders'))
        delivered = {row['order_id']: row for row in orders if row['order_status'] == 'delivered'}
        self.assertEqual(result['total_orders'], len(orders))
        self.assertEqual(result['delivered_orders'], len(delivered))
        prices = Counter()
        freight = Decimal(0)
        for row in source_rows(raw, 'items'):
            order = delivered.get(row['order_id'])
            if order:
                prices[order['order_purchase_timestamp'][:7]] += Decimal(row['price'])
                freight += Decimal(row['freight_value'])
        self.assertEqual(result['item_revenue_cents'], sum(prices.values()) * 100)
        self.assertEqual(result['freight_cents'], freight * 100)
        self.assertEqual({str(m): v for m, v in monthly.revenue_cents.items()},
                         {m: v * 100 for m, v in prices.items()})
        ids = {row['customer_id']: row['customer_unique_id'] for row in source_rows(raw, 'customers')}
        frequency = Counter(ids[row['customer_id']] for row in delivered.values())
        self.assertEqual(result['repeat_delivered_customers'], sum(n > 1 for n in frequency.values()))
        late = eligible = 0
        for row in delivered.values():
            purchase, actual, estimate = (datetime.fromisoformat(row[k]) if row[k] else None for k in (
                'order_purchase_timestamp', 'order_delivered_customer_date', 'order_estimated_delivery_date'))
            if purchase and actual and estimate and actual >= purchase:
                eligible += 1
                late += actual > estimate
        self.assertEqual((result['delivery_eligible'], result['late_orders']), (eligible, late))
