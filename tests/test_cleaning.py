import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from src.data_cleaning import clean, typed


class CleaningTests(unittest.TestCase):
    def test_item_types_and_nulls(self):
        source = pd.DataFrame({'shipping_limit_date': ['2017-10-02 10:56:33', pd.NA],
                               'order_item_id': ['1', pd.NA], 'price': ['0.10', pd.NA],
                               'freight_value': ['2', '0.20']}, dtype='string')
        result = typed(source, 'items')
        self.assertEqual(result.price.iloc[0], Decimal('0.10'))
        self.assertEqual(result.shipping_limit_date.iloc[0], pd.Timestamp('2017-10-02 10:56:33'))
        self.assertEqual(str(result.order_item_id.dtype), 'Int64')
        self.assertTrue(result.isna().equals(source.isna()))

    def test_invalid_money_is_not_rounded(self):
        source = pd.DataFrame({'shipping_limit_date': ['2017-10-02 10:56:33'],
                               'order_item_id': ['1'], 'price': ['0.123'],
                               'freight_value': ['0']}, dtype='string')
        with self.assertRaisesRegex(ValueError, 'invalid BRL amount'):
            typed(source, 'items')

    def test_existing_target_and_paths_inside_raw_are_refused(self):
        with TemporaryDirectory() as directory:
            raw = Path(directory) / 'raw'
            raw.mkdir()
            for target in [raw, raw / 'nested']:
                with self.subTest(target=target), self.assertRaises(ValueError):
                    clean(raw, target)
