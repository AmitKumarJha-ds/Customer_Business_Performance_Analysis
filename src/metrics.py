"""Compute delivered KPIs without joining together child facts."""
import json

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from src.data_cleaning import typed
from src.inspection import ROOT, read_source


def measure(orders, items, customers, reviews):
    delivered = orders.loc[orders.order_status.eq('delivered')].copy()
    order_ids = delivered.order_id
    delivered_items = items.loc[items.order_id.isin(order_ids)].copy()
    delivered_items['price_cents'] = delivered_items.price.map(lambda x: int(x * 100) if pd.notna(x) else pd.NA).astype('Int64')
    delivered_items['freight_cents'] = delivered_items.freight_value.map(lambda x: int(x * 100) if pd.notna(x) else pd.NA).astype('Int64')
    people = delivered.merge(customers[['customer_id', 'customer_unique_id']], on='customer_id', validate='many_to_one')
    frequency = people.groupby('customer_unique_id').order_id.nunique()
    purchase = delivered.order_purchase_timestamp
    actual = delivered.order_delivered_customer_date
    estimate = delivered.order_estimated_delivery_date
    duration = (actual - purchase).dt.total_seconds().where(actual.ge(purchase)) / 86400
    eligible = duration.notna() & estimate.notna()
    late = int((eligible & actual.gt(estimate)).sum())
    on_time = int((eligible & actual.le(estimate)).sum())
    ratings = reviews.loc[reviews.order_id.isin(order_ids), 'review_score'].dropna()
    delivered['month'] = purchase.dt.to_period('M')
    months = delivered[['order_id', 'month']].merge(
        delivered_items[['order_id', 'price_cents']], on='order_id', how='left', validate='one_to_many')
    monthly = months.groupby('month').agg(orders=('order_id', 'nunique'), revenue_cents=('price_cents', lambda x: x.sum(min_count=1)))
    revenue = delivered_items.price_cents.sum(min_count=1)
    freight = delivered_items.freight_cents.sum(min_count=1)
    result = dict(
        total_orders=int(orders.order_id.nunique()), delivered_orders=int(order_ids.nunique()),
        order_status_counts={str(k): int(v) for k, v in orders.order_status.value_counts().items()},
        delivered_orders_without_items=int((~order_ids.isin(delivered_items.order_id)).sum()),
        item_revenue_cents=int(revenue) if pd.notna(revenue) else None,
        freight_cents=int(freight) if pd.notna(freight) else None,
        delivered_aov_brl=float(revenue) / 100 / len(delivered) if len(delivered) and pd.notna(revenue) else None,
        unique_delivered_customers=len(frequency), repeat_delivered_customers=int(frequency.gt(1).sum()),
        repeat_purchase_rate=float(frequency.gt(1).mean()) if len(frequency) else None,
        duration_eligible=int(duration.notna().sum()), duration_excluded=int(duration.isna().sum()),
        average_delivery_days=float(duration.mean()) if duration.notna().any() else None,
        delivery_eligible=int(eligible.sum()), delivery_excluded=int((~eligible).sum()),
        late_orders=late, on_time_orders=on_time, late_delivery_rate=late / int(eligible.sum()) if eligible.any() else None,
        on_time_delivery_rate=on_time / int(eligible.sum()) if eligible.any() else None,
        delivered_review_records=len(ratings), average_delivered_review_score=float(ratings.mean()) if len(ratings) else None,
    )
    assert result['delivery_eligible'] == late + on_time
    if pd.notna(revenue):
        assert monthly.revenue_cents.sum() == revenue
    return result, monthly


def run(raw):
    return measure(*(typed(read_source(raw, table), table) for table in ('orders', 'items', 'customers', 'reviews')))


def publish(result, months):
    path = ROOT / 'outputs/summaries/delivered_kpis.json'
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    plot = months.copy()
    plot.index = plot.index.to_timestamp()
    fig, ax = plt.subplots(figsize=(10, 4.5), layout='constrained')
    ax.plot(plot.index, plot.revenue_cents / 100 / 1000, color='#227F86', linewidth=2.5, marker='o', markersize=3)
    ax.set(title='Delivered item revenue by purchase month', ylabel='Item revenue (BRL thousands)', xlabel='Purchase month')
    ax.spines[['right', 'top']].set_visible(False)
    ax.grid(axis='y', alpha=0.2)
    fig.supxlabel('Source: Olist (Brazil). Observed purchase months only; boundary months may be partial.', fontsize=9)
    fig.savefig(ROOT / 'outputs/figures/delivered_item_revenue.png', dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    publish(*run(ROOT / 'data/raw'))
