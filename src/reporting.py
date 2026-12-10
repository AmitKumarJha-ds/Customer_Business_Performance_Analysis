"""Build the portfolio PDF from verified aggregate files, not transaction records."""
import json
import textwrap
from datetime import datetime, timezone

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from src.inspection import ROOT


def generate():
    summaries = ROOT / 'outputs/summaries'
    k, s, d = (json.loads((summaries / name).read_text()) for name in
               ('delivered_kpis.json', 'segmentation.json', 'delivery_reviews.json'))
    output = ROOT / 'reports/Final_Project_Report.pdf'
    with PdfPages(output, metadata={'Title': 'Customer and Business Performance Analytics',
                                    'Author': 'Amit Kumar Jha',
                                    'CreationDate': datetime(2026, 12, 10, tzinfo=timezone.utc)}) as pdf:
        def page(number, section, title, paragraphs, image=None):
            fig = plt.figure(figsize=(8.27, 11.69), facecolor='white')
            fig.text(.09, .94, section.upper(), color='#227F86', fontsize=11, weight='bold')
            fig.text(.09, .895, title, color='#16465A', fontsize=22, weight='bold')
            y = .84
            for paragraph in paragraphs:
                lines = textwrap.wrap(paragraph, width=88)
                fig.text(.09, y, '\n'.join(lines), va='top', fontsize=11, linespacing=1.5)
                y -= .021 * len(lines) + .024
            if image:
                ax = fig.add_axes([.065, .105, .87, min(.37, y - .12)])
                ax.imshow(plt.imread(ROOT / 'outputs/figures' / image))
                ax.axis('off')
            fig.text(.09, .052, f'InsightMart India case study  |  Olist, Brazil  |  {number:02d}', color='#526778', fontsize=9)
            pdf.savefig(fig)
            plt.close(fig)
        page(1, 'Executive summary', 'Customer & business performance', [
            'InsightMart India is a fictional academic company. All transaction evidence is from the Brazilian E-Commerce Public Dataset by Olist, primarily covering 2016–2018. These records cannot establish Indian market performance.',
            'Decision question: Which commercial, customer, and operational signals should managers investigate? The project separates order, item, payment and review grains to avoid counting the same transaction multiple times.',
            f"The dataset contains {k['total_orders']:,} orders, of which {k['delivered_orders']:,} were delivered. Delivered item revenue was BRL {k['item_revenue_cents']/100:,.2f}; freight was BRL {k['freight_cents']/100:,.2f} separately. Neither figure measures profit.",
            f"Repeat purchase rate was {k['repeat_purchase_rate']:.2%} within the observed delivered-order window. Late delivery affected {k['late_delivery_rate']:.2%} of eligible delivered orders. Prioritize investigation of delay segments with sufficient order volumes and track review coverage alongside scores."
        ], 'delivered_item_revenue.png')
        page(2, 'Data and controls', 'From CSV to verified measures', [
            'Eight tables passed exact-header, row-count, primary-key and required foreign-key checks. Reviews are keyed by (review_id, order_id), not by review_id alone. The optional Portuguese-to-English lookup missed 13 product rows with nonblank source categories.',
            'Typed cleaning retained every row and every missing value. Monetary fields used fixed decimal precision, timestamps were parsed explicitly, and identifier and ZIP fields stayed text. All 47 fields reconciled on reload and input hashes remained unchanged.',
            'MySQL design uses InnoDB constraints, distinct child tables and exact nominal BRL amounts. Candidate SQL includes quality checks, performance analysis, RFM, calendar trends and BI views. The connector passed client-side conversion checks; live MySQL schema and import execution remain pending.',
            'Python builds the executive KPI baseline independently of MySQL. Separate raw-file calculations reconcile selected counts and monetary aggregates, and segment totals match the baseline.'
        ], 'source_table_sizes.png')
        page(3, 'Product and customers', 'Concentration and repeat behavior', [
            f"Health and beauty led delivered item revenue at BRL {s['top_categories'][0]['item_revenue_cents']/100:,.2f}. The top ten of {s['active_delivered_sellers']:,} delivered-item sellers accounted for {s['top_ten_seller_revenue_cents']/s['delivered_item_revenue_cents']:.2%} of delivered item revenue.",
            f"RFM used {s['rfm_reference_date']} as the reference date. " + '; '.join(f"{r['segment']}: {r['customers']:,}" for r in s['segments']) + '. Segment rules group historical behavior and do not predict churn.',
            'Investigate assortment and delivery issues in high-volume categories. For retention, compare repeat behavior by acquisition cohort before proposing an intervention. Neither intervention effectiveness nor commercial lift was measured.'
        ], 'top_delivered_categories.png')
        page(4, 'Delivery and reporting', 'Evidence, limits and handoff', [
            f"Among {k['delivery_eligible']:,} eligible delivered orders, {k['late_orders']:,} arrived after the stored estimate. {k['delivery_excluded']} orders were excluded because actual delivery was unavailable. Estimates are compared as stored timestamps, not end-of-day promises.",
            f"After averaging review records per order, mean score was {d['late']['mean_score']:.2f}/5 for late orders versus {d['on_time']['mean_score']:.2f}/5 for on-time orders. Review coverage was {d['late']['review_coverage']:.2%} and {d['on_time']['review_coverage']:.2%}, respectively. The difference is descriptive; missing reviews and case mix can bias it.",
            'Power BI handoff includes local input exports, a date dimension design, single-direction relationships, DAX definitions and four page specifications. No PBIX, validated DAX or authentic dashboard screenshots are available in this Linux environment.',
            'The dataset has no cost, traffic, advertising, or demographic fields. Do not infer profit, conversion, ROI, or commercial impact. Reproduce from the supplied Olist CSVs using the commands in README and verify live SQL and DAX before publication.',
            'Attribution: Brazilian E-Commerce Public Dataset by Olist, kaggle.com/datasets/olistbr/brazilian-ecommerce. The official data card lists CC BY-NC-SA 4.0: attribution, noncommercial use and share-alike for adaptations. The MIT license applies to project code only.'
        ])
    return output


if __name__ == '__main__':
    print(generate().relative_to(ROOT))
