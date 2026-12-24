"""Plot monthly counts of delivered orders from a ShopKart CSV."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent


def plot_monthly_delivered_orders(csv_path: Path, output_path: Path) -> pd.Series:
    """Read orders, group delivered records by month, and save a bar chart."""
    orders = pd.read_csv(csv_path)
    required_columns = {"order_date", "status"}
    missing_columns = required_columns.difference(orders.columns)
    if missing_columns:
        raise ValueError(
            "CSV is missing required columns: " + ", ".join(sorted(missing_columns))
        )

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="raise")
    delivered = orders.loc[orders["status"].eq("Delivered")]
    monthly_counts = delivered.groupby(delivered["order_date"].dt.to_period("M")).size()

    axis = monthly_counts.plot(kind="bar", color="#315ee8", width=0.8)
    axis.set_title("Delivered orders per month")
    axis.set_xlabel("Month")
    axis.set_ylabel("Order count")
    axis.tick_params(axis="x", labelrotation=45)
    axis.grid(axis="y", alpha=0.25)
    axis.figure.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    axis.figure.savefig(output_path, dpi=150)
    plt.close(axis.figure)
    return monthly_counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot monthly delivered order counts from a ShopKart CSV."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "shopkart_data" / "orders.csv",
        help="Orders CSV (default: shopkart_data/orders.csv).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "monthly_delivered_orders.png",
        help="Output chart path (default: monthly_delivered_orders.png).",
    )
    args = parser.parse_args()
    counts = plot_monthly_delivered_orders(args.input, args.output)
    print(counts.to_string())
    print(f"Chart saved to {args.output.resolve()}")


if __name__ == "__main__":
    main()
