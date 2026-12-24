import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "shopkart_data"
ROOT_ORDERS = ROOT / "orders.csv"
CUSTOMERS_10000 = ROOT / "customers_10000.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def main() -> None:
    orders = read_csv(DATA_DIR / "orders.csv")
    customers = read_csv(DATA_DIR / "customers.csv")
    products = read_csv(DATA_DIR / "products.csv")
    items = read_csv(DATA_DIR / "order_items.csv")
    all_customers = read_csv(CUSTOMERS_10000)
    customer_ids = {row["customer_id"] for row in customers}
    product_ids = {row["product_id"] for row in products}
    order_ids = {row["order_id"] for row in orders}

    assert len(orders) == 10_000, f"Expected 10,000 orders, got {len(orders)}."
    assert len(all_customers) == 10_000, f"Expected 10,000 profiles, got {len(all_customers)}."
    assert ROOT_ORDERS.read_bytes() == (DATA_DIR / "orders.csv").read_bytes()
    assert all(row["customer_id"] in customer_ids for row in orders)
    assert all(row["order_id"] in order_ids and row["product_id"] in product_ids for row in items)
    with (DATA_DIR / "events.jsonl").open(encoding="utf-8") as source:
        events = [json.loads(line) for line in source if line.strip()]
    assert len(events) == len(orders) * 3
    assert all(event["order_id"] in order_ids for event in events)

    print(
        f"Valid data: {len(orders):,} orders, {len(customers):,} linked customers, "
        f"{len(all_customers):,} customer profiles, "
        f"{len(products):,} products, {len(items):,} items, {len(events):,} events."
    )


if __name__ == "__main__":
    main()
