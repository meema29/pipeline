
import pandas as pd


def profile_dataset(df):
    """
    Generate a basic data quality profile.

    Args:
        df (pd.DataFrame): Raw dataset.

    Returns:
        dict: Basic profiling results.
    """

    profile = {}

    # 1. Dataset dimensions
    profile["number_of_rows"] = df.shape[0]
    profile["number_of_columns"] = df.shape[1]

    # 2. Column names
    profile["columns"] = df.columns.tolist()

    # 3. Data types
    profile["data_types"] = df.dtypes.astype(str).to_dict()

    # 4. Missing values
    profile["missing_values"] = df.isnull().sum().to_dict()

    # 5. Missing values percentage
    profile["missing_percentage"] = (
        df.isnull().mean() * 100
    ).round(2).to_dict()

    # 6. Duplicate rows
    profile["duplicate_rows"] = int(df.duplicated().sum())

    # 7. Unique values per column
    profile["unique_values"] = df.nunique().to_dict()

    return profile

def display_profile(profile):
    """
    Display a readable summary of the dataset profile.
    """

    print("\n========== DATASET PROFILE ==========")

    print(f"Rows: {profile['number_of_rows']}")
    print(f"Columns: {profile['number_of_columns']}")
    print(f"Duplicate rows: {profile['duplicate_rows']}")

    print("\n---------- COLUMN DETAILS ----------")

    for column in profile["columns"]:
        print(f"\nColumn: {column}")
        print(f"  Data type: {profile['data_types'][column]}")
        print(f"  Missing values: {profile['missing_values'][column]}")
        print(f"  Missing percentage: {profile['missing_percentage'][column]}%")
        print(f"  Unique values: {profile['unique_values'][column]}")

def profile_quantity(df):
    """
    Analyze quantity values without modifying the original column.
    """

    quantity = pd.to_numeric(df["QTY"], errors="coerce")

    results = {
        "negative_quantities": int((quantity < 0).sum()),
        "zero_quantities": int((quantity == 0).sum()),
        "non_numeric_quantities": int(
            (df["QTY"].notna() & quantity.isna()).sum()
        ),
    }

    return results

def profile_price(df):
    """
    Analyze unit price values without modifying the original column.
    """

    # Prepare a temporary copy for numeric conversion
    price = (
        df["Unit Price (£)"]
        .astype("string")
        .str.replace("£", "", regex=False)
        .str.replace(",", ".", regex=False)
    )

    price = pd.to_numeric(price, errors="coerce")

    results = {
        "negative_prices": int((price < 0).sum()),
        "zero_prices": int((price == 0).sum()),
        "non_numeric_prices": int(
            (df["Unit Price (£)"].notna() & price.isna()).sum()
        ),
    }

    return results


def profile_dates(df):
    """
    Analyze invoice date values without modifying the original column.
    """

    dates = pd.to_datetime(
        df["Invoice Date"],
        format="mixed",
        errors="coerce"
    )

    invalid_mask = df["Invoice Date"].notna() & dates.isna()

    results = {
        "missing_dates": int(df["Invoice Date"].isna().sum()),
        "unparseable_dates": int(invalid_mask.sum()),
        "invalid_date_values": df.loc[
            invalid_mask, "Invoice Date"
        ].value_counts().to_dict(),
        "minimum_date": str(dates.min()),
        "maximum_date": str(dates.max()),
    }

    return results

def profile_customer_id(df):
    """
    Analyze customer ID formats without modifying the original column.
    """

    customer_ids = df["Customer ID"].astype("string").str.strip()

    numeric_ids = pd.to_numeric(customer_ids, errors="coerce")

    # Identify each category
    missing_mask = customer_ids.isna()

    unknown_mask = customer_ids.str.lower().eq("unknown").fillna(False)

    header_mask = customer_ids.str.lower().eq("customer id").fillna(False)

    cust_mask = customer_ids.str.match(
        r"(?i)^CUST-\d+$",
        na=False
    )

    numeric_mask = customer_ids.notna() & numeric_ids.notna()

    other_mask = (
        customer_ids.notna()
        & ~unknown_mask
        & ~header_mask
        & ~cust_mask
        & ~numeric_mask
    )

    results = {
        "missing_customer_ids": int(missing_mask.sum()),
        "unknown_customer_ids": int(unknown_mask.sum()),
        "numeric_customer_ids": int(numeric_mask.sum()),
        "cust_prefixed_ids": int(cust_mask.sum()),
        "repeated_headers": int(header_mask.sum()),
        "other_non_numeric_ids": int(other_mask.sum()),
        "unique_raw_values": int(customer_ids.nunique()),
    }

    return results
