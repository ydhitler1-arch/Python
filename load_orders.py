import argparse
import os
from pathlib import Path
import sys
from threading import Event

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def show_job_group(spark_context, group_id: str, description: str, frame, rows: int = 20) -> None:
    spark_context.setJobGroup(group_id, description)
    try:
        frame.show(rows, truncate=False)
    finally:
        spark_context.setLocalProperty("spark.jobGroup.id", None)
        spark_context.setLocalProperty("spark.job.description", None)
        spark_context.setLocalProperty("spark.job.interruptOnCancel", None)


def main() -> None:
    parser = argparse.ArgumentParser(description="Load and display the order CSV with PySpark.")
    parser.add_argument(
        "--keep-alive",
        action="store_true",
        help="Keep Spark running so its web UI remains available.",
    )
    args = parser.parse_args()

    csv_path = Path(__file__).resolve().parent / "shopkart_data" / "orders.csv"
    if not csv_path.is_file():
        raise FileNotFoundError(f"Orders CSV not found: {csv_path}")

    spark = (
        SparkSession.builder
        .appName("shopkart-day26")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )

    try:
        sc = spark.sparkContext
        print(f"Spark application: {sc.appName}")

        orders = (
            spark.read
            .option("header", True)
            .option("inferSchema", True)
            .csv(str(csv_path))
        )

        orders.printSchema()
        print(f"Loaded {orders.count():,} orders. Showing the first 20:")
        orders.show(20, truncate=False)
        monthly_revenue = (
            orders.withColumn("month", F.date_format("order_date", "yyyy-MM"))
            .groupBy("month")
            .agg(F.round(F.sum("revenue"), 2).alias("total_revenue"))
            .orderBy("month")
        )
        print("Monthly revenue:")
        show_job_group(sc, "monthly-revenue", "Aggregate monthly revenue", monthly_revenue, 50)

        status_counts = (
            orders.groupBy("status")
            .agg(F.count("*").alias("order_count"))
            .orderBy(F.desc("order_count"), "status")
        )
        print("Order counts by status:")
        show_job_group(sc, "status-counts", "Count orders by status", status_counts)

        revenue_by_category = (
            orders.groupBy("category")
            .agg(F.round(F.sum("revenue"), 2).alias("total_revenue"))
            .orderBy(F.desc("total_revenue"))
        )
        print("Revenue by product category:")
        show_job_group(sc, "category-revenue", "Aggregate revenue by product category", revenue_by_category)
        if args.keep_alive:
            print("Spark UI is available at http://localhost:4040. Stop this process to exit.", flush=True)
            Event().wait()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
