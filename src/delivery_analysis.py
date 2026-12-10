"""Compare reviewed orders by delivery status without weighting repeat reviews."""
import json

import pandas as pd

from src.data_cleaning import typed
from src.inspection import ROOT, read_source


def compare(raw):
    orders = typed(read_source(raw, 'orders'), 'orders')
    reviews = typed(read_source(raw, 'reviews'), 'reviews')
    purchase = orders.order_purchase_timestamp
    actual = orders.order_delivered_customer_date
    estimate = orders.order_estimated_delivery_date
    eligible = orders.order_status.eq('delivered') & actual.ge(purchase) & estimate.notna()
    per_order = reviews.groupby('order_id').review_score.mean()
    sample = orders.loc[eligible, ['order_id']].join(per_order, on='order_id')
    sample['late'] = actual.loc[eligible].gt(estimate.loc[eligible])
    result = {}
    for label, is_late in [('on_time', False), ('late', True)]:
        group = sample.loc[sample.late.eq(is_late)]
        scores = group.review_score.dropna()
        result[label] = dict(eligible_orders=len(group), reviewed_orders=len(scores),
                             review_coverage=len(scores) / len(group),
                             mean_score=float(scores.mean()), median_score=float(scores.median()),
                             std_score=float(scores.std()))
    result['late_minus_on_time_mean'] = result['late']['mean_score'] - result['on_time']['mean_score']
    return result


if __name__ == '__main__':
    result = compare(ROOT / 'data/raw')
    (ROOT / 'outputs/summaries/delivery_reviews.json').write_text(json.dumps(result, indent=2) + '\n')
