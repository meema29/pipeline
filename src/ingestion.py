
from pathlib import Path

import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Raw dataset path
DATA_PATH = PROJECT_ROOT / "data" / "online_retail_messy.csv"


def load_data():
    """
    Load the raw Online Retail dataset.

    Returns:
        pd.DataFrame: Raw dataset loaded from the CSV file.
    """
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    print("Dataset loaded successfully.")
    print(f"Shape: {df.shape}")

    return df
