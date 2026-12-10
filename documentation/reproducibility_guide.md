# Reproduce the portfolio

## Python and Excel

Use Python 3.11. Obtain the CSVs from [Olist's official Kaggle data card](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Extract the eight filenames listed by `src/audit.py` to `data/raw/`; the separate geolocation dataset is outside scope. Keep the original archive and do not edit the source files. The published audit includes hashes so you can identify a different source version.

From the repository root in an activated Python environment:

```sh
python -m pip install -r requirements.txt
python -m src.audit
python -m src.inspection
python -m src.data_cleaning --output data/processed/reproduction --report reports/Data_Cleaning_Report_local.xlsx
python -m src.metrics
python -m src.segmentation
python -m src.delivery_analysis
python -m src.operations
python -m src.reporting
python -m unittest discover -s tests -v
jupyter nbconvert --to notebook --execute notebooks/*.ipynb --output-dir /tmp/olist-executed
```

Choose new snapshot/report names when rerunning the cleaning command. Open the `.xlsx` outputs with Excel or another compatible reader. Reports contain aggregates only; monetary columns ending in `_cents` are integer BRL cents, not whole BRL. Workbook KPI amounts and percentages are stored as numeric values; consult the row labels for units.

## MySQL and Power BI

Follow the [MySQL runbook](mysql_import.md) for the fresh-schema import and use the read-only reconciliation before running analysis queries. This path remains unverified on a live MySQL 8 server. The project does not silently substitute SQLite for MySQL.

On Windows, follow the [Power BI Desktop handoff](../dashboard/data_model.md) for the local export, types, relationships, DAX checks, and dashboard layout. The Desktop report is not included. Do not upload row-level data, credentials or an import-mode PBIX embedding transaction data.
