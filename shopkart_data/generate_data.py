import csv
import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent
ORDERS_PATH = DATA_DIR / "orders.csv"
ORDER_FIELDS = [
    "order_id",
    "order_date",
    "customer",
    "product",
    "category",
    "quantity",
    "unit_price",
    "revenue",
    "region",
    "payment_method",
]
CHANNELS = ("Website", "Mobile app", "Marketplace", "Store")
CITIES = ("Chicago", "London", "Mumbai", "Singapore", "Sydney", "Toronto")


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    with ORDERS_PATH.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not set(ORDER_FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"{ORDERS_PATH} does not have the expected order columns.")
        orders = list(reader)

    if not orders:
        raise ValueError(f"{ORDERS_PATH} contains no orders.")

    customer_names = sorted({row["customer"] for row in orders})
    customer_ids = {name: index for index, name in enumerate(customer_names, start=1)}

    products_by_name: dict[str, dict[str, str]] = {}
    for row in orders:
        product = {
            "product_name": row["product"],
            "category": row["category"],
            "unit_price": row["unit_price"],
        }
        existing = products_by_name.setdefault(row["product"], product)
        if existing != product:
            raise ValueError(f"Inconsistent catalog details for {row['product']}.")

    product_ids = {
        name: index for index, name in enumerate(sorted(products_by_name), start=1)
    }

    channel_random = random.Random(20261221)
    for row in orders:
        row["customer_id"] = str(customer_ids[row["customer"]])
        if not row.get("channel"):
            row["channel"] = channel_random.choice(CHANNELS)

    customer_random = random.Random(20261222)
    signup_start = date(2023, 1, 1)
    signup_days = (date(2024, 12, 31) - signup_start).days + 1
    customers = []
    for name in customer_names:
        customer_id = customer_ids[name]
        signup_date = signup_start + timedelta(days=customer_random.randrange(signup_days))
        customers.append(
            {
                "customer_id": customer_id,
                "customer_name": name,
                "email": f"customer{customer_id:05d}@example.com",
                "city": customer_random.choice(CITIES),
                "signup_date": signup_date.isoformat(),
            }
        )

    products = []
    for name in sorted(products_by_name):
        product = products_by_name[name]
        products.append(
            {
                "product_id": product_ids[name],
                "product_name": name,
                "category": product["category"],
                "unit_price": product["unit_price"],
            }
        )

    order_items = []
    events_path = DATA_DIR / "events.jsonl"
    event_random = random.Random(20261223)
    with events_path.open("w", encoding="utf-8", newline="\n") as event_file:
        for index, row in enumerate(orders, start=1):
            order_id = row["order_id"]
            customer_id = int(row["customer_id"])
            order_items.append(
                {
                    "item_id": index,
                    "order_id": order_id,
                    "product_id": product_ids[row["product"]],
                    "quantity": row["quantity"],
                    "unit_price": row["unit_price"],
                    "revenue": row["revenue"],
                }
            )

            order_time = datetime.combine(date.fromisoformat(row["order_date"]), time(9))
            event_rows = (
                ("order_created", order_time),
                ("payment_processed", order_time + timedelta(minutes=event_random.randint(2, 45))),
                (
                    "status_updated",
                    order_time
                    + timedelta(
                        days=event_random.randint(1, 10),
                        minutes=event_random.randint(0, 59),
                    ),
                ),
            )
            for event_index, (event_type, event_time) in enumerate(event_rows, start=1):
                event = {
                    "event_id": f"EVT-{index:06d}-{event_index}",
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "event_type": event_type,
                    "event_timestamp": event_time.isoformat(timespec="seconds"),
                    "status": row["status"],
                    "channel": row["channel"],
                }
                event_file.write(json.dumps(event, separators=(",", ":")) + "\n")

    order_output_fields = list(reader.fieldnames)
    for field in ("customer_id", "channel"):
        if field not in order_output_fields:
            order_output_fields.append(field)
    write_csv(ORDERS_PATH, order_output_fields, orders)
    write_csv(
        DATA_DIR / "customers.csv",
        ["customer_id", "customer_name", "email", "city", "signup_date"],
        customers,
    )
    write_csv(
        DATA_DIR / "products.csv",
        ["product_id", "product_name", "category", "unit_price"],
        products,
    )
    write_csv(
        DATA_DIR / "order_items.csv",
        ["item_id", "order_id", "product_id", "quantity", "unit_price", "revenue"],
        order_items,
    )

    print(
        f"Generated linked data for {len(orders):,} orders, "
        f"{len(customers):,} customers, and {len(products):,} products."
    )
    print(f"Wrote {len(orders) * 3:,} events to {events_path.name}.")


if __name__ == "__main__":
    main()
