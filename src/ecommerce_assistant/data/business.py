"""Public Olist schema and units shared by SQL, MCP, prompts and the UI."""

from ecommerce_assistant.data.schema import RELATIONSHIPS, TABLES


def allowed_schema() -> dict[str, dict[str, str]]:
    """Return only application tables and explicitly declared storage columns."""
    schema = {}
    for name, spec in TABLES.items():
        columns = {
            c: "INTEGER" if c in spec.integers else "REAL" if c in spec.reals else "TEXT"
            for c in spec.columns
        }
        columns.update({c + "_cents": "INTEGER" for c in spec.money})
        if not spec.primary_key:
            columns["source_row_number"] = "INTEGER"
        schema[name] = columns
    return schema


def explain_business_schema() -> dict:
    """Describe grain, joins and historical monetary conventions, without reading secrets."""
    return {
        "source": "Olist historical transactions; not DemoShop policies",
        "tables": allowed_schema(),
        "relationships": RELATIONSHIPS,
        "units": {
            "*_cents": "integer BRL centavos; divide by 100 only for display",
            "*_days": "elapsed calendar days",
            "price": "raw CSV decimal text, use price_cents for sums",
        },
        "grain": {
            "orders": "one row per order",
            "order_items": "one row per order_id/order_item_id",
            "order_payments": "one row per order_id/payment_sequential",
            "customers": "customer_id is per-order; customer_unique_id identifies repeat customers",
            "geolocation": "zip prefixes are not unique; aggregate before joining",
        },
        "kpis": {
            "merchandise": "SUM(order_items.price_cents); not accounting revenue",
            "freight": "SUM(order_items.freight_value_cents)",
            "payments": "SUM(order_payments.payment_value_cents); distinct from merchandise",
            "late": "delivered actual timestamp > estimated delivery timestamp",
            "delivery_days": "julianday(actual delivery)-julianday(purchase), delivered orders",
        },
        "join_warning": "Aggregate items and payments separately by order before joining; "
        "joining both raw 1:N tables multiplies amounts.",
        "status_warning": (
            "State the selected statuses explicitly; default fixed references include all."
        ),
    }
