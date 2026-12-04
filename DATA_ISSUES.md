# Data Quality Issues Online Retail Dataset

## 1. Dataset Overview

The original dataset `online_retail_messy.csv` contains:

- **Rows:** 548,948
- **Columns:** 9
- **Exact duplicate rows:** 7,151 (approximately 1.30%)
- **Date range:** January 12, 2010 – December 10, 2011

The dataset contains transaction-level retail data, including invoice numbers, product information, quantities, prices, customer IDs, and countries.

All observations below were identified during the initial data ingestion and profiling stage. The original CSV has not been modified.

---

## 2. Structural Issues

### 2.1 Column Names

- The column ` Description` contains leading whitespace.
- The column `Unnamed: 8` has no meaningful name and contains 548,392 missing values (approximately 99.90%).
- Column names require standardization.
- The dataset contains 9 columns, including one potentially unnecessary column.

**Recommended action:**
- Remove unnecessary whitespace from column names.
- Investigate `Unnamed: 8` before deciding whether to remove it.
- Standardize column naming conventions.

### 2.2 Data Types

All 9 columns were initially loaded as `object`.

This indicates that data types need to be explicitly examined and converted where appropriate.

**Recommended action:**
- Convert `QTY` and `Unit Price (£)` to numeric types after standardizing their formats.
- Parse `Invoice Date` as datetime.
- Keep `Invoice No`, `stock_code`, and `Customer ID` as strings to preserve identifiers and prefixes.
- Avoid unnecessary type conversion that could result in information loss.

---

## 3. Missing Values

| Column | Missing Values | Percentage |
|---|---:|---:|
| Invoice No | 8 | 0.00% |
| stock_code | 8 | 0.00% |
| Description | 1,481 | 0.27% |
| QTY | 8 | 0.00% |
| Invoice Date | 280 | 0.05% |
| Unit Price (£) | 193 | 0.04% |
| Customer ID | 109,548 | 19.96% |
| country | 8 | 0.00% |
| Unnamed: 8 | 548,392 | 99.90% |

**Observations:**
- `Customer ID` has the highest proportion of missing values among the meaningful business columns.
- `Unnamed: 8` is almost entirely empty.
- Other columns have relatively small missing-value proportions.

**Recommended action:**
- Investigate missing Customer IDs before deciding how to handle them.
- Avoid deleting records solely because Customer ID is missing.
- Investigate missing descriptions, invoice numbers, quantities, prices, and dates according to their business importance.
- Evaluate whether `Unnamed: 8` can be removed.

---

## 4. Duplicate Records

- **Exact duplicate rows:** 7,151
- **Percentage:** approximately 1.30%

**Observation:**

The dataset contains repeated records across all columns.

However, identical transaction lines may sometimes represent legitimate business activity.

**Recommended action:**
- Investigate duplicate rows before removing them.
- Do not automatically remove records without considering transaction-level business rules.

---

## 5. Customer ID Issues

The `Customer ID` column contains several representations:

| Category | Count |
|---|---:|
| Missing IDs | 109,548 |
| `unknown` placeholders | 13,600 |
| Numeric IDs | 421,682 |
| `CUST-xxxxx` prefixed IDs | 4,115 |
| Repeated header rows | 3 |
| Other non-numeric values | 0 |

**Observations:**
- Customer IDs appear in numeric and prefixed formats.
- Some values contain decimal representations, such as `16764.0` and `16764`.
- The placeholder `unknown` appears 13,600 times.
- Three repeated header rows contain the value `Customer ID`.

**Recommended action:**
- Standardize numeric ID representations carefully.
- Preserve valid `CUST-xxxxx` identifiers.
- Handle `unknown` separately from genuinely missing values.
- Remove repeated header rows during cleaning.
- Do not assume all different raw representations correspond to different customers.

---

## 6. Invoice Number Issues

| Category | Count |
|---|---:|
| Missing invoice numbers | 8 |
| Unique raw invoice values | 25,901 |
| Numeric invoice values | 539,545 |
| Cancellation invoices (`C` prefix) | 9,389 |
| Repeated header rows | 3 |
| Other non-numeric invoice values | 3 |

**Observations:**
- Most invoice numbers are numeric.
- Some invoice numbers start with `C`, indicating cancellation transactions.
- Three additional invoice numbers start with `A` and are associated with `Adjust bad debt` transactions and stock code `B`.
- Three repeated header rows contain the value `Invoice No`.

**Recommended action:**
- Keep invoice numbers as strings.
- Preserve the `C` and `A` prefixes.
- Identify cancellation and accounting adjustment transactions through business rules.
- Remove repeated header rows during cleaning.

---

## 7. Country Issues

- Missing country values: 8
- Distinct country values after trimming surrounding whitespace: 52

The column contains inconsistent naming conventions, capitalization, abbreviations, and language variations.

Examples of potential equivalent representations:

| Values | Potential Standardized Value |
|---|---|
| United Kingdom, united kingdom, UK, U.K. | United Kingdom |
| Germany, germany, Deutschland | Germany |
| France, france, FR | France |
| Netherlands, The Netherlands | Netherlands |
| USA, United States, U.S.A. | United States |
| Spain, españa | Spain |

