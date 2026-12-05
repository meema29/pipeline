import pandas as pd
import numpy as np
import re
import logging
from pathlib import Path


# ==================================================
# SETUP: LOGGING
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==================================================
# STEP 1: PARSE DATES
# ==================================================

def parse_date(val):
    """Convert different date formats into datetime."""

    if pd.isna(val):
        return pd.NaT

    val = str(val).strip()

    formats = [
        "%m/%d/%Y %H:%M",
        "%m/%d/%Y %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%b %d, %Y %I:%M %p",
        "%d.%m.%Y %H:%M",
        "%d.%m.%Y %H:%M:%S",
        "%Y-%m-%d %H:%M:%S"
    ]

    for fmt in formats:
        try:
            return pd.to_datetime(val, format=fmt)
        except (ValueError, TypeError):
            continue

    return pd.NaT


# ==================================================
# STEP 2: CLEAN UNIT PRICE
# ==================================================

def clean_price(val):
    """Remove currency symbols and convert price to numeric."""

    if pd.isna(val):
        return np.nan

    val = str(val).strip()

    if val.lower() in ["-", "", "nan", "none"]:
        return np.nan

    val = (
        val.replace("£", "")
           .replace(" ", "")
           .replace(",", ".")
    )

    try:
        return float(val)
    except ValueError:
        return np.nan


# ==================================================
# STEP 3: CLEAN CUSTOMER ID
# ==================================================

def clean_customer_id(val):
    """Clean customer IDs and remove unnecessary formatting."""

    if pd.isna(val):
        return pd.NA

    val = str(val).strip()

    if val.lower() in ["", "nan", "none"]:
        return pd.NA

    val = re.sub(r"^CUST-", "", val, flags=re.IGNORECASE)

    # Convert values like 12345.0 into 12345
    if "." in val:
        try:
            val = str(int(float(val)))
        except (ValueError, OverflowError):
            pass

    return val

#cleaning report
def generate_cleaning_report(
    raw_df,
    clean_df,
    repeated_headers,
    anomaly_count,
    duplicate_count,
    report_path
):
    """Generate a detailed Markdown cleaning report."""

    # Missing values before and after cleaning
    missing_before = raw_df.isna().sum()
    missing_after = clean_df.isna().sum()

    missing_before_table = "\n".join(
        f"| {col} | {count} | {count / len(raw_df) * 100:.2f}% |"
        for col, count in missing_before.items()
    )

    missing_after_table = "\n".join(
        f"| {col} | {count} | {count / len(clean_df) * 100:.2f}% |"
        for col, count in missing_after.items()
    )

    # Data types before and after
    dtypes_before = "\n".join(
        f"| {col} | {dtype} |"
        for col, dtype in raw_df.dtypes.items()
    )

    dtypes_after = "\n".join(
        f"| {col} | {dtype} |"
        for col, dtype in clean_df.dtypes.items()
    )

    # Numeric validation
    quantity_col = next(
        (c for c in raw_df.columns if c.strip().lower() in ["qty", "quantity"]),
        None
    )

    price_col = next(
        (c for c in raw_df.columns if "unit price" in c.strip().lower()),
        None
    )

    invalid_quantity = 0
    invalid_price = 0

    if quantity_col:
        quantity_values = pd.to_numeric(
            raw_df[quantity_col], errors="coerce"
        )
        invalid_quantity = int(
            (raw_df[quantity_col].notna() & quantity_values.isna()).sum()
        )

    if price_col:
        price_values = raw_df[price_col].apply(clean_price)
        invalid_price = int(
            (raw_df[price_col].notna() & price_values.isna()).sum()
        )

    # Final transaction flags
    cancellations = int(clean_df["is_cancellation"].sum())
    returns = int(clean_df["is_return"].sum())
    non_products = int(clean_df["is_non_product"].sum())

    # Date information
    invalid_dates_after = int(clean_df["invoice_date"].isna().sum())

    # Country information
    countries_count = int(clean_df["country"].nunique())

    report = f"""
# Detailed Data Cleaning Report

## 1. Dataset Overview

| Metric | Result |
|---|---:|
| Original rows | {len(raw_df)} |
| Original columns | {len(raw_df.columns)} |
| Final rows | {len(clean_df)} |
| Final columns | {len(clean_df.columns)} |
| Rows removed | {len(raw_df) - len(clean_df)} |

## 2. Missing Values Before Cleaning

| Column | Missing Values | Percentage |
|---|---:|---:|
{missing_before_table}

## 3. Missing Values After Cleaning

| Column | Missing Values | Percentage |
|---|---:|---:|
{missing_after_table}

## 4. Data Types Before Cleaning

| Column | Original Data Type |
|---|---|
{dtypes_before}

## 5. Data Types After Cleaning

| Column | Final Data Type |
|---|---|
{dtypes_after}

## 6. Numeric Validation

| Validation | Count |
|---|---:|
| Invalid quantity values in original data | {invalid_quantity} |
| Invalid price values in original data | {invalid_price} |
| Price anomalies corrected | {anomaly_count} |

## 7. Date Validation

| Metric | Result |
|---|---:|
| Missing or unparseable dates after cleaning | {invalid_dates_after} |

Dates were converted into a consistent datetime representation.

## 8. Duplicate Records

| Metric | Result |
|---|---:|
| Exact duplicate rows detected | {duplicate_count} |
| Duplicate rows automatically removed | 0 |

Duplicate rows were preserved for further business validation.

## 9. Transaction Classification

| Flag | Number of Records |
|---|---:|
| Cancellation transactions | {cancellations} |
| Return transactions | {returns} |
| Non-product transactions | {non_products} |

## 10. Country Standardization

Number of distinct country values after standardization: **{countries_count}**.

Country names were standardized using a mapping dictionary.

## 11. Cleaning Operations Performed

- Removed the mostly empty Unnamed: 8 column.
- Standardized column names.
- Removed repeated header rows: {repeated_headers}.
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
"""

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")

    logger.info(f"Detailed cleaning report generated: {report_path}")

