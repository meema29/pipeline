
import duckdb
import pandas as pd
import pytest

from src.loading import load_to_duckdb


def test_load_data_successfully(tmp_path):
    """Test that data is correctly loaded into DuckDB."""

    df = pd.DataFrame({
        "invoice_no": ["536365", "536366"],
        "quantity": [6, 10],
        "unit_price": [2.55, 3.40],
        "business_decision": ["KEEP", "FLAG"]
    })

    db_path = tmp_path / "test.duckdb"

    result = load_to_duckdb(df, db_path)

    assert result["rows_loaded"] == 2
    assert result["table_name"] == "sales"
    assert result["columns"] == df.columns.tolist()

    con = duckdb.connect(str(db_path))
    stored_rows = con.execute(
        "SELECT COUNT(*) FROM sales"
    ).fetchone()[0]
    con.close()

    assert stored_rows == 2


def test_load_empty_dataframe(tmp_path):
    """Test that an empty DataFrame can be loaded."""

    df = pd.DataFrame(columns=["invoice_no", "quantity"])
    db_path = tmp_path / "empty.duckdb"

    result = load_to_duckdb(df, db_path)

    assert result["rows_loaded"] == 0


def test_replace_existing_table(tmp_path):
    """Test that loading again replaces the previous table."""

    db_path = tmp_path / "replace.duckdb"

    first_df = pd.DataFrame({"quantity": [1, 2, 3]})
    second_df = pd.DataFrame({"quantity": [10, 20]})

    load_to_duckdb(first_df, db_path)
    result = load_to_duckdb(second_df, db_path)

    assert result["rows_loaded"] == 2

    con = duckdb.connect(str(db_path))
    rows = con.execute(
        "SELECT quantity FROM sales ORDER BY quantity"
    ).fetchall()
    con.close()

    assert rows == [(10,), (20,)]


def test_invalid_table_name(tmp_path):
    """Test that an invalid table name is rejected."""

    df = pd.DataFrame({"quantity": [1]})
    db_path = tmp_path / "invalid.duckdb"

    with pytest.raises(ValueError):
        load_to_duckdb(
            df,
            db_path,
            table_name="sales; DROP TABLE sales"
        )


def test_duplicate_columns_rejected(tmp_path):
    """Test that duplicate DataFrame column names are rejected."""

    df = pd.DataFrame([[1, 2]], columns=["quantity", "quantity"])
    db_path = tmp_path / "duplicate.duckdb"

    with pytest.raises(ValueError):
        load_to_duckdb(df, db_path)
