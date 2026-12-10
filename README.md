# pipeline
# Online Retail Data Pipeline

## Project Overview

This project implements an automated data pipeline to process and validate a messy Online Retail dataset.

The pipeline consists of five main stages:

1. **Ingestion:** Loads the raw CSV dataset.
2. **Profiling:** Analyzes data quality and generates a profiling report.
3. **Cleaning:** Standardizes column names, handles inconsistencies, and creates the `total_amount` variable.
4. **Business Validation:** Applies business rules and assigns `KEEP` or `FLAG` decisions to records.
5. **Loading:** Stores the validated dataset in a DuckDB database.

## Dataset Description

The dataset contains transactions from a UK online gift shop, covering the period from December 1, 2010, to December 9, 2011. Each row represents one product line on an invoice.

The dataset is based on the *Online Retail* dataset by Daqing Chen, UCI Machine Learning Repository (2015).

**Source:** https://doi.org/10.24432/C5BW33

**License:** CC BY 4.0

The dataset has been reformatted and additional data-quality problems have been introduced for educational purposes. Therefore, it should not be considered a faithful copy of the original dataset.

## Project Structure

```text
pipeline/
├── data/
│   ├── online_retail_messy.csv
│   └── online_retail.duckdb
├── src/
│   ├── ingestion.py
│   ├── profiling.py
│   ├── cleaning.py
│   ├── business_validation.py
│   ├── loading.py
│   └── pipeline.py
├── tests/
│   ├── test_loading.py
│   └── test_pipeline.py
├── reports/
├── logs/
├── DATA_ISSUES.md
└── README.md
```

## Requirements

- Python 3
- pandas
- numpy
- duckdb
- pytest

Install dependencies:

```bash
python -m pip install pandas numpy duckdb pytest
```

## Running the Pipeline

From the project root directory, execute:

```bash
python -m src.pipeline
```

## Running Tests

Run the automated tests using:

```bash
python -m pytest tests -v
```

## Outputs

- Profiling report: `reports/profiling_report.md`
- Cleaning report: `reports/cleaning_report.md`
- Execution log: `logs/pipeline.log`
- DuckDB database: `data/online_retail.duckdb`
- Final database table: `sales`

The pipeline uses `CREATE OR REPLACE TABLE` to replace the existing destination table when executed again, avoiding the accumulation of duplicate records from repeated runs.