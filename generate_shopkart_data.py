import csv
import random
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "shopkart_data"
CUSTOMER_COUNT = 10_000
CITIES = ("Chicago", "London", "Mumbai", "Singapore", "Sydney", "Toronto")
FIRST_NAMES = ("Alex", "Avery", "Cameron", "Casey", "Drew", "Jamie", "Jordan", "Morgan", "Quinn", "Riley", "Sam", "Taylor")
LAST_NAMES = ("Brown", "Clark", "Davis", "Garcia", "Hall", "Johnson", "Lee", "Lewis", "Miller", "Smith", "Wilson", "Young")


def main() -> None:
    subprocess.run(
        [sys.executable, str(DATA_DIR / "generate_data.py")],
        check=True,
    )

    customer_path = DATA_DIR / "customers.csv"
    with customer_path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or "customer_id" not in reader.fieldnames:
            raise ValueError(f"{customer_path} is missing the customer_id column.")
        customers = list(reader)

    if len(customers) > CUSTOMER_COUNT:
        raise ValueError(f"{customer_path} already has more than {CUSTOMER_COUNT} customers.")

    randomizer = random.Random(20261224)
    signup_start = date(2024, 1, 1)
    signup_days = (date(2026, 12, 31) - signup_start).days + 1
    for customer_id in range(len(customers) + 1, CUSTOMER_COUNT + 1):
        first = FIRST_NAMES[(customer_id * 7) % len(FIRST_NAMES)]
        last = LAST_NAMES[(customer_id * 11) % len(LAST_NAMES)]
        customers.append(
            {
                "customer_id": str(customer_id),
                "customer_name": f"{first} {last} {customer_id:05d}",
                "email": f"customer{customer_id:05d}@example.com",
                "city": randomizer.choice(CITIES),
                "signup_date": (
                    signup_start + timedelta(days=randomizer.randrange(signup_days))
                ).isoformat(),
            }
        )

    with (ROOT / "customers_10000.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=["customer_id", "customer_name", "email", "city", "signup_date"],
        )
        writer.writeheader()
        writer.writerows(customers)

    shutil.copyfile(DATA_DIR / "orders.csv", ROOT / "orders.csv")
    print(f"Generated {len(customers):,} customer profiles in customers_10000.csv.")
    print("Copied the current orders table to orders.csv at the project root.")


if __name__ == "__main__":
    main()
