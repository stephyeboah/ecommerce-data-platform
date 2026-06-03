import unittest
from pathlib import Path

from src.extract.load_raw import load_raw_data
from src.transform.clean_data import clean_sales_data
from src.quality.data_quality_report import build_quality_report
from src.marts.sales_marts import build_gold_marts


class TestETLPipeline(unittest.TestCase):
    def test_load_raw_data(self):
        df = load_raw_data()
        self.assertGreater(len(df), 0)
        self.assertIn("Order ID", df.columns)

    def test_clean_sales_data(self):
        raw_df = load_raw_data()
        silver_df = clean_sales_data(raw_df, save_path=Path("data/silver/test_silver.csv"))
        self.assertGreater(len(silver_df), 0)
        self.assertIn("order_date", silver_df.columns)
        self.assertIn("is_cancelled", silver_df.columns)

    def test_quality_report(self):
        raw_df = load_raw_data()
        silver_df = clean_sales_data(raw_df, save_path=Path("data/silver/test_silver.csv"))
        report = build_quality_report(silver_df)
        self.assertIsInstance(report, dict)
        self.assertIn("row_count", report)

    def test_build_gold_marts(self):
        raw_df = load_raw_data()
        silver_df = clean_sales_data(raw_df, save_path=Path("data/silver/test_silver.csv"))
        tables = build_gold_marts(silver_df, output_dir=Path("data/gold/test"), db_path=Path("data/gold/test_ecommerce.db"))
        self.assertIn("revenue_by_product", tables)
        self.assertGreater(len(tables["revenue_by_product"]), 0)


if __name__ == "__main__":
    unittest.main()
