
"""
Business validation for the Online Retail data pipeline.

This module checks business rules after the cleaning stage.
It does not automatically delete or modify records:
- KEEP: no blocking business-rule issue detected.
- FLAG: at least one issue requires review.

Informational conditions, such as missing customer IDs and negative
quantities (possible returns), are reported but do not automatically
cause a record to be flagged.
"""

import logging
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from .cleaning import clean_data
except ImportError:
    from cleaning import clean_data


# ---------------------------------------------------------
# LOGGING CONFIGURATION
# ---------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# BUSINESS VALIDATION
# ---------------------------------------------------------

def validate_business_rules(df, tolerance=0.01):
    """
    Validate the cleaned retail dataset against business rules.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned dataset returned by clean_data().
    tolerance : float
        Allowed absolute difference when checking total_amount.

    Returns
    -------
    pandas.DataFrame
        A copy of the input dataframe with validation flags,
        business_issues and business_decision columns.
    """

    logger.info("Starting business validation.")
    logger.info("Rows received: %s", len(df))

    validated = df.copy()

    # -----------------------------------------------------
    # CHECK REQUIRED COLUMNS
    # -----------------------------------------------------

    required_columns = [
        "invoice_no",
        "stock_code",
        "quantity",
        "invoice_date",
        "unit_price",
        "customer_id",
        "total_amount"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in validated.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # -----------------------------------------------------
    # PREPARE VALUES FOR VALIDATION
    # -----------------------------------------------------

    quantity = pd.to_numeric(
        validated["quantity"], errors="coerce"
    )

    price = pd.to_numeric(
        validated["unit_price"], errors="coerce"
    )

    total = pd.to_numeric(
        validated["total_amount"], errors="coerce"
    )

    invoice = validated["invoice_no"].astype("string").str.strip()

    stock_code = (
        validated["stock_code"]
        .astype("string")
        .str.strip()
    )

    customer = (
        validated["customer_id"]
        .astype("string")
        .str.strip()
    )

    invoice_date = pd.to_datetime(
        validated["invoice_date"], errors="coerce"
    )

    today = pd.Timestamp.today().normalize()

    # -----------------------------------------------------
    # INITIALIZE VALIDATION FLAGS
    # -----------------------------------------------------

    flags = {}

    # Quantity checks
    flags["flag_quantity_missing"] = quantity.isna()

    flags["flag_quantity_not_numeric"] = (
        validated["quantity"].notna() & quantity.isna()
    )

    flags["flag_quantity_zero"] = quantity.eq(0).fillna(False)

    # Negative quantities can represent returns.
    # They are informational and do not automatically cause FLAG.
    flags["flag_quantity_negative"] = (
        quantity.lt(0).fillna(False)
    )

    flags["flag_quantity_not_integer"] = (
        quantity.notna()
        & (quantity % 1 != 0).fillna(False)
    )

    # Price checks
    flags["flag_price_missing"] = price.isna()

    flags["flag_price_not_numeric"] = (
        validated["unit_price"].notna() & price.isna()
    )

    flags["flag_price_negative"] = (
        price.lt(0).fillna(False)
    )

    flags["flag_price_zero"] = (
        price.eq(0).fillna(False)
    )

    # Invoice number checks
    flags["flag_invoice_missing"] = (
        invoice.isna() | invoice.eq("").fillna(False)
    )

    # Accept numeric invoice numbers and A/C prefixes.
    flags["flag_invoice_format_invalid"] = (
        ~invoice.str.match(r"^[AC]?\d+$", na=False)
        & ~flags["flag_invoice_missing"]
    )

    # Cancellation checks
    if "is_cancellation" in validated.columns:
        is_cancellation = (
            validated["is_cancellation"].fillna(False).astype(bool)
        )
    else:
        is_cancellation = invoice.str.startswith(
            "C", na=False
        )

    flags["flag_cancellation_positive_quantity"] = (
        is_cancellation & quantity.gt(0).fillna(False)
    )

    # Stock code checks
    flags["flag_stock_code_missing"] = (
        stock_code.isna()
        | stock_code.eq("").fillna(False)
    )

    # Customer ID checks
    customer_missing = (
        customer.isna()
        | customer.eq("").fillna(False)
        | customer.str.lower().eq("unknown").fillna(False)
    )

    # Missing or unknown customer IDs are allowed.
    flags["flag_customer_missing"] = customer_missing

    flags["flag_customer_format_invalid"] = (
        ~customer.str.match(r"^\d+$", na=False)
        & ~customer_missing
    )

    # Invoice date checks
    flags["flag_invoice_date_missing"] = invoice_date.isna()

    flags["flag_invoice_date_future"] = (
        invoice_date.notna() & (invoice_date > today)
    )

    # Total amount checks
    expected_total = quantity * price

    flags["flag_total_missing"] = total.isna()

    # A missing total caused by missing quantity or price
    # is explained by the missing input.
    flags["flag_total_missing_derived"] = (
        total.isna()
        & (quantity.isna() | price.isna())
    )

    # A missing total despite having both inputs is unexplained.
    flags["flag_total_missing_unexplained"] = (
        total.isna()
        & quantity.notna()
        & price.notna()
    )

    # Compare totals only when all required values exist.
    comparable = (
        total.notna()
        & expected_total.notna()
    )

    flags["flag_total_inconsistent"] = pd.Series(
        False, index=validated.index
    )

    flags["flag_total_inconsistent"].loc[comparable] = (
        (total.loc[comparable] - expected_total.loc[comparable])
        .abs()
        > tolerance
    )

    # Duplicate checks
    duplicate_columns = [
        col for col in df.columns
        if col not in [
            "business_issues",
            "business_decision"
        ]
    ]

    flags["flag_duplicate"] = validated.duplicated(
        subset=duplicate_columns,
        keep=False
    )

    # -----------------------------------------------------
    # ADD FLAGS TO DATAFRAME
    # -----------------------------------------------------

    for flag_name, flag_values in flags.items():
        validated[flag_name] = flag_values.fillna(False).astype(bool)

    # -----------------------------------------------------
    # DETERMINE WHICH FLAGS REQUIRE REVIEW
    # -----------------------------------------------------

    blocking_flags = [
        "flag_quantity_missing",
        "flag_quantity_not_numeric",
        "flag_quantity_zero",
        "flag_quantity_not_integer",
        "flag_price_missing",
        "flag_price_not_numeric",
        "flag_price_negative",
        "flag_price_zero",
        "flag_invoice_missing",
        "flag_invoice_format_invalid",
        "flag_cancellation_positive_quantity",
        "flag_stock_code_missing",
        "flag_customer_format_invalid",
        "flag_invoice_date_missing",
        "flag_invoice_date_future",
        "flag_total_missing_unexplained",
        "flag_total_inconsistent",
        "flag_duplicate"
    ]

    validated["business_decision"] = np.where(
        validated[blocking_flags].any(axis=1),
        "FLAG",
        "KEEP"
    )

    # -----------------------------------------------------
    # CREATE BUSINESS ISSUE DESCRIPTIONS
    # -----------------------------------------------------

    issue_labels = {
        "flag_quantity_missing": "Missing quantity",
        "flag_quantity_not_numeric": "Non-numeric quantity",
        "flag_quantity_zero": "Zero quantity",
        "flag_quantity_negative": "Negative quantity (possible return)",
        "flag_quantity_not_integer": "Non-integer quantity",
        "flag_price_missing": "Missing unit price",
        "flag_price_not_numeric": "Non-numeric unit price",
        "flag_price_negative": "Negative unit price",
        "flag_price_zero": "Zero unit price",
        "flag_invoice_missing": "Missing invoice number",
        "flag_invoice_format_invalid": "Invalid invoice number format",
        "flag_cancellation_positive_quantity": (
            "Cancellation with positive quantity"
        ),
        "flag_stock_code_missing": "Missing stock code",
        "flag_customer_missing": (
            "Customer ID unavailable (missing/unknown - allowed)"
        ),
        "flag_customer_format_invalid": "Invalid customer ID format",
        "flag_invoice_date_missing": "Missing or invalid invoice date",
        "flag_invoice_date_future": "Future invoice date",
        "flag_total_missing_derived": (
            "Missing total amount due to missing input"
        ),
        "flag_total_missing_unexplained": (
            "Missing total amount without missing input"
        ),
        "flag_total_inconsistent": "Inconsistent total amount",
        "flag_duplicate": "Exact duplicate row"
    }

    issue_columns = []

    for flag_name, label in issue_labels.items():
        issue_column = f"issue_{flag_name}"

        validated[issue_column] = np.where(
            validated[flag_name],
            label,
            ""
        )

        issue_columns.append(issue_column)

    validated["business_issues"] = validated[
        issue_columns
    ].apply(
        lambda row: "; ".join(
            value for value in row if value
        ),
        axis=1
    )

    # Remove temporary issue columns.
    validated.drop(
        columns=issue_columns,
        inplace=True
    )

    # -----------------------------------------------------
    # LOG RESULTS
    # -----------------------------------------------------

    kept = (validated["business_decision"] == "KEEP").sum()
    flagged = (validated["business_decision"] == "FLAG").sum()

    logger.info("Business validation completed.")
    logger.info("Total rows checked: %s", len(validated))
    logger.info("Rows kept: %s", kept)
    logger.info("Rows flagged: %s", flagged)

    return validated


# ---------------------------------------------------------
# PRINT VALIDATION REPORT
# ---------------------------------------------------------

def print_validation_report(validated_df):
    """
    Print a detailed summary of business validation results.
    """

    total_rows = len(validated_df)

    print("\n" + "=" * 60)
    print("          DETAILED BUSINESS VALIDATION REPORT")
    print("=" * 60)

    print(f"\nTotal rows checked: {total_rows:,}")

    # Business decisions
    print("\n--- BUSINESS DECISIONS ---")
    print(validated_df["business_decision"].value_counts())

    # Validation flags
    flag_columns = [
        col for col in validated_df.columns
        if col.startswith("flag_")
    ]

    print("\n--- VALIDATION FLAGS ---")

    for flag in flag_columns:
        count = int(validated_df[flag].sum())
        percentage = (
            count / total_rows * 100
            if total_rows > 0 else 0
        )

        print(
            f"{flag}: {count:,} "
            f"({percentage:.2f}%)"
        )

    # Duplicate analysis
    duplicate_count = int(
        validated_df["flag_duplicate"].sum()
    )

    duplicate_extra = int(
        validated_df.duplicated(
            subset=[
                col for col in validated_df.columns
                if not col.startswith("flag_")
                and col not in [
                    "business_issues",
                    "business_decision"
                ]
            ],
            keep="first"
        ).sum()
    )

    print("\n--- DUPLICATE ANALYSIS ---")
    print(
        f"Rows belonging to duplicate groups: "
        f"{duplicate_count:,}"
    )
    print(
        f"Extra duplicate occurrences: "
        f"{duplicate_extra:,}"
    )

    # Business issue frequency
    print("\n--- BUSINESS ISSUES FREQUENCY ---")

    issue_frequency = (
        validated_df["business_issues"]
        .str.split("; ")
        .explode()
    )

    issue_frequency = issue_frequency[
        issue_frequency.notna()
        & issue_frequency.ne("")
    ]

    if not issue_frequency.empty:
        print(issue_frequency.value_counts())
    else:
        print("No business issues detected.")

    # First flagged records
    print("\n--- FIRST 10 FLAGGED RECORDS ---")

    flagged_records = validated_df[
        validated_df["business_decision"] == "FLAG"
    ]

    display_columns = [
        col for col in [
            "invoice_no",
            "stock_code",
            "quantity",
            "unit_price",
            "invoice_date",
            "business_issues"
        ]
        if col in validated_df.columns
    ]

    if not flagged_records.empty:
        print(
            flagged_records[display_columns]
            .head(10)
            .to_string(index=False)
        )
    else:
        print("No flagged records.")

    print("\n" + "=" * 60)
    print("             END OF VALIDATION REPORT")
    print("=" * 60)


# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------

if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    input_file = (
        project_root
        / "data"
        / "online_retail_messy.csv"
    )

    logger.info("Reading dataset: %s", input_file)

    # utf-8-sig handles the UTF-8 BOM correctly.
    raw_df = pd.read_csv(
        input_file,
        encoding="utf-8-sig"
    )

    print("Raw dataset shape:", raw_df.shape)

    # Stage 1: Cleaning
    cleaned_df = clean_data(raw_df)

    print("\nCleaning completed.")

    # Stage 2: Business validation
    validated_df = validate_business_rules(cleaned_df)

    print("Business validation completed.")

    # Display validation report
    print_validation_report(validated_df)
