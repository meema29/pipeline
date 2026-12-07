
import pandas as pd

from src import pipeline


def test_pipeline_runs_all_stages(monkeypatch, tmp_path):
    """Check that all pipeline stages run in the correct order."""

    calls = []

    raw_df = pd.DataFrame({"quantity": [2, 3]})
    cleaned_df = pd.DataFrame({"quantity": [2, 3]})
    validated_df = pd.DataFrame({
        "quantity": [2, 3],
        "business_decision": ["KEEP", "FLAG"]
    })

    def fake_load_data():
        calls.append("ingestion")
        return raw_df

    def fake_profiling(df):
        calls.append("profiling")
        assert df is raw_df
        return {"general": {}}

    def fake_save_report(results, output_path):
        calls.append("save_report")

    def fake_clean_data(df):
        calls.append("cleaning")
        assert df is raw_df
        return cleaned_df

    def fake_validate(df):
        calls.append("validation")
        assert df is cleaned_df
        return validated_df

    def fake_load_to_duckdb(df, db_path, table_name):
        calls.append("loading")
        assert df is validated_df
        assert table_name == "sales"

        return {
            "database_path": str(db_path),
            "table_name": table_name,
            "rows_loaded": len(df),
            "columns": df.columns.tolist()
        }

    monkeypatch.setattr(pipeline, "load_data", fake_load_data)
    monkeypatch.setattr(pipeline, "run_full_profile", fake_profiling)
    monkeypatch.setattr(
        pipeline, "save_profiling_report", fake_save_report
    )
    monkeypatch.setattr(pipeline, "clean_data", fake_clean_data)
    monkeypatch.setattr(
        pipeline, "validate_business_rules", fake_validate
    )
    monkeypatch.setattr(
        pipeline, "load_to_duckdb", fake_load_to_duckdb
    )

    result = pipeline.run_pipeline(tmp_path / "test.duckdb")

    assert calls == [
        "ingestion",
        "profiling",
        "save_report",
        "cleaning",
        "validation",
        "loading"
    ]

    assert result["status"] == "SUCCESS"
    assert result["rows_in"] == 2
    assert result["rows_loaded"] == 2
    assert result["table_name"] == "sales"
    assert result["validation_decisions"] == {
        "KEEP": 1,
        "FLAG": 1
    }
