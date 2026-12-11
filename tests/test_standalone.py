"""Acceptance tests for the optional DuckDB and Streamlit edition."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StandaloneTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('duckdb'), 'Install requirements-standalone.txt')
    def test_duckdb_matches_published_evidence(self):
        from src.audit import TABLES
        from src.duckdb_validation import reconcile
        raw = ROOT / 'data/raw'
        if not all((raw / spec[0]).is_file() for spec in TABLES.values()):
            self.skipTest('Local Olist source files required')
        expected = json.loads((ROOT / 'outputs/summaries/duckdb_validation.json').read_text())
        self.assertEqual(reconcile(raw), expected)

    @unittest.skipUnless(importlib.util.find_spec('streamlit'), 'Install requirements-standalone.txt')
    def test_dashboard_filters(self):
        from streamlit.testing.v1 import AppTest
        dashboard = AppTest.from_file(str(ROOT / 'app/dashboard.py')).run()
        self.assertFalse(dashboard.exception)
        self.assertEqual(len(dashboard.tabs), 4)
        self.assertEqual(dashboard.metric[0].value, '99,441')
        dashboard.select_slider[0].set_value(('2018-05', '2018-05')).run()
        self.assertFalse(dashboard.exception)
        self.assertTrue(any('6,749 delivered orders' in item.value for item in dashboard.caption))
        dashboard.slider[0].set_value(3).run()
        self.assertFalse(dashboard.exception)
        self.assertEqual(len(dashboard.dataframe[0].value), 3)
        dashboard.multiselect[0].set_value([]).run()
        self.assertFalse(dashboard.exception)
        self.assertTrue(any('Select at least one segment' in item.value for item in dashboard.info))
