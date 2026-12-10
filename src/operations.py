"""Publish aggregate operational EDA; never export row-level data."""
import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from src.data_cleaning import typed
from src.delivery_analysis import compare
from src.inspection import ROOT, read_source
from src.metrics import run
from src.segmentation import analyze


def summarize(raw):
    orders = typed(read_source(raw, 'orders'), 'orders')
    customers = read_source(raw, 'customers')
    payments = typed(read_source(raw, 'payments'), 'payments')
    delivered = orders.loc[orders.order_status.eq('delivered')]
    geography = delivered.merge(customers, on='customer_id', validate='many_to_one').groupby('customer_state').agg(
        delivered_orders=('order_id', 'nunique'), delivered_customers=('customer_unique_id', 'nunique'))
    payment = payments.groupby('payment_type').agg(
        payment_records=('order_id', 'size'), payment_value_brl=('payment_value', lambda values: values.sum(min_count=1)))
    payment["payment_value_brl"] = payment.payment_value_brl.map(lambda value: float(value) if pd.notna(value) else None)
    installment = payments.groupby(['payment_type', 'payment_installments']).size().rename('payment_records')
    durations = (delivered.order_delivered_customer_date - delivered.order_purchase_timestamp).dt.total_seconds() / 86400
    days = durations.loc[durations.ge(0)].astype(float)
    quartiles = days.quantile([.25, .5, .75])
    upper = quartiles.loc[.75] + 1.5 * (quartiles.loc[.75] - quartiles.loc[.25])
    distribution = pd.DataFrame({'metric': ['valid_orders', 'excluded_orders', 'p25_days', 'median_days', 'p75_days',
                                             'p95_days', 'upper_iqr_fence_days', 'above_upper_fence'],
                                 'value': [len(days), len(delivered) - len(days), *quartiles,
                                           days.quantile(.95), upper, int(days.gt(upper).sum())]})
    metrics, monthly = run(raw)
    segments = analyze(raw)
    reviews = compare(raw)
    kpis = pd.DataFrame([(name, value) for name, value in metrics.items() if not isinstance(value, dict)],
                        columns=['metric', 'value'])
    return {
        'Executive KPIs': kpis,
        'Monthly delivered': monthly.reset_index().assign(month=lambda frame: frame.month.astype(str)),
        'State delivered': geography.reset_index().sort_values('delivered_orders', ascending=False),
        'Payment methods': payment.reset_index().sort_values('payment_records', ascending=False),
        'Installments': installment.reset_index(),
        'Duration distribution': distribution,
        'Order review comparison': pd.DataFrame([reviews[g] | {'group': g} for g in ('on_time', 'late')]),
        'RFM segments': pd.DataFrame(segments['segments']),
    }


def publish(tables, output):
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        for name, frame in tables.items():
            frame.to_excel(writer, sheet_name=name, index=False, freeze_panes=(1, 0))
            sheet = writer.sheets[name]
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                header = column[0]
                header.fill = PatternFill('solid', fgColor='16465A')
                header.font = Font(bold=True, color='FFFFFF')
                sheet.column_dimensions[get_column_letter(header.column)].width = min(
                    48, max(16, max(len(str(cell.value)) for cell in column) + 3))
                if header.value == 'review_coverage':
                    for cell in column[1:]:
                        cell.number_format = '0.00%'
                elif header.value.endswith('_brl'):
                    for cell in column[1:]:
                        cell.number_format = '"BRL "#,##0.00'


if __name__ == '__main__':
    publish(summarize(ROOT / 'data/raw'), ROOT / 'reports/Business_KPI_Summary.xlsx')
