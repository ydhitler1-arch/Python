import argparse
import csv
import re
import sys
from pathlib import Path


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


def validate_email(email: str | None) -> bool:
    if not isinstance(email, str) or len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
        return False
    local, domain = email.rsplit("@", 1)
    return (
        len(local) <= 64
        and not local.startswith(".")
        and not local.endswith(".")
        and ".." not in local
        and all(len(label) <= 63 for label in domain.split("."))
    )


def is_valid_email(value: str | None) -> bool:
    return validate_email(value)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate one email or customer emails in a CSV.")
    parser.add_argument("--email", help="Validate a single email address.")
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path(__file__).resolve().parent / "customers_10000.csv",
        help="Customer CSV to check (default: customers_10000.csv).",
    )
    args = parser.parse_args()

    if args.email is not None:
        valid = is_valid_email(args.email)
        print(f"{args.email}: {'valid' if valid else 'invalid'}")
        return 0 if valid else 1

    if not args.csv.is_file():
        parser.error(f"Customer CSV not found: {args.csv}")

    invalid_rows = []
    checked = 0
    with args.csv.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or "email" not in reader.fieldnames:
            parser.error(f"{args.csv} must contain an 'email' column.")
        for line_number, row in enumerate(reader, start=2):
            checked += 1
            email = row.get("email", "")
            if not is_valid_email(email):
                invalid_rows.append((line_number, email))

    print(f"Validated {checked:,} email addresses; {len(invalid_rows)} invalid.")
    for line_number, email in invalid_rows[:20]:
        print(f"Line {line_number}: {email}")
    if len(invalid_rows) > 20:
        print(f"...and {len(invalid_rows) - 20} more.")
    return 1 if invalid_rows else 0


if __name__ == "__main__":
    sys.exit(main())
