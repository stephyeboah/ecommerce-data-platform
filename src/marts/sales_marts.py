import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
GOLD_DIR = ROOT / "data" / "gold"
DB_PATH = GOLD_DIR / "ecommerce_analytics.db"


def _save_table_to_sql(df: pd.DataFrame, table_name: str, db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()


def revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["sku", "category", "style", "asin"], dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def location_sales(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["ship_state", "ship_city"], dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
        .sort_values(["ship_state", "revenue"], ascending=[True, False])
    )


def fulfillment_effectiveness(df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df.groupby("fulfilment", dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            total_revenue=("amount", "sum"),
            cancelled_orders=("is_cancelled", "sum"),
            shipped_orders=("is_shipped", "sum"),
        )
        .reset_index()
    )
    summary["cancel_rate"] = summary["cancelled_orders"] / summary["order_count"]
    summary["ship_rate"] = summary["shipped_orders"] / summary["order_count"]
    return summary.sort_values("total_revenue", ascending=False)


def cancellation_impact(df: pd.DataFrame) -> pd.DataFrame:
    pivot = (
        df.groupby("is_cancelled", dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
    )
    pivot["order_type"] = pivot["is_cancelled"].map({True: "Cancelled", False: "Completed"})
    return pivot[["order_type", "order_count", "quantity", "revenue"]]


def category_growth(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["order_month", "category"], dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
        .sort_values(["order_month", "revenue"], ascending=[True, False])
    )


def promotion_performance(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("has_promotion", dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
        .assign(promotion_type=lambda d: d["has_promotion"].map({True: "Promoted", False: "Not Promoted"}))
    )


def b2b_b2c_sales(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("b2b", dropna=False)
        .agg(
            order_count=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            revenue=("amount", "sum"),
        )
        .reset_index()
        .assign(customer_type=lambda d: d["b2b"].map({True: "B2B", False: "B2C"}))
    )


def build_gold_marts(df: pd.DataFrame, output_dir: Path | None = None, db_path: Path | None = None) -> dict[str, pd.DataFrame]:
    output_dir = Path(output_dir) if output_dir else GOLD_DIR
    db_path = Path(db_path) if db_path else DB_PATH
    output_dir.mkdir(parents=True, exist_ok=True)

    tables = {
        "revenue_by_product": revenue_by_product(df),
        "location_sales": location_sales(df),
        "fulfillment_effectiveness": fulfillment_effectiveness(df),
        "cancellation_impact": cancellation_impact(df),
        "category_growth": category_growth(df),
        "promotion_performance": promotion_performance(df),
        "b2b_b2c_sales": b2b_b2c_sales(df),
    }

    for name, table in tables.items():
        csv_path = output_dir / f"{name}.csv"
        table.to_csv(csv_path, index=False)
        _save_table_to_sql(table, name, db_path)
        print(f"Saved {name} to {csv_path} and {db_path}")

    return tables