def profile_invoice(df):
    """
    Analyze invoice numbers without modifying the original column.
    """

    invoice = df["Invoice No"].astype("string").str.strip()

    cancellation_mask = invoice.str.startswith("C", na=False)

    numeric_mask = invoice.str.fullmatch(r"\d+", na=False)

    header_mask = invoice.str.lower().eq("invoice no").fillna(False)

    other_mask = (
        invoice.notna()
        & ~cancellation_mask
        & ~numeric_mask
        & ~header_mask
    )

    results = {
        "missing_invoice_numbers": int(invoice.isna().sum()),
        "unique_invoice_numbers": int(invoice.nunique()),
        "cancellation_invoices": int(cancellation_mask.sum()),
        "numeric_invoices": int(numeric_mask.sum()),
        "repeated_headers": int(header_mask.sum()),
        "other_non_numeric_invoices": int(other_mask.sum()),
    }

    return results
def profile_country(df):
    """
    Analyze country values without modifying the original column.
    """

    country = df["country"].astype("string").str.strip()

    results = {
        "missing_countries": int(country.isna().sum()),
        "unique_country_values": int(country.nunique()),
        "most_frequent_countries": country.value_counts().head(20).to_dict(),
        "country_variations": country.str.lower().nunique(),
    }

    return results
def profile_stock_code(df):
    """
    Analyze stock codes and identify special transaction codes.
    """

    stock_codes = df["stock_code"].astype("string").str.strip()

    special_codes = ["M", "C2", "D", "B", "S", "POST"]

    special_mask = stock_codes.str.upper().isin(special_codes)

    special_details = (
        df.loc[special_mask]
        .assign(
            stock_code=lambda x: x["stock_code"].astype("string").str.strip().str.upper(),
            description=lambda x: x[" Description"].astype("string").str.strip().str.upper()
        )
        .groupby(["stock_code", "description"], dropna=False)
        .size()
        .to_dict()
    )

    results = {
        "missing_stock_codes": int(stock_codes.isna().sum()),
        "unique_stock_codes": int(stock_codes.nunique()),
        "special_code_rows": int(special_mask.sum()),
        "special_code_details": special_details,
        "most_frequent_stock_codes": stock_codes.value_counts().head(15).to_dict(),
    }

    return results
def profile_description(df):
    """
    Analyze product descriptions without modifying the original column.
    """

    description = df[" Description"].astype("string")

    trimmed = description.str.strip()

    results = {
        "missing_descriptions": int(description.isna().sum()),
        "empty_descriptions": int(trimmed.eq("").sum()),
        "unique_descriptions": int(trimmed.nunique()),
        "descriptions_with_extra_spaces": int(
            description.str.contains(r"\s{2,}", na=False).sum()
        ),
        "most_frequent_descriptions": (
            trimmed.value_counts().head(15).to_dict()
        ),
    }

    return results
def run_full_profile(df):
    """
    Run all profiling analyses and return consolidated results.
    """

    results = {
        "general": profile_dataset(df),
        "customer_id": profile_customer_id(df),
        "invoice": profile_invoice(df),
        "country": profile_country(df),
        "stock_code": profile_stock_code(df),
        "description": profile_description(df),
        "quantity": profile_quantity(df),
        "price": profile_price(df),
        "dates": profile_dates(df),
    }

    return results