# ==================================================
# STEP 4: MAIN CLEANING FUNCTION
# ==================================================
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Main cleaning function.
    Receives raw DataFrame and returns cleaned DataFrame.
    """

    df = df.copy()
    raw_df = df.copy()
    rows_in = len(df)
    logger.info(f"Starting cleaning. Rows received: {rows_in}")

    # ----------------------------------------------
    # STEP 4.1: CLEAN COLUMN NAMES
    # ----------------------------------------------

    df.columns = (
        df.columns.astype(str)
        .str.replace("\ufeff", "", regex=False)
        .str.strip()
    )

    # Remove mostly empty notes column
    if "Unnamed: 8" in df.columns:
        df = df.drop(columns=["Unnamed: 8"])
        logger.info("Dropped Unnamed: 8 column")

    expected_columns = [
        "invoice_no",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "unit_price",
        "customer_id",
        "country"
    ]

    # Keep already standardized column names.
    # Otherwise, use the original dataset column order.
    if not set(expected_columns).issubset(df.columns):

        if len(df.columns) != len(expected_columns):
            raise ValueError(
                f"Expected {len(expected_columns)} columns, "
                f"but found {len(df.columns)}: {list(df.columns)}"
            )

        df.columns = expected_columns

    logger.info("Column names standardized")

    # ----------------------------------------------
    # STEP 4.2: REMOVE REPEATED HEADER ROWS
    # ----------------------------------------------

    repeated_headers = (
        df["invoice_no"]
        .astype("string")
        .str.strip()
        .str.lower()
        .isin(["invoice", "invoice no", "invoice_no"])
    )

    removed_headers = int(repeated_headers.sum())

    if removed_headers:
        df = df.loc[~repeated_headers].copy()
        logger.info(f"Removed {removed_headers} repeated header rows")

    # ----------------------------------------------
    # STEP 4.3: CLEAN STOCK CODE
    # ----------------------------------------------

    df["stock_code"] = (
        df["stock_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # ----------------------------------------------
    # STEP 4.4: CLEAN DESCRIPTION
    # ----------------------------------------------

    df["description"] = (
        df["description"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.upper()
    )

    # ----------------------------------------------
    # STEP 4.5: STANDARDIZE COUNTRY
    # ----------------------------------------------

    country_mapping = {
        "united kingdom": "United Kingdom",
        "uk": "United Kingdom",
        "u.k.": "United Kingdom",
        "england": "United Kingdom",
        "germany": "Germany",
        "spain": "Spain",
        "portugal": "Portugal",
        "netherlands": "Netherlands"
    }

    country_clean = df["country"].astype("string").str.strip()

    country_normalized = country_clean.str.lower().map(country_mapping)

    df["country"] = country_normalized.fillna(country_clean)

    # ----------------------------------------------
    # STEP 4.6: CLEAN QUANTITY
    # ----------------------------------------------

    df["quantity"] = (
        pd.to_numeric(df["quantity"], errors="coerce")
        .astype("Int64")
    )

    # ----------------------------------------------
    # STEP 4.7: CLEAN UNIT PRICE
    # ----------------------------------------------

    df["unit_price"] = df["unit_price"].apply(clean_price)

    # Known anomaly from the supplied cleaning logic:
    # Stock code 20718 has a price recorded as 125 instead of 1.25.
    # Confirm this correction with the team/business rules.
    mask_anomaly = (
        (df["stock_code"] == "20718") &
        (df["unit_price"] == 125)
    )

    anomaly_count = int(mask_anomaly.sum())

    if anomaly_count:
        df.loc[mask_anomaly, "unit_price"] = 1.25
        logger.info(
            f"Corrected {anomaly_count} price anomaly row(s)"
        )

    # ----------------------------------------------
    # STEP 4.8: CLEAN INVOICE DATE
    # ----------------------------------------------

    df["invoice_date"] = df["invoice_date"].apply(parse_date)

    null_dates = int(df["invoice_date"].isna().sum())

    if null_dates:
        logger.warning(
            f"{null_dates} missing or unparseable invoice dates"
        )

    # ----------------------------------------------
    # STEP 4.9: CLEAN CUSTOMER ID
    # ----------------------------------------------

    df["customer_id"] = df["customer_id"].apply(clean_customer_id)

    logger.info("String, numeric, date and ID cleaning completed")

    # ----------------------------------------------
    # STEP 4.10: CREATE FLAGS
    # ----------------------------------------------

    # Cancellation invoices usually start with C
    df["is_cancellation"] = (
        df["invoice_no"]
        .astype("string")
        .str.strip()
        .str.upper()
        .str.startswith("C", na=False)
    )

    # Negative quantity can indicate a return
    df["is_return"] = df["quantity"].lt(0).fillna(False)

    special_codes = [
        "POST", "M", "DOT", "BANK CHARGES",
        "TEST001", "TEST002", "AMAZONFEE",
        "S", "B", "CRUK", "PADS"
    ]

    df["is_non_product"] = df["stock_code"].isin(special_codes)

    logger.info("Created cancellation, return and non-product flags")

    # ----------------------------------------------
    # STEP 4.11: CHECK DUPLICATES
    # ----------------------------------------------

    duplicate_count = int(df.duplicated().sum())

    logger.info(
        f"Found {duplicate_count} exact duplicate rows. "
        "They were kept for review."
    )

    # We do not drop duplicates automatically.
    # They should be reviewed before deletion.

    # ----------------------------------------------
    # STEP 4.12: CREATE TOTAL AMOUNT
    # ----------------------------------------------

    df["total_amount"] = df["quantity"] * df["unit_price"]

    logger.info("Created total_amount column")

    # ----------------------------------------------
    # STEP 4.13: FINAL REPORT
    # ----------------------------------------------

    rows_out = len(df)

    logger.info("Cleaning completed successfully")
    logger.info(f"Rows before cleaning: {rows_in}")
    logger.info(f"Rows after cleaning: {rows_out}")
    logger.info(f"Rows removed: {rows_in - rows_out}")
    logger.info(f"Final columns: {list(df.columns)}")

    # Generate cleaning report
    project_root = Path(__file__).resolve().parent.parent
    report_path = project_root / "reports" / "cleaning_report.md"

    generate_cleaning_report(
        raw_df=raw_df,
        clean_df=df,
        repeated_headers=removed_headers,
        anomaly_count=anomaly_count,
        duplicate_count=duplicate_count,
        report_path=report_path
    )

    return df


# ==================================================
# STEP 5: TEST THE CLEANING FUNCTION
# ==================================================

if __name__ == "__main__":

    # Project root = parent folder of src
    project_root = Path(__file__).resolve().parent.parent

    csv_path = project_root / "data" / "online_retail_messy.csv"

    print(f"Loading dataset from: {csv_path}")

    df_raw = pd.read_csv(csv_path)

    # Run cleaning
    df_clean = clean_data(df_raw)

    # Display preview
    print("\n--- CLEAN DATA PREVIEW ---")

    preview_columns = [
        "invoice_no",
        "stock_code",
        "invoice_date",
        "unit_price",
        "customer_id",
        "country",
        "total_amount"
    ]

    print(df_clean[preview_columns].head(10))

    print("\nFinal Shape:", df_clean.shape)




