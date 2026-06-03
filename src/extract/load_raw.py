from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BRONZE_RAW_PATH = ROOT / "data" / "bronze" / "amazon_sales_raw.csv"


def load_raw_data(input_path: str | Path | None = None) -> pd.DataFrame:
    """Load raw CSV from the bronze layer."""
    path = Path(input_path) if input_path else BRONZE_RAW_PATH
    if not path.exists():
        raise FileNotFoundError(f"Raw CSV not found at {path}")

    return pd.read_csv(path, low_memory=False)


def preview_raw_data(input_path: str | Path | None = None, n_rows: int = 5) -> None:
    """Print a quick preview of the raw dataset."""
    df = load_raw_data(input_path)
    print(f"Raw path: {Path(input_path) if input_path else BRONZE_RAW_PATH}")
    print("Shape:", df.shape)
    print(df.head(n_rows).to_string(index=False))
