# Customer and Business Performance Analytics Decision Support Platform

InsightMart India is a fictional academic case study. The transaction records are from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), covering primarily 2016–2018 in Brazil. They are not Indian transactions. This project is in development; source intake, profiling, and cleaning are verified, but business KPIs are not yet validated. See the [business brief](documentation/business_context.md) for stakeholders, questions, and hypotheses.

## Source intake

Place the eight CSVs listed in [`src/audit.py`](src/audit.py) in `data/raw/`. This analysis scope excludes the separate geolocation CSV. Keep raw and processed extracts out of Git. From the repository root, run with Python 3.11 or newer (no third-party packages needed for this check):

```sh
python -m src.audit
```

The audit checks exact ordered headers, CSV record widths, baseline counts, primary keys, and foreign-key coverage. It reads quoted multiline review text as part of a single record and accepts the UTF-8 BOM in the translation file. It produces SHA-256 hashes and aggregate diagnostics, not customer records.

The [verified audit](outputs/summaries/source_audit.json) found that all eight tables matched the expected row counts and passed their primary-key checks. Six required relationships had no orphan rows. The optional translation lookup had 13 product rows with a nonblank source category and no English mapping. Future reports should retain those products via a left join. Reviews had 98,410 distinct review IDs across 99,224 rows; `(review_id, order_id)` was unique.

## Attribution and license

Dataset attribution: Olist, *Brazilian E-Commerce Public Dataset by Olist*, distributed on Kaggle. The upstream dataset license has not yet been independently verified in this environment. The existing [MIT license](LICENSE) covers project code, not the Olist dataset. No source CSVs are distributed here.

## Dataset inspection

- [Inspection notebook](notebooks/01_dataset_inspection.ipynb)
- [Data quality workbook](reports/Data_Quality_Summary.xlsx)

![Verified row counts for the eight source tables](outputs/figures/source_table_sizes.png)

In an active Python 3.11 environment, reproduce the inspection and aggregate artifacts with:

```sh
python -m pip install -r requirements.txt
python -m src.inspection
jupyter nbconvert --to notebook --execute notebooks/01_dataset_inspection.ipynb --output-dir /tmp/olist-executed
```

## Cleaning and export

See the [cleaning decisions](documentation/data_cleaning_log.md), [validation notebook](notebooks/02_data_cleaning_validation.ipynb), and [Excel reconciliation report](reports/Data_Cleaning_Report.xlsx). Create a fresh local snapshot (use new output paths if these already exist):

```sh
python -m src.data_cleaning --output data/processed/verified-v2 --report reports/Data_Cleaning_Report_local.xlsx
python -m unittest discover -s tests -v
```

## Next milestone

Build the controlled MySQL importer and reconcile all eight database tables against the source. MySQL import and Power BI Desktop validation remain separate milestones; no database counts, DAX results, or dashboard files have been verified yet.

## KPI and schema design

- [KPI dictionary](documentation/kpi_dictionary.md): populations, grain, missing-value rules, and RFM scoring.
- [Relational model and ER diagram](documentation/database_schema.md) and [MySQL 8 schema](sql/01_database_setup.sql). MySQL execution and import validation remain pending.

## Verified Python KPI baseline

The [exploratory notebook](notebooks/03_exploratory_data_analysis.ipynb) and [findings](documentation/findings_and_recommendations.md) cover delivered sales, repeat orders, and delivery performance. Rebuild the [aggregate results](outputs/summaries/delivered_kpis.json) and monthly chart with `python -m src.metrics`.

![Delivered item revenue by purchase month](outputs/figures/delivered_item_revenue.png)

The [category, seller and RFM notebook](notebooks/04_advanced_customer_business_analysis.ipynb) extends the baseline. Run `python -m src.segmentation` to reproduce the [aggregate results](outputs/summaries/segmentation.json) and [category chart](outputs/figures/top_delivered_categories.png).
