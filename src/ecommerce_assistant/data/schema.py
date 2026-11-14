"""Explicit Olist schema; money is stored as integer centavos alongside raw text."""

from dataclasses import dataclass
from sqlite3 import Connection


@dataclass(frozen=True)
class TableSpec:
    """Expected source columns, storage types and candidate relational key."""

    filename: str
    columns: tuple[str, ...]
    integers: tuple[str, ...] = ()
    reals: tuple[str, ...] = ()
    money: tuple[str, ...] = ()
    dates: tuple[str, ...] = ()
    primary_key: tuple[str, ...] = ()


TABLES = {
    "customers": TableSpec(
        "olist_customers_dataset.csv",
        ("customer_id", "customer_unique_id", "customer_zip_code_prefix",
         "customer_city", "customer_state"), primary_key=("customer_id",),
    ),
    "sellers": TableSpec(
        "olist_sellers_dataset.csv",
        ("seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"),
        primary_key=("seller_id",),
    ),
    "category_translation": TableSpec(
        "product_category_name_translation.csv",
        ("product_category_name", "product_category_name_english"),
        primary_key=("product_category_name",),
    ),
    "products": TableSpec(
        "olist_products_dataset.csv",
        ("product_id", "product_category_name", "product_name_lenght",
         "product_description_lenght", "product_photos_qty", "product_weight_g",
         "product_length_cm", "product_height_cm", "product_width_cm"),
        integers=("product_name_lenght", "product_description_lenght", "product_photos_qty",
                  "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"),
        primary_key=("product_id",),
    ),
    "orders": TableSpec(
        "olist_orders_dataset.csv",
        ("order_id", "customer_id", "order_status", "order_purchase_timestamp",
         "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date",
         "order_estimated_delivery_date"),
        dates=("order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
               "order_delivered_customer_date", "order_estimated_delivery_date"),
        primary_key=("order_id",),
    ),
    "order_items": TableSpec(
        "olist_order_items_dataset.csv",
        ("order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date",
         "price", "freight_value"), integers=("order_item_id",),
        money=("price", "freight_value"), dates=("shipping_limit_date",),
        primary_key=("order_id", "order_item_id"),
    ),
    "order_payments": TableSpec(
        "olist_order_payments_dataset.csv",
        ("order_id", "payment_sequential", "payment_type", "payment_installments",
         "payment_value"), integers=("payment_sequential", "payment_installments"),
        money=("payment_value",), primary_key=("order_id", "payment_sequential"),
    ),
    "order_reviews": TableSpec(
        "olist_order_reviews_dataset.csv",
        ("review_id", "order_id", "review_score", "review_comment_title", "review_comment_message",
         "review_creation_date", "review_answer_timestamp"), integers=("review_score",),
        dates=("review_creation_date", "review_answer_timestamp"),
    ),
    "geolocation": TableSpec(
        "olist_geolocation_dataset.csv",
        ("geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng",
         "geolocation_city", "geolocation_state"),
        reals=("geolocation_lat", "geolocation_lng"),
    ),
}

# Child table, child column, parent table, parent column.
RELATIONSHIPS = (
    ("orders", "customer_id", "customers", "customer_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("order_items", "seller_id", "sellers", "seller_id"),
    ("order_payments", "order_id", "orders", "order_id"),
    ("order_reviews", "order_id", "orders", "order_id"),
)


def create_schema(connection: Connection) -> None:
    """Create typed tables with enforced keys and mandatory relationship columns."""
    connection.execute("PRAGMA foreign_keys = ON")
    for table, spec in TABLES.items():
        definitions = []
        if not spec.primary_key:
            definitions.append('"source_row_number" INTEGER PRIMARY KEY')
        required = set(spec.primary_key) | {
            column for child, column, _, _ in RELATIONSHIPS if child == table
        } | set(spec.money)
        for column in spec.columns:
            kind = "INTEGER" if column in spec.integers else (
                "REAL" if column in spec.reals else "TEXT"
            )
            suffix = " NOT NULL" if column in required else ""
            definitions.append(f'"{column}" {kind}{suffix}')
        definitions.extend(f'"{column}_cents" INTEGER NOT NULL' for column in spec.money)
        if spec.primary_key:
            key = ", ".join(f'"{column}"' for column in spec.primary_key)
            definitions.append(f"PRIMARY KEY ({key})")
        for child, column, parent, target in RELATIONSHIPS:
            if child == table:
                definitions.append(f'FOREIGN KEY ("{column}") REFERENCES "{parent}"("{target}")')
        connection.execute(f'CREATE TABLE "{table}" ({", ".join(definitions)})')
    for table, column, _, _ in RELATIONSHIPS:
        connection.execute(f'CREATE INDEX "idx_{table}_{column}" ON "{table}"("{column}")')
    connection.execute("CREATE INDEX idx_orders_purchase ON orders(order_purchase_timestamp)")
    connection.execute("CREATE INDEX idx_products_category ON products(product_category_name)")
