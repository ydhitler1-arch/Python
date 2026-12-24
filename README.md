# Order Analysis Dashboard

A self-contained, browser-based dashboard for exploring sample order data. It runs locally without a server, dependencies, or network access.

## Open the dashboard

Open [`order-analysis-dashboard.html`](order-analysis-dashboard.html) in a modern web browser. The dashboard generates its sample records in the browser when it loads.

## Sample data

The dashboard creates 10,000 deterministic synthetic orders dated from January 1 through December 31, 2025. The data is illustrative and does not represent actual customers or transactions. Reloading the dashboard produces the same records.
The matching CSV used by PySpark is stored locally at [`shopkart_data/orders.csv`](shopkart_data/orders.csv).

Each order includes:

| Field | Description |
| --- | --- |
| `order_id` | Unique order identifier |
| `order_date` | Order date |
| `customer` | Sample customer name |
| `product` | Product name |
| `category` | Product category |
| `quantity` | Units in the order |
| `unit_price` | Price per unit, in USD |
| `revenue` | `quantity × unit_price`, in USD |
| `region` | Sales region |
| `payment_method` | Payment method |
| `status` | Fulfillment or return status |

## Dashboard features

- Summary metrics: gross revenue, order count, average order value, and units sold.
- Charts: monthly revenue and order count by status.
- Filters: order date range, status, region, and search by order ID, customer, or product.
- Paginated order table with adjustable page size.
- CSV export of records matching the current filters.
- Reset filters to the full 2025 sample.

The metrics, charts, and table update together as filters change. Currency is shown in USD.

## Local ShopKart data project

The `shopkart_data` folder contains linked synthetic customer, product, order, order-item, and event files. Regenerate those files, the 10,000-row customer profile CSV, and the root-level convenience copy of `orders.csv` with:

```shell
python generate_shopkart_data.py
```

Install the local Python dependencies and run the PySpark analysis:

```shell
pip install -r requirements.txt
python shopkart_data/analyze_shopkart.py
python spark_customer_analytics.py
python load_shopkart_data.py
```

The order analysis prints monthly revenue, order counts by status, and category revenue, then saves `shopkart_data/order_analytics.png`. The customer analysis summarizes activity by city, signup month, and customer. Add `--keep-alive` to either Spark analysis or the loader to leave Spark running for its web UI at `http://localhost:4040`.

Open `index.html` for project links. The customer dashboard can load `customers_10000.csv` automatically when served locally with `python -m http.server 8000` and opened at `http://localhost:8000/customers_analytics_dashboard.html`; when opened directly from disk, choose the CSV with the file picker. Validate its email addresses with `python email_validator.py`; check one address with `python email_validator.py --email name@example.com`.

Run `python scripts/validate_shopkart.py` to check the linked sample data. See [`docs/ORDER_ANALYTICS.md`](docs/ORDER_ANALYTICS.md) for setup, data semantics, and analysis instructions, and [`docs/data-dictionary.md`](docs/data-dictionary.md) for the file schemas.

Create a separate monthly delivered-orders chart with:

```shell
python shopkart_analysis.py
```

The script reads `shopkart_data/orders.csv` and saves `monthly_delivered_orders.png`. Run `python -m unittest test_email_validator.py` for the email-validator unit tests.

## Load the CSV with PySpark

With Python 3.10+ and Java 17+ installed, install PySpark and run the loader from the project root:

```shell
pip install pyspark
python load_orders.py
```

The standalone loader reads `shopkart_data/orders.csv`, prints the inferred schema and record count, displays the first 20 rows, and aggregates monthly revenue, order counts by status, and revenue by product category. To keep Spark running while viewing its web UI at `http://localhost:4040`, run `python load_orders.py --keep-alive` and stop the process when finished.