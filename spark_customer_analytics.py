import argparse
import os
from pathlib import Path
import sys
from threading import Event

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


ROOT = Path(__file__).resolve().parent


def show_group(sc, group_id: str, description: str, frame, rows: int = 20) -> None:
    sc.setJobGroup(group_id, description)
    try:
        frame.show(rows, truncate=False)
    finally:
        sc.setLocalProperty("spark.jobGroup.id", None)
        sc.setLocalProperty("spark.job.description", None)
        sc.setLocalProperty("spark.job.interruptOnCancel", None)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze local customer and order data with PySpark.")
    parser.add_argument(
        "--keep-alive",
        action="store_true",
        help="Keep Spark running so its web UI remains available.",
    )
    args = parser.parse_args()

    customers_path = ROOT / "customers_10000.csv"
    orders_path = ROOT / "orders.csv"
    missing = [path.name for path in (customers_path, orders_path) if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing {', '.join(missing)}. Run python generate_shopkart_data.py first."
        )

    spark = (
        SparkSession.builder
        .appName("shopkart-customer-analytics")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    try:
        sc = spark.sparkContext
        customers = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .option("dateFormat", "yyyy-MM-dd")
            .csv(str(customers_path))
        )
        orders = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .option("dateFormat", "yyyy-MM-dd")
            .csv(str(orders_path))
        )

        print(f"Customers: {customers.count():,}; orders: {orders.count():,}")
        print("Customer schema:")
        customers.printSchema()

        customer_activity = (
            orders.groupBy("customer_id")
            .agg(
                F.countDistinct("order_id").alias("order_count"),
                F.round(F.sum("revenue"), 2).alias("total_revenue"),
            )
        )
        city_summary = (
            customers.join(customer_activity, "customer_id", "left")
            .groupBy("city")
            .agg(
                F.countDistinct("customer_id").alias("customer_count"),
                F.sum(F.coalesce(F.col("order_count"), F.lit(0))).alias("order_count"),
                F.round(
                    F.sum(F.coalesce(F.col("total_revenue"), F.lit(0.0))),
                    2,
                ).alias("total_revenue"),
            )
            .orderBy(F.desc("total_revenue"), "city")
        )
        print("Customer and order summary by city:")
        show_group(sc, "customers-by-city", "Aggregate customers and orders by city", city_summary)

        signups_by_month = (
            customers.withColumn("month", F.date_format("signup_date", "yyyy-MM"))
            .groupBy("month")
            .agg(F.count("*").alias("new_customers"))
            .orderBy("month")
        )
        print("Customer signups by month:")
        show_group(sc, "customer-signups", "Count customer signups by month", signups_by_month)

        top_customers = (
            customers.join(customer_activity, "customer_id")
            .select("customer_id", "customer_name", "city", "order_count", "total_revenue")
            .orderBy(F.desc("total_revenue"))
            .limit(10)
        )
        print("Top 10 customers by revenue:")
        show_group(sc, "top-customers", "Rank customers by revenue", top_customers, 10)

        if args.keep_alive:
            print("Spark UI is available at http://localhost:4040. Stop this process to exit.", flush=True)
            Event().wait()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
