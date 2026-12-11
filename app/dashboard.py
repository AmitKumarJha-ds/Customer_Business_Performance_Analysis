"""Standalone aggregate-only Streamlit dashboard for the Olist portfolio."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / 'outputs/summaries'


def load(name):
    return json.loads((SUMMARY / f'{name}.json').read_text(encoding='utf-8'))


def brl(cents):
    return f'BRL {cents / 100:,.2f}'


st.set_page_config(page_title='InsightMart | Olist Analytics', page_icon='📊', layout='wide')
st.caption('INSIGHTMART INDIA  /  DECISION SUPPORT CASE STUDY')
st.title('Customer & business performance')
st.markdown('Historical marketplace performance using **Brazilian Olist transactions**. '
            'InsightMart India is fictional; amounts are in BRL.')
kpi = load('delivered_kpis')
segments = load('segmentation')
delivery = load('delivery_reviews')
book = ROOT / 'reports/Business_KPI_Summary.xlsx'

with st.sidebar:
    st.header('About this dashboard')
    st.write('Eight audited datasets · 2016–2018 · Brazil')
    st.markdown('[Olist data card](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · '
                '[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)')
    st.caption('Only aggregate data is loaded. Each chart control is local to its section. '
               'Headline metrics summarize the full observation window.')
    st.download_button('Download portfolio report', (ROOT / 'reports/Final_Project_Report.pdf').read_bytes(),
                       'Final_Project_Report.pdf', 'application/pdf')

overview, products, customers, operations = st.tabs(['Executive overview', 'Sales & product', 'Customers & RFM', 'Delivery & reviews'])
with overview:
    columns = st.columns(4)
    for col, label, value in zip(columns, ['Total orders', 'Delivered orders', 'Delivered item revenue', 'Late delivery rate'],
                                 [f"{kpi['total_orders']:,}", f"{kpi['delivered_orders']:,}",
                                  brl(kpi['item_revenue_cents']), f"{kpi['late_delivery_rate']:.2%}"]):
        col.metric(label, value, border=True)
    st.subheader('Monthly delivered performance')
    monthly = pd.read_excel(book, sheet_name='Monthly delivered')
    first, last = monthly.month.iloc[[0, -1]]
    start, end = st.select_slider('Purchase-month range', options=monthly.month.tolist(), value=(first, last))
    view = monthly.loc[monthly.month.between(start, end)].assign(item_revenue_brl=lambda df: df.revenue_cents / 100)
    st.line_chart(view, x='month', y='item_revenue_brl', color='#227F86')
    st.caption(f"Selected range: {view.orders.sum():,} delivered orders · {brl(view.revenue_cents.sum())} item revenue. "
               'The first and last recorded months may be partial. Freight is excluded.')
    st.download_button('Download selected monthly aggregates', view.to_csv(index=False), 'monthly_delivered.csv', 'text/csv')
with products:
    left, right = st.columns(2)
    left.metric('Delivered freight', brl(kpi['freight_cents']), border=True)
    right.metric('Delivered item AOV', f"BRL {kpi['delivered_aov_brl']:,.2f}", border=True)
    st.subheader('Leading product categories')
    top = pd.DataFrame(segments['top_categories'])
    n = st.slider('Categories to display', 3, 10, 5)
    view = top.head(n).assign(category=lambda df: df.label.str.replace('_', ' '), revenue_brl=lambda df: df.item_revenue_cents / 100)
    st.dataframe(view[['category', 'revenue_brl', 'distinct_orders']], hide_index=True,
                 column_config={'revenue_brl': st.column_config.NumberColumn('Item revenue (BRL)', format='%.2f'),
                                'distinct_orders': st.column_config.NumberColumn('Distinct delivered orders')})
    st.info(f"Top ten of {segments['active_delivered_sellers']:,} active delivered-item sellers accounted for "
            f"{segments['top_ten_seller_revenue_cents'] / kpi['item_revenue_cents']:.2%} of delivered item revenue.")
    st.caption('One order can span multiple categories. Item revenue and freight are not profit.')
with customers:
    left, right = st.columns(2)
    left.metric('Unique delivered customers', f"{kpi['unique_delivered_customers']:,}", border=True)
    right.metric('Repeat purchase rate', f"{kpi['repeat_purchase_rate']:.2%}", border=True)
    st.subheader('Retrospective RFM segments')
    frame = pd.DataFrame(segments['segments'])
    chosen = st.multiselect('Segments to display', frame.segment.tolist(), default=frame.segment.tolist())
    if chosen:
        filtered = frame.loc[frame.segment.isin(chosen)]
        st.bar_chart(filtered, x='segment', y='customers', color='#227F86')
        st.dataframe(filtered.assign(item_revenue_brl=filtered.item_revenue_cents / 100).drop(columns='item_revenue_cents'), hide_index=True)
    else:
        st.info('Select at least one segment to display results.')
    st.caption(f"Reference date: {segments['rfm_reference_date']}. These are historical behaviors, not churn predictions.")
with operations:
    cols = st.columns(3)
    cols[0].metric('Eligible deliveries', f"{kpi['delivery_eligible']:,}", border=True)
    cols[1].metric('Average delivery days', f"{kpi['average_delivery_days']:.2f}", border=True)
    cols[2].metric('Missing actual delivery', kpi['delivery_excluded'], border=True)
    st.subheader('Reviewed orders by delivery outcome')
    groups = pd.DataFrame([delivery['on_time'] | {'outcome': 'On time'}, delivery['late'] | {'outcome': 'Late'}])
    groups['review_coverage_pct'] = groups.review_coverage * 100
    st.dataframe(groups[['outcome', 'reviewed_orders', 'review_coverage_pct', 'mean_score', 'median_score']], hide_index=True,
                 column_config={'review_coverage_pct': st.column_config.NumberColumn('Review coverage (%)', format='%.2f'),
                                'mean_score': st.column_config.NumberColumn('Mean score (/5)', format='%.2f')})
    st.warning('The score gap is descriptive. Review coverage differs, and customer, seller or product mix may confound the comparison.')