def save_profiling_report(results, output_path):
    """
    Generate a Markdown profiling report.
    """

    general = results["general"]
    customer = results["customer_id"]
    invoice = results["invoice"]
    country = results["country"]
    stock = results["stock_code"]
    description = results["description"]
    quantity = results["quantity"]
    price = results["price"]
    dates = results["dates"]

    lines = [
        "# Online Retail Dataset - Profiling Report",
        "",
        "## 1. Dataset Overview",
        "",
        f"- Number of rows: {general['number_of_rows']:,}",
        f"- Number of columns: {general['number_of_columns']}",
        f"- Duplicate rows: {general['duplicate_rows']:,}",
        "",
        "### Columns and Data Types",
        "",
        "| Column | Data Type | Missing Values | Missing % |",
        "|---|---|---:|---:|",
    ]

    for column in general["columns"]:
        lines.append(
            f"| {column} | {general['data_types'][column]} "
            f"| {general['missing_values'][column]:,} "
            f"| {general['missing_percentage'][column]}% |"
        )

    lines.extend([
        "",
        "## 2. Customer ID Analysis",
        "",
        f"- Missing IDs: {customer['missing_customer_ids']:,}",
        f"- Unknown placeholders: {customer['unknown_customer_ids']:,}",
        f"- Numeric IDs: {customer['numeric_customer_ids']:,}",
        f"- CUST-prefixed IDs: {customer['cust_prefixed_ids']:,}",
        f"- Repeated headers: {customer['repeated_headers']:,}",
        "",
        "## 3. Invoice Analysis",
        "",
        f"- Unique invoice values: {invoice['unique_invoice_numbers']:,}",
        f"- Numeric invoices: {invoice['numeric_invoices']:,}",
        f"- Cancellation invoices (C prefix): {invoice['cancellation_invoices']:,}",
        f"- Repeated headers: {invoice['repeated_headers']:,}",
        f"- Other non-numeric values: {invoice['other_non_numeric_invoices']:,}",
        "",
        "## 4. Country Analysis",
        "",
        f"- Missing countries: {country['missing_countries']:,}",
        f"- Unique country values: {country['unique_country_values']:,}",
        "",
        "### Most Frequent Countries",
        "",
    ])

    for name, count in country["most_frequent_countries"].items():
        lines.append(f"- {name}: {count:,}")

    lines.extend([
        "",
        "## 5. Stock Code Analysis",
        "",
        f"- Missing stock codes: {stock['missing_stock_codes']:,}",
        f"- Unique stock codes: {stock['unique_stock_codes']:,}",
        f"- Rows with special codes: {stock['special_code_rows']:,}",
        "",
        "### Special Code Details",
        "",
    ])

    for (code, desc), count in stock["special_code_details"].items():
        lines.append(f"- {code} / {desc}: {count:,}")

    lines.extend([
        "",
        "## 6. Description Analysis",
        "",
        f"- Missing descriptions: {description['missing_descriptions']:,}",
        f"- Unique descriptions: {description['unique_descriptions']:,}",
        f"- Rows with consecutive spaces: {description['descriptions_with_extra_spaces']:,}",
        "",
        "## 7. Quantity Analysis",
        "",
        f"- Negative quantities: {quantity['negative_quantities']:,}",
        f"- Zero quantities: {quantity['zero_quantities']:,}",
        f"- Non-numeric quantities: {quantity['non_numeric_quantities']:,}",
        "",
        "## 8. Unit Price Analysis",
        "",
        f"- Negative prices: {price['negative_prices']:,}",
        f"- Zero prices: {price['zero_prices']:,}",
        f"- Non-numeric prices: {price['non_numeric_prices']:,}",
        "",
        "## 9. Invoice Date Analysis",
        "",
        f"- Missing dates: {dates['missing_dates']:,}",
        f"- Unparseable dates: {dates['unparseable_dates']:,}",
        f"- Minimum date: {dates['minimum_date']}",
        f"- Maximum date: {dates['maximum_date']}",
        "",
        "## 10. Recommendations for the Cleaning Stage",
        "",
        "- Standardize column names and remove unnecessary whitespace.",
        "- Investigate the mostly empty Unnamed: 8 column.",
        "- Handle missing and unknown Customer IDs carefully.",
        "- Preserve C-prefixed cancellation invoice numbers.",
        "- Preserve special transaction codes such as POST, M, D, C2, B and S.",
        "- Standardize country names using an explicit mapping.",
        "- Normalize quantity and price formats before numeric conversion.",
        "- Preserve negative quantities as potential returns or cancellations.",
        "- Investigate negative and zero unit prices before deciding how to handle them.",
        "- Parse mixed date formats and identify repeated header rows.",
        "- Review duplicate rows before removing them.",
        "",
        "---",
        "Generated automatically by the data profiling module.",
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(f"Profiling report saved to: {output_path}")
    