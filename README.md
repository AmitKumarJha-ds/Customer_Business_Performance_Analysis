# Customer and Business Performance Analytics Decision Support Platform

InsightMart India is a fictional academic case study. The transaction records are from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), covering primarily 2016–2018 in Brazil. They are not Indian transactions. This project is in development; the current milestone validates source intake, not business KPIs.

## Source intake

Place the eight CSVs listed in [`src/audit.py`](src/audit.py) in `data/raw/`. This analysis scope excludes the separate geolocation CSV. Keep raw and processed extracts out of Git. From the repository root, run with Python 3.11 or newer (no third-party packages needed for this check):

```sh
python -m src.audit
```

The audit checks exact ordered headers, CSV record widths, baseline counts, primary keys, and foreign-key coverage. It reads quoted multiline review text as part of a single record and accepts the UTF-8 BOM in the translation file. It produces SHA-256 hashes and aggregate diagnostics, not customer records.

The [verified audit](outputs/summaries/source_audit.json) found that all eight tables matched the expected row counts and passed their primary-key checks. Six required relationships had no orphan rows. The optional translation lookup had 13 product rows with a nonblank source category and no English mapping. Future reports should retain those products via a left join. Reviews had 98,410 distinct review IDs across 99,224 rows; `(review_id, order_id)` was unique.

## Attribution and license

Dataset attribution: Olist, *Brazilian E-Commerce Public Dataset by Olist*, distributed on Kaggle. The upstream dataset license has not yet been independently verified in this environment. The existing [MIT license](LICENSE) covers project code, not the Olist dataset. No source CSVs are distributed here.

## Next milestone

Profile and validate types, dates, numeric ranges, status values, and missingness in the inspection notebook. MySQL import and Power BI Desktop validation remain separate milestones; no database counts, DAX results, or dashboard files have been verified yet.
