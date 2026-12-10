import json
import unittest

import pandas as pd

from src.inspection import ROOT
from src.segmentation import analyze, component


class SegmentationTests(unittest.TestCase):
    def test_percent_rank_keeps_ties_and_respects_direction(self):
        self.assertEqual(component(pd.Series([1, 1, 3, 4, 5]), True).tolist(), [1, 1, 3, 4, 5])
        self.assertEqual(component(pd.Series([4, 2, 1]), False).tolist(), [1, 3, 5])
        self.assertEqual(component(pd.Series([3, 3]), True).tolist(), [1, 1])

    def test_segment_totals_reconcile_to_verified_baseline(self):
        raw = ROOT / 'data/raw'
        if not (raw / 'olist_orders_dataset.csv').is_file():
            self.skipTest('Local source files required')
        result = analyze(raw)
        baseline = json.loads((ROOT / 'outputs/summaries/delivered_kpis.json').read_text())
        for field, expected in [('customers', 'unique_delivered_customers'),
                                ('delivered_orders', 'delivered_orders'), ('item_revenue_cents', 'item_revenue_cents')]:
            self.assertEqual(sum(segment[field] for segment in result['segments']), baseline[expected])