Other special values include:

- `EIRE`
- `Ireland`
- `England`
- `Unspecified`
- `European Community`

**Recommended action:**
- Create an explicit country mapping.
- Standardize capitalization and whitespace.
- Verify geographic equivalences before merging values.
- Do not automatically merge `England`, `Ireland`, and `EIRE`.
- Handle `Unspecified` and `European Community` separately.

---

## 8. Stock Code Issues

- Missing stock codes: 8
- Distinct stock codes after trimming surrounding whitespace: 4,500
- Rows containing identified special transaction codes: 2,138

Special codes identified:

| Code | Description | Count |
|---|---|---:|
| B | Adjust bad debt | 3 |
| C2 | Carriage | 144 |
| D | Discount | 77 |
| M | Manual | 578 |
| POST | Postage | 1,273 |
| S | Samples | 63 |

Additional observations:
- Five rows contain a special stock code but a missing description.
- These codes represent special transaction types rather than ordinary product SKUs.

**Recommended action:**
- Preserve special transaction codes.
- Do not treat all non-standard stock codes as invalid products.
- Review rows with missing descriptions.
- Apply business validation rules to distinguish product sales from special transactions.

---

## 9. Description Issues

| Indicator | Count |
|---|---:|
| Missing descriptions | 1,481 |
| Empty descriptions after trimming | 0 |
| Unique descriptions after trimming | 9,646 |
| Rows containing consecutive spaces | 33,094 |

**Observations:**
- Descriptions contain inconsistent whitespace.
- Some descriptions may contain repeated spaces.
- Special transaction descriptions, such as `POSTAGE`, are present.

**Recommended action:**
- Remove unnecessary leading and trailing whitespace.
- Normalize repeated internal whitespace.
- Preserve the original meaning and content of descriptions.
- Investigate missing descriptions.

---

## 10. Quantity (QTY) Issues

| Indicator | Count |
|---|---:|
| Negative quantities | 10,738 |
| Zero quantities | 0 |
| Non-numeric quantities | 2,754 |

**Observations:**
- Quantities have mixed representations, such as `12`, `12.0`, `1x`, `1 units`, and `1 pcs`.
- Many non-numeric values contain valid numeric quantities followed by textual units.
- Negative quantities may represent returns or cancellation transactions.

Additional finding:
- 9,389 cancellation invoice rows were identified.
- All 9,389 cancellation rows have negative quantities.

**Recommended action:**
- Normalize quantity formats before numeric conversion.
- Remove textual unit suffixes when appropriate.
- Preserve negative quantities for business validation.
- Do not automatically classify all negative quantities as invalid.

---

## 11. Unit Price Issues

| Indicator | Count |
|---|---:|
| Negative prices | 2 |
| Zero prices | 2,541 |
| Non-numeric prices after basic normalization | 94 |

**Observations:**
- Prices use inconsistent formats, including:
  - `4.25`
  - `£4.95`
  - `0,85`
- Currency symbols and decimal separators are inconsistent.
- 91 non-numeric values contain `-`.
- Three repeated header values contain `Unit Price (£)`.
- Two negative prices of `-11062.06` are associated with `Adjust bad debt` transactions.
- Zero prices may represent free items or other special cases.

**Recommended action:**
- Remove currency symbols during numeric standardization.
- Normalize decimal separators.
- Investigate placeholder values (`-`).
- Review zero and negative prices before applying business validation.
- Do not automatically remove accounting adjustment transactions.

---

## 12. Invoice Date Issues

| Indicator | Count / Value |
|---|---:|
| Missing dates | 280 |
| Unparseable non-missing dates | 3 |
| Minimum date | 2010-01-12 08:34:00 |
| Maximum date | 2011-12-10 17:19:00 |

**Observations:**
- The column contains mixed date formats, including ISO and US-style dates.
- Three unparseable values correspond to repeated header rows containing `Invoice Date`.

**Recommended action:**
- Parse dates using mixed-format handling.
- Identify and remove repeated header rows.
- Investigate missing dates.
- Validate the resulting datetime values.

---

## 13. Summary of Main Data Quality Issues

| Issue | Affected Column(s) | Recommended Handling |
|---|---|---|
| Missing values | Multiple columns | Investigate based on business context |
| Exact duplicates | All columns | Review before removal |
| Leading/trailing whitespace | Column names and values | Standardize |
| Unnamed column | Unnamed: 8 | Investigate and potentially remove |
| Mixed data types | QTY, Unit Price, Invoice Date | Normalize and convert |
| Mixed identifier formats | Customer ID, Invoice No | Preserve identifiers and prefixes |
| Inconsistent country names | country | Explicit mapping |
| Special transaction codes | stock_code | Preserve and classify |
| Negative quantities | QTY | Validate as returns/cancellations |
| Zero and negative prices | Unit Price (£) | Investigate business meaning |
| Repeated headers | Multiple columns | Identify and remove repeated header rows |
| Missing descriptions | Description | Investigate and handle appropriately |

---

**Original dataset:** `data/online_retail_messy.csv`  
**Profiling report:** `report/profiling_report.md`  
**Profiling module:** `src/profiling.py`  
**Ingestion module:** `src/ingestion.py`
