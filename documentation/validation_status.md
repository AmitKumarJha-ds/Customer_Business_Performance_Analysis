# Validation and release status

| Deliverable | Status |
|---|---|
| Source dataset | Eight supplied CSVs audited. Olist's official Kaggle data card confirms CC BY-NC-SA 4.0; project source code remains MIT. |
| Inspection and cleaning | Both notebooks executed. Source hashes, table counts, keys, and 47 column blank counts reconciled. Data quality and cleaning workbooks reopened successfully. |
| Analytics | Notebooks 03 and 04 executed. Python KPI baseline and RFM totals reconciled. Review comparison uses one score per reviewed order and exposes coverage. Operational EDA includes state, payments, installments, and delivery-duration outlier flags. |
| Publications | Aggregate JSON, three PNG charts, Excel inspection, cleaning and business KPI reports, and a four-page portfolio PDF. No raw or processed CSVs in Git. |
| MySQL database and SQL | Candidate schema, importer and analytical scripts. Portable constraint and client parameter checks are not a MySQL import. Run SQL 01 in a fresh schema, execute the controlled importer, and verify SQL 02–07 on MySQL 8 before claiming validation. |
| Power BI | Local eight-table export verified by Python. Model, page design and DAX are a desktop handoff, not a PBIX or a validated dashboard. Verify types, relationships, interactions and KPI parity on Windows before capturing authentic screenshots. |

The project is not fully complete under the original acceptance criteria: live MySQL reconciliation and Power BI Desktop validation are external gates. Artifacts are grouped by purpose rather than creating empty files or duplicating screenshots. The source and BI package are local-only; a PBIX that embeds row-level records should not be committed under the current data policy.

## Standalone release

The alternative runtime is verified: DuckDB loaded eight audited CSVs, enforced the source keys, and matched ten independently calculated aggregates against Python. `src/duckdb_validation.py` runs in memory and creates no persistent database. The four-tab Streamlit dashboard loads existing public aggregates only. Tests cover initial totals, a May 2018 month filter, category-list length, and an empty RFM selection. The original MySQL and Power BI gates are still pending and are not prerequisites for this standalone edition.
