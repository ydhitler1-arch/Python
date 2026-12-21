# Order Analysis Dashboard

A self-contained, browser-based dashboard for exploring sample order data. It runs locally without a server, dependencies, or network access.

## Open the dashboard

Open [`order-analysis-dashboard.html`](order-analysis-dashboard.html) in a modern web browser. The dashboard generates its sample records in the browser when it loads.

## Sample data

The dashboard creates 10,000 deterministic synthetic orders dated from January 1 through December 31, 2025. The data is illustrative and does not represent actual customers or transactions. Reloading the dashboard produces the same records.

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