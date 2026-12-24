# ShopKart order analytics

This project contains local, synthetic data and browser dashboards for exploring order and customer activity. It needs no database or cloud service. The included customer emails use the reserved `example.com` domain.

## Order data

`shopkart_data/orders.csv` is the canonical 10,000-row order dataset. `orders.csv` at the repository root is a convenience copy. Each row represents one order.

| Column | Description |
| --- | --- |
| `order_id` | Unique order identifier |
| `order_date` | Order date in `YYYY-MM-DD` |
| `customer` | Synthetic customer display name |
| `category`, `product` | Product category and product name |
| `quantity` | Units in the order |
| `unit_price`, `revenue` | USD unit price and order revenue |
| `region`, `payment_method`, `status` | Synthetic order attributes |
| `customer_id` | Local generated customer key |
| `channel` | Synthetic channel assigned by the data generator |

`order_items.csv` has one item row per order and references `products.csv` by `product_id`. `customers.csv` contains the distinct customers in the order sample. `events.jsonl` has three synthetic events per order. `customers_10000.csv` is a separate 10,000-row customer profile dataset used by the customer dashboard and customer analytics script; it is not the same as the 144 customers associated with the existing orders.

## Generate linked sample tables

From the project root, run:

```powershell
python generate_shopkart_data.py
```

This regenerates the linked order tables and events under `shopkart_data`, the customer profile file, and the root convenience copy. Values are reproducible from fixed random seeds.

## Browser dashboards

- Open `order-analysis-dashboard.html` for the interactive order dashboard. It generates its deterministic order sample in the browser.
- Open `customers_analytics_dashboard.html` to explore customer profiles. When the project is served locally, it loads `customers_10000.csv` automatically; when opened as a file, use the CSV picker.
- Open `index.html` for project navigation.

To serve the project locally and allow browser CSV loading:

```powershell
python -m http.server 8000
```

Open `http://localhost:8000/` in your browser.

## PySpark analysis

Use Python 3.10+, Java 17+, and the dependencies in `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
python shopkart_data/analyze_shopkart.py
python spark_customer_analytics.py
python load_shopkart_data.py
```

The order analysis reports monthly revenue, order counts by status, and category revenue, then saves `shopkart_data/order_analytics.png`. The customer analysis reports customer and order totals by city, signup counts by month, and the top 10 customers by revenue. The loader prints table counts, the order schema, and sample orders. Append `--keep-alive` to a Spark command to keep its UI available while the process runs at `http://localhost:4040`.

## Monthly delivered-order chart

`shopkart_analysis.py` filters orders where `status` is `Delivered`, groups them by calendar month, and creates a bar chart. It uses the project’s actual order schema.

```powershell
python shopkart_analysis.py
python shopkart_analysis.py --input orders.csv --output monthly_delivered_orders.png
```

The CSV must include `order_date` and `status`.

## Email validation and checks

`email_validator.py` exposes `validate_email(email) -> bool` for basic format validation. It does not verify that a mailbox exists.

```powershell
python -m unittest test_email_validator.py
python email_validator.py
python scripts/validate_shopkart.py
```

## Schema note

This dataset differs from the comparison repository’s root-level order CSV: it does not contain `order_status`, `order_total`, tax, discount, shipping, or shipping-address columns. Use `status` and `revenue` with this project; do not infer missing financial fields from them.
