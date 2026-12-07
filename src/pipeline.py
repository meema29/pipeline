
from pathlib import Path
import logging

from src.ingestion import load_data
from src.profiling import run_full_profile, save_profiling_report
from src.cleaning import clean_data
from src.business_validation import validate_business_rules
from src.loading import load_to_duckdb


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"
DATABASE_PATH = PROJECT_ROOT / "data" / "online_retail.duckdb"

# Create required directories
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Pipeline logger
logger = logging.getLogger("pipeline")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = logging.FileHandler(
        LOGS_DIR / "pipeline.log",
        encoding="utf-8"
    )
    console_handler = logging.StreamHandler()

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s"
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def run_pipeline(db_path=DATABASE_PATH):
    """
    Execute the complete Online Retail data pipeline.

    Stages:
    1. Ingestion
    2. Profiling
    3. Cleaning
    4. Business validation
    5. Loading into DuckDB

    Returns a summary of the execution.
    """

    logger.info("=" * 60)
    logger.info("STARTING ONLINE RETAIL DATA PIPELINE")
    logger.info("=" * 60)

    try:
        # STEP 1: INGESTION
        logger.info("STEP 1: Data ingestion started.")

        raw_df = load_data()
        rows_in = len(raw_df)

        logger.info(
            "Ingestion completed. Rows loaded: %s",
            rows_in
        )

        # STEP 2: PROFILING
        logger.info("STEP 2: Data profiling started.")

        profiling_results = run_full_profile(raw_df)

        profiling_path = REPORTS_DIR / "profiling_report.md"
        save_profiling_report(
            profiling_results,
            profiling_path
        )

        logger.info(
            "Profiling completed. Report: %s",
            profiling_path
        )

        # STEP 3: CLEANING
        logger.info("STEP 3: Data cleaning started.")

        cleaned_df = clean_data(raw_df)
        cleaned_rows = len(cleaned_df)

        logger.info(
            "Cleaning completed. Rows before: %s | Rows after: %s",
            rows_in,
            cleaned_rows
        )

        # STEP 4: BUSINESS VALIDATION
        logger.info("STEP 4: Business validation started.")

        validated_df = validate_business_rules(cleaned_df)
        validated_rows = len(validated_df)

        if "business_decision" in validated_df.columns:
            decisions = (
                validated_df["business_decision"]
                .value_counts()
                .to_dict()
            )
        else:
            decisions = {}

        logger.info(
            "Business validation completed. Decisions: %s",
            decisions
        )

        # STEP 5: LOADING
        logger.info("STEP 5: Loading data into DuckDB.")

        loading_result = load_to_duckdb(
            validated_df,
            db_path,
            table_name="sales"
        )

        logger.info(
            "Loading completed. Rows loaded: %s",
            loading_result["rows_loaded"]
        )

        # FINAL SUMMARY
        summary = {
            "status": "SUCCESS",
            "rows_in": rows_in,
            "rows_after_cleaning": cleaned_rows,
            "rows_after_validation": validated_rows,
            "validation_decisions": decisions,
            "rows_loaded": loading_result["rows_loaded"],
            "database_path": loading_result["database_path"],
            "table_name": loading_result["table_name"],
            "profiling_report": str(profiling_path),
        }

        logger.info("=" * 60)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("SUMMARY: %s", summary)
        logger.info("=" * 60)

        return summary

    except Exception:
        logger.exception("PIPELINE FAILED.")
        raise


if __name__ == "__main__":
    result = run_pipeline()

    print("\n========== PIPELINE SUMMARY ==========")
    for key, value in result.items():
        print(f"{key}: {value}")
    print("======================================")
