import argparse
import os
import sys
from pathlib import Path
from threading import Event

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


DATA_DIR = Path(__file__).resolve().parent


def show_job_group(spark_context, group_id: str, description: str, frame, rows: int = 20) -> None:
    spark_context.setJobGroup(group_id, description)
    try:
        frame.show(rows, truncate=False)
    finally:
        spark_context.setLocalProperty("spark.jobGroup.id", None)
        spark_context.setLocalProperty("spark.job.description", None)
        spark_context.setLocalProperty("spark.job.interruptOnCancel", None)


def save_chart(monthly_rows, status_rows, category_rows) -> Path:
    chart_path = DATA_DIR / "order_analytics.png"
    fig, axes = plt.subplots(3, 1, figsize=(11, 12))

    months = [row["month"] for row in monthly_rows]
    monthly_revenue = [float(row["total_revenue"]) for row in monthly_rows]
    axes[0].plot(months, monthly_revenue, marker="o", color="#315ee8")
    axes[0].set_title("Monthly revenue")
    axes[0].set_ylabel("Revenue (USD)")
    axes[0].tick_params(axis="x", rotation=35)
    axes[0].grid(axis="y", alpha=0.25)

    statuses = [row["status"] for row in status_rows]
    status_counts = [row["order_count"] for row in status_rows]
    axes[1].bar(statuses, status_counts, color="#315ee8")
    axes[1].set_title("Order count by status")
    axes[1].set_ylabel("Orders")
    axes[1].tick_params(axis="x", rotation=20)

    categories = [row["category"] for row in category_rows]
    category_revenue = [float(row["total_revenue"]) for row in category_rows]
    axes[2].barh(categories[::-1], category_revenue[::-1], color="#14845c")
    axes[2].set_title("Revenue by product category")
    axes[2].set_xlabel("Revenue (USD)")

    fig.suptitle("ShopKart order analytics", fontsize=16)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return chart_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze the local ShopKart order data with PySpark.")
    parser.add_argument(
        "--keep-alive",
        action="store_true",
        help="Keep Spark running so its web UI remains available.",
    )
    args = parser.parse_args()

    required_files = ("orders.csv", "order_items.csv", "products.csv", "customers.csv", "events.jsonl")
    missing = [name for name in required_files if not (DATA_DIR / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing data files in {DATA_DIR}: {', '.join(missing)}. "
            "Run generate_data.py first."
        )

    spark = (
        SparkSession.builder
        .appName("shopkart-order-analysis")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )

    try:
        sc = spark.sparkContext
        orders = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(str(DATA_DIR / "orders.csv"))
        )
        order_items = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(str(DATA_DIR / "order_items.csv"))
        )
        products = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(str(DATA_DIR / "products.csv"))
        )
        customers = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(str(DATA_DIR / "customers.csv"))
        )
        events = spark.read.json(str(DATA_DIR / "events.jsonl"))

        print(
            f"Loaded {orders.count():,} orders, {customers.count():,} customers, "
            f"{products.count():,} products, and {events.count():,} events."
        )
        print("Orders schema:")
        orders.printSchema()

        monthly_revenue = (
            order_items.join(orders.select("order_id", "order_date"), "order_id")
            .withColumn("month", F.date_format("order_date", "yyyy-MM"))
            .groupBy("month")
            .agg(F.round(F.sum("revenue"), 2).alias("total_revenue"))
            .orderBy("month")
        )
        monthly_rows = monthly_revenue.collect()
        print("Monthly revenue:")
        show_job_group(sc, "monthly-revenue", "Aggregate monthly revenue", monthly_revenue, 50)

        status_counts = (
            orders.groupBy("status")
            .agg(F.count("*").alias("order_count"))
            .orderBy(F.desc("order_count"), "status")
        )
        status_rows = status_counts.collect()
        print("Order counts by status:")
        show_job_group(sc, "status-counts", "Count orders by status", status_counts)

        category_revenue = (
            order_items.join(products.select("product_id", "category"), "product_id")
            .groupBy("category")
            .agg(F.round(F.sum("revenue"), 2).alias("total_revenue"))
            .orderBy(F.desc("total_revenue"))
        )
        category_rows = category_revenue.collect()
        print("Revenue by product category:")
        show_job_group(
            sc,
            "category-revenue",
            "Aggregate revenue by product category",
            category_revenue,
        )

        chart_path = save_chart(monthly_rows, status_rows, category_rows)
        print(f"Saved analytics chart to {chart_path}.")
        if args.keep_alive:
            print("Spark UI is available at http://localhost:4040. Stop this process to exit.", flush=True)
            Event().wait()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
