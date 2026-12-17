"""Read-only UI adapters using the same real MCP client as the agent."""

import asyncio

from ecommerce_assistant.agents.catalog import catalog_sql
from ecommerce_assistant.config import Settings
from ecommerce_assistant.data.analytics import REFERENCE_QUERIES
from ecommerce_assistant.mcp_client import business_session

ANALYSES = {
    "Commandes par année": "orders_by_year",
    "Ventes mensuelles": "monthly",
    "Catégories de produits": "categories",
    "Modes de paiement": "payments_by_type",
    "Délais de livraison": "delivery_summary",
    "Distribution géographique": "geography",
    "Clients": "customers",
    "Vendeurs": "sellers",
}


async def analytics(settings: Settings, name: str, year: str = "") -> dict:
    """Fetch real aggregate evidence and retain the SQL actually executed."""
    key = ANALYSES[name]
    sql = REFERENCE_QUERIES.get(key)
    if sql is None:
        question = {
            "monthly": "ventes mensuelles",
            "categories": "catégories les plus vendues",
            "geography": "distribution géographique",
            "customers": "clients uniques",
            "sellers": "vendeurs",
        }[key] + (" " + year if year else "")
        sql = catalog_sql(question)
    async with business_session(settings) as client:
        return await client.call("run_sql", {"request": {"sql": sql, "limit": 100}})


def load_analytics(settings: Settings, name: str, year: str = "") -> dict:
    """Synchronous Streamlit bridge; no alternative SQL execution path."""
    return asyncio.run(analytics(settings, name, year))
