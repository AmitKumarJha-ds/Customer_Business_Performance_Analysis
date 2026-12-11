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

Dataset attribution: Olist, *Brazilian E-Commerce Public Dataset by Olist*, distributed on Kaggle. Olist’s official Kaggle data card lists [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): credit the source, link the license, indicate changes, use licensed material noncommercially, and share adaptations under the same license. The existing [MIT license](LICENSE) covers project code, not the Olist dataset. No source CSVs are distributed here.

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

## Portfolio report and handoff

- [Final project report (PDF)](reports/Final_Project_Report.pdf)
- [Power BI Desktop model and page specification](dashboard/data_model.md) · [DAX definitions](dashboard/dax_measures.md)
- [Validation and release status](documentation/validation_status.md)

Rebuild the review comparison and PDF after generating the KPI and segmentation artifacts:

```sh
python -m src.delivery_analysis
python -m src.reporting
```

```mermaid
flowchart LR
    A[Local Olist CSVs] --> B[Source audit and profiling]
    B --> C[Typed cleaning and reload checks]
    C --> D[Python KPIs, RFM and review analysis]
    D --> E[Aggregate Excel, charts and PDF]
    C -. live validation pending .-> F[MySQL schema and analytics]
    C --> G[Local Power BI export]
    F -. optional source .-> H[Power BI Desktop model]
    G -. Desktop validation pending .-> H
```

The [business KPI workbook](reports/Business_KPI_Summary.xlsx) contains monthly performance, state-level delivered counts, payment methods and installments, delivery duration, the review comparison, and RFM. Rebuild it with `python -m src.operations`. See the [data dictionary](documentation/data_dictionary.md) and [full reproducibility guide](documentation/reproducibility_guide.md).

For a short portfolio demo and likely interview questions, see the [recruiter walkthrough](documentation/interview_walkthrough.md).

## Run the verified standalone edition

The standalone edition uses **DuckDB** for SQL reconciliation and **Streamlit** for the interactive dashboard. DuckDB loaded all eight Olist tables and independently matched ten Python KPI aggregates. The dashboard reads published aggregates only: Executive overview, Sales & product, Customers & RFM, and Delivery & reviews. Controls are scoped to their own sections; full-period KPI cards do not change when you filter a chart.

```sh
python -m pip install -r requirements.txt -r requirements-standalone.txt
python -m src.duckdb_validation
python -m streamlit run app/dashboard.py
```

The DuckDB command requires the eight local raw CSVs; viewing the dashboard does not. See [SQL validation evidence](outputs/summaries/duckdb_validation.json) and [release status](documentation/validation_status.md). DuckDB and Streamlit are working alternatives, not a live MySQL import or a Power BI PBIX.
