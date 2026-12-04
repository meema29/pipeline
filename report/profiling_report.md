# Online Retail Dataset - Profiling Report

## 1. Dataset Overview

- Number of rows: 548,948
- Number of columns: 9
- Duplicate rows: 7,151

### Columns and Data Types

| Column | Data Type | Missing Values | Missing % |
|---|---|---:|---:|
| Invoice No | object | 8 | 0.0% |
| stock_code | object | 8 | 0.0% |
|  Description | object | 1,481 | 0.27% |
| QTY | object | 8 | 0.0% |
| Invoice Date | object | 280 | 0.05% |
| Unit Price (£) | object | 193 | 0.04% |
| Customer ID | object | 109,548 | 19.96% |
| country | object | 8 | 0.0% |
| Unnamed: 8 | object | 548,392 | 99.9% |

## 2. Customer ID Analysis

- Missing IDs: 109,548
- Unknown placeholders: 13,600
- Numeric IDs: 421,682
- CUST-prefixed IDs: 4,115
- Repeated headers: 3

## 3. Invoice Analysis

- Unique invoice values: 25,901
- Numeric invoices: 539,545
- Cancellation invoices (C prefix): 9,389
- Repeated headers: 3
- Other non-numeric values: 3

## 4. Country Analysis

- Missing countries: 8
- Unique country values: 52

### Most Frequent Countries

- United Kingdom: 469,301
- UK: 15,051
- united kingdom: 10,040
- Germany: 9,026
- France: 8,072
- EIRE: 7,473
- U.K.: 5,018
- England: 2,505
- Spain: 2,432
- Netherlands: 2,168
- Belgium: 2,098
- Switzerland: 2,025
- Portugal: 1,540
- Australia: 1,276
- Norway: 1,103
- Ireland: 829
- Italy: 810
- Channel Islands: 762
- Finland: 704
- Cyprus: 631

## 5. Stock Code Analysis

- Missing stock codes: 8
- Unique stock codes: 4,500
- Rows with special codes: 2,138

### Special Code Details

- B / ADJUST BAD DEBT: 3
- C2 / CARRIAGE: 143
- C2 / <NA>: 1
- D / DISCOUNT: 77
- M / MANUAL: 578
- POST / POSTAGE: 1,269
- POST / <NA>: 4
- S / SAMPLES: 63

## 6. Description Analysis

- Missing descriptions: 1,481
- Unique descriptions: 9,646
- Rows with consecutive spaces: 33,094

## 7. Quantity Analysis

- Negative quantities: 10,738
- Zero quantities: 0
- Non-numeric quantities: 2,754

## 8. Unit Price Analysis

- Negative prices: 2
- Zero prices: 2,541
- Non-numeric prices: 94

## 9. Invoice Date Analysis

- Missing dates: 280
- Unparseable dates: 3
- Minimum date: 2010-01-12 08:34:00
- Maximum date: 2011-12-10 17:19:00

## 10. Recommendations for the Cleaning Stage

- Standardize column names and remove unnecessary whitespace.
- Investigate the mostly empty Unnamed: 8 column.
- Handle missing and unknown Customer IDs carefully.
- Preserve C-prefixed cancellation invoice numbers.
- Preserve special transaction codes such as POST, M, D, C2, B and S.
- Standardize country names using an explicit mapping.
- Normalize quantity and price formats before numeric conversion.
- Preserve negative quantities as potential returns or cancellations.
- Investigate negative and zero unit prices before deciding how to handle them.
- Parse mixed date formats and identify repeated header rows.
- Review duplicate rows before removing them.

---
Generated automatically by the data profiling module.