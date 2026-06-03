from src.extract.load_raw import load_raw_data
from src.quality.data_quality_report import build_quality_report, print_quality_report
from src.transform.clean_data import clean_sales_data
from src.marts.sales_marts import build_gold_marts


def run_pipeline() -> None:
    print("Starting ETL pipeline...")

    raw_df = load_raw_data()
    print(f"Loaded raw data with {len(raw_df)} rows")

    silver_df = clean_sales_data(raw_df)
    print(f"Transformed data into silver layer with {len(silver_df)} rows")

    report = build_quality_report(silver_df)
    print_quality_report(report)

    build_gold_marts(silver_df)
    print("ETL pipeline complete. Gold marts are available in data/gold")


if __name__ == "__main__":
    run_pipeline()
