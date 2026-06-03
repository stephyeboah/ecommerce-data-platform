# E-Commerce Sales Lakehouse & Analytics Platform

An end-to-end E-Commerce data platform built to support management analytics across sales, fulfillment, promotions, cancellations, and customer segmentation.

## Business Goal

Build a data platform that helps management answer:

- Which products generate the most revenue?
- Which states/cities drive the most sales?
- Which fulfillment method is most effective?
- How do cancellations impact revenue?
- Which categories are growing?
- How effective are promotions?
- How many B2B vs B2C sales occur?

## Objectives

- Build a Bronze, Silver, Gold architecture
- Implement data quality checks
- Create business marts
- Build dashboards
- Demonstrate Data Engineering best practices

## Dataset

Amazon E-Commerce Sales Dataset

## Tech Stack

- Python
- Pandas
- SQLite
- Git & GitHub
- Power BI

## Run the ETL Pipeline

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the ETL pipeline from the repository root:
   ```bash
   python -m src.pipeline
   ```

The pipeline will:

- load raw data from `data/bronze/amazon_sales_raw.csv`
- clean and transform it into `data/silver/amazon_sales_silver.csv`
- run data quality checks
- write gold marts to `data/gold/` and save them in `data/gold/ecommerce_analytics.db`

## Tests

Run the unit test suite with:

```bash
python -m unittest discover -s tests
```
