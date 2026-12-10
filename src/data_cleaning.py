"""Create a new local, validated snapshot without changing source CSVs."""
import argparse
import re
import tempfile
from decimal import Decimal
from pathlib import Path

import pandas as pd

from src.audit import TABLES, audit
from src.inspection import DATE_FIELDS, NUMERIC_FIELDS, ROOT, read_source

MONEY = {'price', 'freight_value', 'payment_value'}
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'


def typed(frame, table):
    result = frame.copy()
    for field in DATE_FIELDS.get(table, []):
        result[field] = pd.to_datetime(result[field], format=DATE_FORMAT, errors='raise')
    for field in NUMERIC_FIELDS.get(table, []):
        if field in MONEY:
            def money(value):
                if pd.isna(value):
                    return None
                if not re.fullmatch(r'-?\d+(?:\.\d{1,2})?', value):
                    raise ValueError(f'{table}.{field}: invalid BRL amount')
                return Decimal(value).quantize(Decimal('0.01'))
            result[field] = result[field].map(money)
        else:
            result[field] = pd.to_numeric(result[field], errors='raise').astype('Int64')
    return result


def clean(raw, target):
    raw, target = raw.resolve(), target.resolve()
    if target.exists() or raw in target.parents:
        raise ValueError('Output must be a new directory outside the raw directory')
    before = audit(raw)
    target.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
        snapshot = Path(staging) / 'snapshot'
        snapshot.mkdir()
        for table, (filename, _, _, _) in TABLES.items():
            source = read_source(raw, table)
            cleaned = typed(source, table)
            if not source.isna().equals(cleaned.isna()):
                raise ValueError(f'{table}: conversion changed source NULL positions')
            cleaned.to_csv(snapshot / filename, index=False, date_format=DATE_FORMAT)
            reloaded = typed(read_source(snapshot, table), table)
            pd.testing.assert_frame_equal(cleaned, reloaded, check_exact=True)
            for field in source.columns:
                rows.append((table, field, str(cleaned[field].dtype), len(source),
                             int(source[field].isna().sum()), int(reloaded[field].isna().sum())))
        after = audit(snapshot)
        for table in TABLES:
            for field in ('rows', 'columns', 'blank_cells'):
                if before['tables'][table][field] != after['tables'][table][field]:
                    raise ValueError(f'{table}: {field} did not reconcile')
        if before['unmatched'] != after['unmatched'] or before['distinct_review_ids'] != after['distinct_review_ids']:
            raise ValueError('Relationship coverage or review identity changed')
        if audit(raw) != before:
            raise ValueError('Raw files changed during processing')
        if target.exists():
            raise FileExistsError(target)
        snapshot.rename(target)
    return pd.DataFrame(rows, columns=['Table', 'Column', 'Reloaded type', 'Rows', 'Source blanks', 'Reloaded blanks'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='Fresh local folder under data/processed/')
    parser.add_argument('--report', type=Path, help='Optional aggregate Excel reconciliation report')
    args = parser.parse_args()
    if (ROOT / 'data/processed').resolve() not in args.output.resolve().parents:
        parser.error('--output must be under data/processed/')
    if args.report and (args.report.exists() or args.report.suffix != '.xlsx'):
        parser.error('--report must be a new .xlsx file')
    summary = clean(ROOT / 'data/raw', args.output)
    if args.report:
        with pd.ExcelWriter(args.report, engine='openpyxl') as writer:
            summary.to_excel(writer, index=False, sheet_name='Column reconciliation', freeze_panes=(1, 0))
            sheet = writer.sheets['Column reconciliation']
            sheet.auto_filter.ref = sheet.dimensions
            for col, width in zip('ABCDEF', (16, 40, 22, 14, 18, 18)):
                sheet.column_dimensions[col].width = width
    print(summary.to_string(index=False))
