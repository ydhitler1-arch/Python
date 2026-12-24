# ShopKart sample data

All records are deterministic synthetic examples. Email addresses use the reserved `example.com` domain.

| File | Grain | Key fields |
| --- | --- | --- |
| `shopkart_data/orders.csv` | One row per order | `order_id`, `customer_id`, `order_date`, `status`, `channel`, and the order-analysis fields |
| `shopkart_data/order_items.csv` | One row per order item | `item_id`, `order_id`, `product_id`, `quantity`, `unit_price`, `revenue` |
| `shopkart_data/customers.csv` | One row per customer linked to the orders | `customer_id`, `customer_name`, `email`, `city`, `signup_date` |
| `shopkart_data/products.csv` | One row per product in the existing order sample | `product_id`, `product_name`, `category`, `unit_price` |
| `shopkart_data/events.jsonl` | Three events per order | `event_id`, `order_id`, `customer_id`, `event_type`, `event_timestamp`, `status`, `channel` |
| `customers_10000.csv` | One row per synthetic customer profile | `customer_id`, `customer_name`, `email`, `city`, `signup_date` |

`generate_shopkart_data.py` regenerates the linked files and the 10,000-row customer profile dataset. The root `orders.csv` is a convenience copy of `shopkart_data/orders.csv`.
