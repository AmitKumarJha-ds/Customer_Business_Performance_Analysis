"""Profile the verified source locally and publish only aggregate outputs."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from src.audit import TABLES, audit

ROOT = Path(__file__).resolve().parents[1]
DATE_FIELDS = {
    'orders': TABLES['orders'][2].split()[3:],
    'items': ['shipping_limit_date'],
    'reviews': ['review_creation_date', 'review_answer_timestamp'],
}
NUMERIC_FIELDS = {
    'items': ['order_item_id', 'price', 'freight_value'],
    'payments': ['payment_sequential', 'payment_installments', 'payment_value'],
    'reviews': ['review_score'],
    'products': TABLES['products'][2].split()[2:],
}
STATUSES = {
    'approved', 'canceled', 'created', 'delivered', 'invoiced', 'processing', 'shipped', 'unavailable'
}


def read_source(raw, table):
    return pd.read_csv(raw / TABLES[table][0], dtype='string', encoding='utf-8-sig',
                       keep_default_na=False, na_values=[''])


def profile(raw):
    baseline = audit(raw)
    shapes, missing, ranges, dates, categories, flags = [], [], [], [], [], []
    for name in TABLES:
        frame = read_source(raw, name)
        shapes.append((name, len(frame), len(frame.columns), int(frame.duplicated().sum())))
        for field, count in frame.isna().sum().items():
            if count != baseline['tables'][name]['blank_cells'][field]:
                raise ValueError(f'{name}.{field}: parser disagrees with source blank count')
            missing.append((name, field, int(count), count / len(frame)))
        for field in DATE_FIELDS.get(name, []):
            converted = pd.to_datetime(frame[field], format='%Y-%m-%d %H:%M:%S', errors='coerce')
            if (frame[field].notna() & converted.isna()).any():
                raise ValueError(f'{name}.{field}: unparseable nonblank timestamp')
            dates.append((name, field, converted.min(), converted.max()))
        for field in NUMERIC_FIELDS.get(name, []):
            values = pd.to_numeric(frame[field], errors='raise')
            ranges.append((name, field, values.min(), values.median(), values.max(), int(values.lt(0).sum())))
            if field == 'review_score' and not values.isin([1, 2, 3, 4, 5]).all():
                raise ValueError('Review scores must be integers from 1 to 5')
        cat_fields = {'orders': ['order_status'], 'payments': ['payment_type'],
                      'customers': ['customer_state'], 'sellers': ['seller_state']}
        for field in cat_fields.get(name, []):
            for label, count in frame[field].fillna('(blank)').value_counts().items():
                categories.append((name, field, label, int(count)))
        if name == 'orders':
            if not frame['order_status'].isin(STATUSES).all():
                raise ValueError('Unexpected or blank order status')
            actual = frame['order_delivered_customer_date']
            purchase = frame['order_purchase_timestamp']
            flags.extend([
                ('Delivered without actual delivery timestamp', int((frame.order_status.eq('delivered') & actual.isna()).sum())),
                ('Actual delivery earlier than purchase (both present)', int(actual.lt(purchase).sum())),
            ])
    return {
        'Tables': pd.DataFrame(shapes, columns=['Table', 'Rows', 'Columns', 'Duplicate rows']),
        'Missingness': pd.DataFrame(missing, columns=['Table', 'Field', 'Blank cells', 'Blank share']),
        'Numeric ranges': pd.DataFrame(ranges, columns=['Table', 'Field', 'Minimum', 'Median', 'Maximum', 'Negative rows']),
        'Timestamp ranges': pd.DataFrame(dates, columns=['Table', 'Field', 'Earliest', 'Latest']),
        'Categorical counts': pd.DataFrame(categories, columns=['Table', 'Field', 'Value', 'Rows']),
        'Order flags': pd.DataFrame(flags, columns=['Check', 'Rows']),
        'Relationships': pd.DataFrame(baseline['unmatched'].items(), columns=['Relationship', 'Unmatched rows']),
    }


def publish(tables, workbook, figure):
    with pd.ExcelWriter(workbook, engine='openpyxl') as writer:
        for name, frame in tables.items():
            frame.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for cell in sheet[1]:
                cell.fill = PatternFill('solid', fgColor='16465A')
                cell.font = Font(color='FFFFFF', bold=True)
            for i, col in enumerate(sheet.columns, 1):
                sheet.column_dimensions[get_column_letter(i)].width = min(72, max(14, max(len(str(c.value)) for c in col) + 3))
            if name == 'Missingness':
                for cell in sheet['D'][1:]:
                    cell.number_format = '0.00%'
                sheet.conditional_formatting.add(f'D2:D{sheet.max_row}', ColorScaleRule(
                    start_type='min', start_color='FFFFFF', end_type='max', end_color='F7B37B'))
    counts = tables['Tables'].sort_values('Rows')
    fig, ax = plt.subplots(figsize=(10, 5), layout='constrained')
    bars = ax.barh(counts['Table'], counts['Rows'], color='#227F86')
    ax.bar_label(bars, labels=[f'{n:,}' for n in counts['Rows']], padding=5)
    ax.set(xlabel='CSV records (mixed table grains)', title='How large are the eight Olist source tables?', xlim=(0, 132000))
    ax.spines[['top', 'right']].set_visible(False)
    fig.supxlabel('Source: supplied Brazilian E-Commerce Public Dataset by Olist; no status filters.', fontsize=9)
    fig.savefig(figure, dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    publish(profile(ROOT / 'data/raw'), ROOT / 'reports/Data_Quality_Summary.xlsx',
            ROOT / 'outputs/figures/source_table_sizes.png')
