
# Detailed Data Cleaning Report

## 1. Dataset Overview

| Metric | Result |
|---|---:|
| Original rows | 548948 |
| Original columns | 9 |
| Final rows | 548945 |
| Final columns | 12 |
| Rows removed | 3 |

## 2. Missing Values Before Cleaning

| Column | Missing Values | Percentage |
|---|---:|---:|
| Invoice No | 8 | 0.00% |
| stock_code | 8 | 0.00% |
|  Description | 1481 | 0.27% |
| QTY | 8 | 0.00% |
| Invoice Date | 280 | 0.05% |
| Unit Price (£) | 193 | 0.04% |
| Customer ID | 109548 | 19.96% |
| country | 8 | 0.00% |
| Unnamed: 8 | 548392 | 99.90% |

## 3. Missing Values After Cleaning

| Column | Missing Values | Percentage |
|---|---:|---:|
| invoice_no | 8 | 0.00% |
| stock_code | 8 | 0.00% |
| description | 1481 | 0.27% |
| quantity | 2759 | 0.50% |
| invoice_date | 280 | 0.05% |
| unit_price | 284 | 0.05% |
| customer_id | 109548 | 19.96% |
| country | 8 | 0.00% |
| is_cancellation | 0 | 0.00% |
| is_return | 0 | 0.00% |
| is_non_product | 0 | 0.00% |
| total_amount | 3035 | 0.55% |

## 4. Data Types Before Cleaning

| Column | Original Data Type |
|---|---|
| Invoice No | str |
| stock_code | str |
|  Description | str |
| QTY | str |
| Invoice Date | str |
| Unit Price (£) | str |
| Customer ID | str |
| country | str |
| Unnamed: 8 | str |

## 5. Data Types After Cleaning

| Column | Final Data Type |
|---|---|
| invoice_no | str |
| stock_code | string |
| description | string |
| quantity | Int64 |
| invoice_date | datetime64[us] |
| unit_price | float64 |
| customer_id | str |
| country | str |
| is_cancellation | boolean |
| is_return | boolean |
| is_non_product | bool |
| total_amount | Float64 |

## 6. Numeric Validation

| Validation | Count |
|---|---:|
| Invalid quantity values in original data | 2754 |
| Invalid price values in original data | 94 |
| Price anomalies corrected | 3 |

## 7. Date Validation

| Metric | Result |
|---|---:|
| Missing or unparseable dates after cleaning | 280 |

Dates were converted into a consistent datetime representation.

## 8. Duplicate Records

| Metric | Result |
|---|---:|
| Exact duplicate rows detected | 12203 |
| Duplicate rows automatically removed | 0 |

Duplicate rows were preserved for further business validation.

## 9. Transaction Classification

| Flag | Number of Records |
|---|---:|
| Cancellation transactions | 9389 |
| Return transactions | 10738 |
| Non-product transactions | 2732 |

## 10. Country Standardization

Number of distinct country values after standardization: **46**.

Country names were standardized using a mapping dictionary.

## 11. Cleaning Operations Performed

- Removed the mostly empty Unnamed: 8 column.
- Standardized column names.
- Removed repeated header rows: 3.
- Cleaned stock codes and descriptions.
- Standardized country names.
- Converted quantity to nullable integer.
- Cleaned unit prices and corrected known anomalies.
- Parsed multiple invoice date formats.
- Cleaned customer identifiers.
- Created transaction classification flags.
- Detected duplicate records without automatically deleting them.
- Created the derived total_amount column.

## 12. Missing Values Strategy

Missing values were preserved instead of being replaced with arbitrary values.

- Numeric conversion errors were represented as missing values.
- Invalid dates were represented as NaT.
- Missing customer IDs and descriptions were preserved.
- No unnecessary imputation was performed.

## 13. Derived Column

The column `total_amount` was created using:

**total_amount = quantity × unit_price**

## 14. Final Conclusion

The cleaning pipeline standardized the dataset, corrected data representations, identified data quality issues, and created additional transaction information.

The resulting DataFrame is ready for further validation and subsequent pipeline stages.

Some business-specific issues, including duplicate transactions and unusual values, may require additional review.
