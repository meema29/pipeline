
import logging
import re
from pathlib import Path

import duckdb
import pandas as pd


logger = logging.getLogger(__name__)


def load_to_duckdb(
    validated_df: pd.DataFrame,
    db_path: str | Path,
    table_name: str = "sales"
) -> dict:
    """
    Load a validated pandas DataFrame into a DuckDB table.

    Parameters
    ----------
    validated_df : pd.DataFrame
        DataFrame returned by business validation.
    db_path : str or Path
        Location of the DuckDB database file.
    table_name : str
        Name of the destination table.

    Returns
    -------
    dict
        Loading summary containing database path, table name,
        number of rows, and column names.
    """

    # 1. Check the input
    if not isinstance(validated_df, pd.DataFrame):
        raise TypeError("validated_df must be a pandas DataFrame.")

    if validated_df.columns.empty:
        raise ValueError("The DataFrame must contain columns.")

    if not validated_df.columns.is_unique:
        raise ValueError("The DataFrame contains duplicate column names.")

    # 2. Validate the table name before using it in SQL
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError("Invalid table name.")

    # 3. Prepare the database path
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = None

    try:
        # 4. Connect to DuckDB
        connection = duckdb.connect(str(db_path))

        # 5. Register the DataFrame temporarily
        connection.register("validated_data", validated_df)

        # 6. Create or replace the destination table
        connection.execute(
            f'''
            CREATE OR REPLACE TABLE "{table_name}"
            AS SELECT * FROM validated_data
            '''
        )

        # 7. Verify the number of rows loaded
        rows_loaded = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        logger.info(
            "Loaded %s rows into table '%s'.",
            rows_loaded,
            table_name
        )

        # 8. Return a loading summary
        return {
            "database_path": str(db_path),
            "table_name": table_name,
            "rows_loaded": rows_loaded,
            "columns": validated_df.columns.tolist()
        }

    except Exception:
        logger.exception("An error occurred while loading data into DuckDB.")
        raise

    finally:
        if connection is not None:
            connection.close()

