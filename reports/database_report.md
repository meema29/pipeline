# Database and Data Loading Report

## 1. Overview

The objective of this stage is to store the validated Online Retail dataset in a DuckDB database.

The loading process receives a validated Pandas DataFrame, creates a DuckDB database, and stores the data in a table named `sales`.

The original dataset is not cleaned or validated again during this stage. These operations are performed by the preceding modules.

## 2. Database Configuration

| Property | Value |
|---|---|
| Database system | DuckDB |
| Database file | `data/retail.duckdb` |
| Table name | `sales` |
| Input format | Pandas DataFrame |
| Loaded records | 548,945 |
| Number of columns | 36 |

The database is stored locally in the project's `data` directory.

The 36 columns consist of:
- 12 columns from the cleaned dataset.
- 22 business validation flag columns.
- 2 additional validation fields: `business_issues` and `business_decision`.

## 3. Data Loading Process

The loading process is implemented in `src/loading.py`.

The `load_to_duckdb()` function performs the following operations:

1. Checks that the input is a Pandas DataFrame.
2. Checks that column names are unique.
3. Validates the destination table name.
4. Creates the database directory if it does not exist.
5. Connects to the DuckDB database.
6. Registers the validated DataFrame temporarily.
7. Creates or replaces the `sales` table.
8. Verifies the number of records loaded.
9. Closes the database connection.

The function returns a summary containing the database path, table name, number of loaded rows, and column names.

## 4. Business Validation Results

Before loading, the dataset was processed by the business validation module.

The validation results were:

| Decision | Number of records |
|---|---:|
| KEEP | 519,373 |
| FLAG | 29,572 |
| **Total** | **548,945** |

Flagged records were retained in the database for review rather than automatically deleted.

This preserves potentially useful information while making records requiring attention identifiable.

## 5. Database Verification

After loading, the database connection was closed and reopened.

A SQL query was executed to verify the stored record count:

```sql
SELECT COUNT(*) FROM sales;
```

The result was:

**548,945 records**

The validation decisions were also checked directly in DuckDB:

```sql
SELECT business_decision, COUNT(*)
FROM sales
GROUP BY business_decision;
```

The results matched the original validation summary:

- FLAG: 29,572 records
- KEEP: 519,373 records

This confirms that the data was successfully stored and remained accessible after reopening the database.

## 6. Automated Testing

Automated tests were implemented in `tests/test_loading.py` using pytest.

Five test cases were executed:

| Test | Result |
|---|---|
| Successful data loading | PASSED |
| Loading an empty DataFrame | PASSED |
| Replacing an existing table | PASSED |
| Rejecting an invalid table name | PASSED |
| Rejecting duplicate column names | PASSED |

**Test execution result: 5 passed in 1.03 seconds.**

The tests confirm that the loading function handles the main expected scenarios correctly.

## 7. Conclusion

The DuckDB loading stage was successfully implemented and tested.

A database named `retail.duckdb` was created, containing a `sales` table with 548,945 records and 36 columns.

Both manual verification using the actual dataset and automated testing were successful.

The database is now ready to be used by the subsequent stages of the data pipeline.

