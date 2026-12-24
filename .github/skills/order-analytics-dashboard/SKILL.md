---
name: order-analytics-dashboard
description: Generate or analyze synthetic order datasets and build a useful interactive dashboard for them. Use when asked to create sample order data, visualize order or sales performance, or make a dashboard from an orders CSV.
---

# Order analytics dashboard

Build local order analytics that fit the user's existing project and dataset.

## Workflow

1. Inspect the repository, current order data, dashboard, and documentation before changing files.
2. Treat supplied data as the source of truth. Preserve its schema and identify any differences from a reference dataset instead of silently renaming or inventing fields.
3. Use synthetic, reproducible IDs and fictional non-identifying data when generation is requested. Keep related customer, product, order-item, and event keys consistent.
4. Prefer a local standalone HTML dashboard when no app framework exists. Provide a clear CSV picker for direct-file use and document local-server use when browser fetch is needed.
5. Add useful summaries such as revenue, order counts, average order value, monthly trends, status and category performance. Define what each measure includes.
6. Document how to regenerate and analyze the data. Validate row counts, foreign-key links, calculations, dashboard loading, and the applicable analysis command.

## Guardrails

- Never overwrite existing datasets or dashboards without inspecting them; use a distinct file when schemas or semantics differ.
- Label generated data as synthetic and use reserved example domains for synthetic email addresses.
- Do not add columns such as tax, discount, shipping, or order totals unless the source data provides them or a documented generator computes them.
- Keep project work local unless the user explicitly asks to publish it.
