import argparse
import os
from pathlib import Path
import sys
from threading import Event

os.environ.setdefault("PYSPARK_PYTHON", sys.executable)

from pyspark.sql import SparkSession


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "shopkart_data"


def main() -> None:
    parser = argparse.ArgumentParser(description="Load the local ShopKart data files with PySpark.")
    parser.add_argument(
        "--keep-alive",
        action="store_true",
        help="Keep Spark running so its web UI remains available.",
    )
    args = parser.parse_args()

    required = ("orders.csv", "order_items.csv", "customers.csv", "products.csv", "events.jsonl")
    missing = [name for name in required if not (DATA_DIR / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing files under {DATA_DIR}: {', '.join(missing)}. "
            "Run python generate_shopkart_data.py first."
        )

    spark = (
        SparkSession.builder
        .appName("shopkart-data-loader")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    try:
        frames = {
            "orders": spark.read.option("header", True).option("inferSchema", True).csv(
                str(DATA_DIR / "orders.csv")
            ),
            "items": spark.read.option("header", True).option("inferSchema", True).csv(
                str(DATA_DIR / "order_items.csv")
            ),
            "customers": spark.read.option("header", True).option("inferSchema", True).csv(
                str(DATA_DIR / "customers.csv")
            ),
            "products": spark.read.option("header", True).option("inferSchema", True).csv(
                str(DATA_DIR / "products.csv")
            ),
            "events": spark.read.json(str(DATA_DIR / "events.jsonl")),
        }

        counts = {name: frame.count() for name, frame in frames.items()}
        print(
            "Row counts — "
            + ", ".join(f"{name}: {count:,}" for name, count in counts.items())
        )
        print("Orders schema:")
        frames["orders"].select(
            "order_id", "customer_id", "order_date", "status", "channel"
        ).printSchema()
        print("Sample orders:")
        frames["orders"].select(
            "order_id", "customer_id", "order_date", "status", "channel"
        ).show(3, truncate=False)
        if args.keep_alive:
            print("Spark UI is available at http://localhost:4040. Stop this process to exit.", flush=True)
            Event().wait()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
