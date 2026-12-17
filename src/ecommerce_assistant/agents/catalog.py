"""Explicit no-API analytics fallback; every value still comes from real MCP SQL."""

import re
import unicodedata

from ecommerce_assistant.data.analytics import REFERENCE_QUERIES


def normalize(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c)
    )


def route_question(question: str) -> tuple[str, str]:
    """Conservative bilingual routing for the explicitly labelled no-API mode."""
    text = normalize(question)
    if re.search(r"\b(drop|delete|insert|update|attach|pragma|alter|load_extension)\b", text):
        return "OUT_OF_SCOPE", "Les écritures et opérations SQL dangereuses sont interdites."
    if ("ma commande" in text and any(w in text for w in ("annule", "statut", "suivi"))) or (
        "my order" in text and any(w in text for w in ("cancel", "where", "status"))
    ):
        return "OUT_OF_SCOPE", "Les opérations sur une commande active ne sont pas disponibles."
    analytical = any(
        word in text
        for word in (
            "2018",
            "2017",
            "2016",
            "histor",
            "categorie",
            "categories",
            "vendu",
            "vente",
            "sales",
            "nombre de commandes",
            "how many orders",
            "retard",
            "late orders",
            "monthly",
            "mensuel",
            "geograph",
            "vendeur",
            "seller",
            "clients uniques",
            "unique customers",
            "par an",
            "by year",
            "paiements par",
            "payment types",
        )
    )
    documentary = any(
        word in text
        for word in (
            "demoshop",
            "politique",
            "policy",
            "retour",
            "return",
            "refund",
            "rembours",
            "garantie",
            "warranty",
            "support",
            "shipping",
            "expedition",
            "cancellation",
            "annul",
        )
    )
    if analytical and documentary:
        return "HYBRID", ""
    if analytical:
        return "ANALYTICS", ""
    if documentary:
        return "DOCUMENTARY", ""
    return (
        "OUT_OF_SCOPE",
        "Précisez une question sur les statistiques Olist ou les politiques DemoShop.",
    )


def catalog_sql(question: str) -> str | None:
    """Supported deterministic templates are a fallback, never advertised as LLM SQL generation."""
    text = normalize(question)
    year = next(iter(re.findall(r"\b(2016|2017|2018)\b", text)), None)
    date_filter = f" WHERE substr(o.order_purchase_timestamp,1,4)='{year}'" if year else ""
    if any(w in text for w in ("annul", "cancel")):
        return "SELECT COUNT(*) AS cancelled_orders FROM orders WHERE order_status='canceled'"
    if any(w in text for w in ("categorie", "categories")):
        return (
            """SELECT COALESCE(p.product_category_name,'__missing__') AS category,
            COUNT(*) AS items, SUM(i.price_cents) AS merchandise_cents
            FROM order_items i JOIN products p ON p.product_id=i.product_id
            JOIN orders o ON o.order_id=i.order_id"""
            + date_filter
            + """
            GROUP BY p.product_category_name ORDER BY items DESC, category ASC LIMIT 5"""
        )
    if any(w in text for w in ("retard", "late orders", "delai", "delivery")):
        return REFERENCE_QUERIES["delivery_summary"]
    if any(w in text for w in ("mensuel", "monthly", "evolution", "sales", "ventes")):
        return (
            """SELECT substr(o.order_purchase_timestamp,1,7) AS month,
            COUNT(DISTINCT o.order_id) AS orders, SUM(i.price_cents) AS merchandise_cents,
            SUM(i.freight_value_cents) AS freight_cents
            FROM orders o JOIN order_items i ON o.order_id=i.order_id"""
            + date_filter
            + """
            GROUP BY month ORDER BY month"""
        )
    if any(w in text for w in ("paiement", "payment")):
        return REFERENCE_QUERIES["payments_by_type"]
    if any(w in text for w in ("geograph", "etat", "state")):
        return (
            """SELECT c.customer_state,COUNT(*) AS orders FROM orders o
            JOIN customers c ON c.customer_id=o.customer_id"""
            + date_filter
            + """
            GROUP BY c.customer_state ORDER BY orders DESC"""
        )
    if any(w in text for w in ("vendeur", "seller")):
        return """SELECT seller_id,COUNT(*) AS items,SUM(price_cents) AS merchandise_cents
            FROM order_items GROUP BY seller_id ORDER BY merchandise_cents DESC LIMIT 10"""
    if any(w in text for w in ("client", "customer")):
        return """SELECT COUNT(*) AS customer_records,
            COUNT(DISTINCT customer_unique_id) AS unique_customers FROM customers"""
    if any(w in text for w in ("produit", "product")):
        return """SELECT product_id,COUNT(*) AS items,SUM(price_cents) AS merchandise_cents
            FROM order_items GROUP BY product_id ORDER BY items DESC LIMIT 10"""
    if any(w in text for w in ("commande", "order", "annee", "year")):
        return REFERENCE_QUERIES["orders_by_year"]
    return None
