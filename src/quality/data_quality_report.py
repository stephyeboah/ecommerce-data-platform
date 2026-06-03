from typing import Any

import pandas as pd


def build_quality_report(df: pd.DataFrame) -> dict[str, Any]:
    """Return basic data quality metrics for the cleaned sales dataset."""
    required_fields = [
        "order_id",
        "order_date",
        "status",
        "amount",
        "ship_state",
        "ship_city",
    ]

    missing_by_field = df[required_fields].isna().sum().to_dict()
    missing_rows = int(df[required_fields].isna().any(axis=1).sum())
    duplicate_count = int(
        df.duplicated(subset=["order_id", "sku", "order_date", "amount"]).sum()
    )
    invalid_dates = int(df["order_date"].isna().sum())

    invalid_currency = df.loc[
        df["currency"].notna() & ~df["currency"].isin(["INR", "USD", "EUR"]),
        "currency",
    ].unique().tolist()

    report = {
        "row_count": int(len(df)),
        "missing_rows": missing_rows,
        "missing_by_field": missing_by_field,
        "duplicate_rows": duplicate_count,
        "invalid_order_date_count": invalid_dates,
        "invalid_currency_values": invalid_currency,
        "status_counts": df["status"].value_counts(dropna=False).to_dict(),
    }
    return report


def print_quality_report(report: dict[str, Any]) -> None:
    """Print the data quality report to the console."""
    print("\n=== Data Quality Report ===")
    print(f"Total rows: {report['row_count']}")
    print(f"Rows with missing required fields: {report['missing_rows']}")
    print(f"Duplicate rows found: {report['duplicate_rows']}")
    print(f"Invalid order_date rows: {report['invalid_order_date_count']}")

    if report["invalid_currency_values"]:
        print("Invalid currency values:", report["invalid_currency_values"])

    print("\nMissing values by field:")
    for field, count in report["missing_by_field"].items():
        print(f"  - {field}: {count}")

    print("\nStatus counts:")
    for status, count in report["status_counts"].items():
        print(f"  - {status}: {count}")
    print("===========================\n")
