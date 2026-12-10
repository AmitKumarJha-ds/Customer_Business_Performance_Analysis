"""Build an ignored CSV package for Power BI Desktop, without free-text reviews."""
import argparse
from pathlib import Path

from src.audit import audit
from src.data_cleaning import typed
from src.inspection import ROOT, read_source


def export(raw, output):
    audit(raw)
    output.mkdir(parents=True, exist_ok=False)
    for table in ('orders', 'customers', 'items', 'products', 'sellers', 'translations', 'payments', 'reviews'):
        data = typed(read_source(raw, table), table)
        if table == 'reviews':
            data = data[['review_id', 'order_id', 'review_score']]
        elif table == 'orders':
            actual, purchase, estimated = (data[name] for name in ('order_delivered_customer_date',
                                        'order_purchase_timestamp', 'order_estimated_delivery_date'))
            valid = data.order_status.eq('delivered') & actual.ge(purchase)
            data['purchase_date'] = purchase.dt.date
            data['delivery_days'] = ((actual - purchase).dt.total_seconds() / 86400).where(valid)
            data['delivery_outcome'] = 'On time'
            data.loc[actual.gt(estimated), 'delivery_outcome'] = 'Late'
            data['delivery_outcome'] = data.delivery_outcome.where(valid & estimated.notna())
        elif table == 'products':
            data = data.merge(read_source(raw, 'translations'), on='product_category_name', how='left', validate='many_to_one')
            data['category_label'] = data.product_category_name_english.fillna(
                ('Untranslated: ' + data.product_category_name).fillna('Unknown'))
        data.to_csv(output / f'{table}.csv', index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if (ROOT / 'data/processed').resolve() not in args.output.resolve().parents:
        parser.error('Use a fresh directory under data/processed/')
    export(ROOT / 'data/raw', args.output)
