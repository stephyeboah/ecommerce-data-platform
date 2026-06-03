from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = ROOT / "data" / "silver"
SILVER_OUTPUT_PATH = SILVER_DIR / "amazon_sales_silver.csv"


def _standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
        .str.replace(r"[^a-z0-9_]", "", regex=True)
    )
    df = df.drop(columns=[col for col in df.columns if col.startswith("unnamed")], errors="ignore")
    df = df.drop(columns=["index"], errors="ignore")
    return df


def _safe_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if pd.isna(value):
        return False
    text = str(value).strip().lower()
    return text in {"true", "t", "yes", "y", "1", "b2b"}


def _clean_postal_code(value: object) -> str:
    if pd.isna(value):
        return ""
    text = str(value).strip()
    if text.endswith(".0"):
        text = text[: -2]
    return text


def clean_sales_data(
    df: pd.DataFrame,
    save_path: str | Path | None = None,
) -> pd.DataFrame:
    """Transform raw Bronze sales data into a cleaned Silver dataset."""
    silver_path = Path(save_path) if save_path else SILVER_OUTPUT_PATH
    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    df = _standardize_column_names(df)
    df = df.rename(
        columns={
            "qty": "quantity",
            "promotionids": "promotion_ids",
            "sales_channel": "sales_channel",
        }
    )

    df["order_date"] = pd.to_datetime(df["date"], format="%m-%d-%y", errors="coerce")
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str).fillna("")
    df["quantity"] = pd.to_numeric(df.get("quantity", 0), errors="coerce").fillna(0).astype(int)
    df["amount"] = pd.to_numeric(df.get("amount", 0.0), errors="coerce").fillna(0.0)

    df["ship_postal_code"] = df["ship_postal_code"].apply(_clean_postal_code)
    df["currency"] = df["currency"].fillna("INR").astype(str).str.upper()
    df["fulfilment"] = df["fulfilment"].fillna("Unknown").astype(str)
    df["sales_channel"] = df["sales_channel"].fillna("Unknown").astype(str)
    df["ship_country"] = df["ship_country"].fillna("Unknown").astype(str)
    df["ship_state"] = df["ship_state"].fillna("Unknown").astype(str)
    df["ship_city"] = df["ship_city"].fillna("Unknown").astype(str)

    df["status"] = df["status"].fillna("Unknown").astype(str)
    df["promotion_ids"] = df["promotion_ids"].fillna("").astype(str)
    df["b2b"] = df["b2b"].apply(_safe_bool)
    df["has_promotion"] = df["promotion_ids"].str.strip().ne("")
    df["promotion_count"] = (
        df["promotion_ids"].str.count(r"[,;]") + df["has_promotion"].astype(int)
    )

    df["is_cancelled"] = df["status"].str.contains("cancel", case=False, na=False)
    df["is_shipped"] = df["status"].str.contains(
        r"(?i)\b(?:shipped|delivered|complete)\b", regex=True, na=False
    )

    df = df.drop_duplicates(
        subset=["order_id", "sku", "order_date", "amount"], keep="first"
    )

    silver_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(silver_path, index=False)
    print(f"Saved silver dataset to {silver_path}")
    return df
