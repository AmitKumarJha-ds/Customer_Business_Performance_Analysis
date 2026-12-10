"""Delivered category performance and retrospective RFM; publish aggregates only."""
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from src.data_cleaning import typed
from src.inspection import ROOT, read_source


def component(values, ascending):
    # SQL PERCENT_RANK uses ordinary rank (ties share the first rank).
    return (1 + (4 * (values.rank(method='min', ascending=ascending) - 1)
                 // max(len(values) - 1, 1))).astype('int64')


def analyze(raw):
    orders = typed(read_source(raw, 'orders'), 'orders')
    orders = orders.loc[orders.order_status.eq('delivered')]
    items = typed(read_source(raw, 'items'), 'items')
    items = items.loc[items.order_id.isin(orders.order_id)].copy()
    items['cents'] = items.price.map(lambda value: int(value * 100) if pd.notna(value) else pd.NA).astype('Int64')
    products = read_source(raw, 'products')[['product_id', 'product_category_name']]
    translations = read_source(raw, 'translations')
    category = items.merge(products, on='product_id', validate='many_to_one').merge(
        translations, on='product_category_name', how='left', validate='many_to_one')
    category['label'] = category.product_category_name_english.fillna(
        ('Untranslated: ' + category.product_category_name).fillna('Unknown'))
    categories = category.groupby('label').agg(
        item_revenue_cents=('cents', 'sum'), distinct_orders=('order_id', 'nunique'))
    sellers = items.groupby('seller_id').agg(item_revenue_cents=('cents', 'sum'), distinct_orders=('order_id', 'nunique'))
    customer_map = read_source(raw, 'customers')[['customer_id', 'customer_unique_id']]
    order_totals = items.groupby('order_id').cents.sum(min_count=1).rename('cents')
    purchase = orders[['order_id', 'customer_id', 'order_purchase_timestamp']].join(order_totals, on='order_id')
    purchase['cents'] = purchase.cents.fillna(0)
    purchase = purchase.merge(customer_map, on='customer_id', validate='many_to_one').dropna(subset=['customer_unique_id'])
    reference = purchase.order_purchase_timestamp.max().normalize() + pd.Timedelta(days=1)
    rfm = purchase.groupby('customer_unique_id').agg(
        latest=('order_purchase_timestamp', 'max'), frequency=('order_id', 'nunique'), monetary=('cents', 'sum'))
    r = component((reference - rfm.latest.dt.normalize()).dt.days, ascending=False)
    f = component(rfm.frequency, ascending=True)
    m = component(rfm.monetary, ascending=True)
    rfm['segment'] = 'Other'
    rfm.loc[(r >= 4) & (rfm.frequency == 1), 'segment'] = 'Recent one-time'
    rfm.loc[(r <= 2) & (f >= 3), 'segment'] = 'At risk'
    rfm.loc[(r >= 4) & (f >= 4) & (m >= 4), 'segment'] = 'Champions'
    segments = rfm.groupby('segment').agg(customers=('frequency', 'size'),
                                         delivered_orders=('frequency', 'sum'), item_revenue_cents=('monetary', 'sum'))
    total = int(items.cents.sum())
    assert total == categories.item_revenue_cents.sum() == sellers.item_revenue_cents.sum()
    assert segments.item_revenue_cents.sum() == purchase.cents.sum()
    assert segments.delivered_orders.sum() == len(purchase)
    return {
        'rfm_reference_date': str(reference.date()), 'segments': segments.reset_index().to_dict('records'),
        'top_categories': categories.reset_index().sort_values(['item_revenue_cents', 'label'], ascending=[False, True]).head(10).to_dict('records'),
        'active_delivered_sellers': len(sellers),
        'top_ten_seller_revenue_cents': int(sellers.item_revenue_cents.nlargest(10).sum()),
        'delivered_item_revenue_cents': total,
    }


def chart(result):
    top = pd.DataFrame(result['top_categories']).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.5), layout='constrained')
    ax.barh(top.label.str.replace('_', ' '), top.item_revenue_cents / 100000, color='#227F86')
    ax.set(title='Which categories led delivered item revenue?', xlabel='Item revenue (BRL thousands)')
    ax.spines[['top', 'right']].set_visible(False)
    fig.supxlabel('Source: Olist, Brazil. Delivered order items only; freight excluded.', fontsize=9)
    fig.savefig(ROOT / 'outputs/figures/top_delivered_categories.png', dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    result = analyze(ROOT / 'data/raw')
    chart(result)
    (ROOT / 'outputs/summaries/segmentation.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
