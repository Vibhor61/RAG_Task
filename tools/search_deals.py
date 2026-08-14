"""
Tool: search_deals(brand)

Queries PostgreSQL for all deals under a given brand.
100% deterministic Python/SQL — no LLM.
Returns brand context once at top level, with lean deal records.
"""

import logging
from typing import Any

from telemetry.tracing import get_tracer
from tools.db import get_db_cursor

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.search_deals")


def search_deals(brand: str) -> dict[str, Any]:
    """
    Fetch all active deals for a given brand.
    """
    with tracer.start_as_current_span("tool.search_deals") as span:
        span.set_attribute("brand", brand)
        try:
            with tracer.start_as_current_span("db.query_deals_by_brand"):
                with get_db_cursor() as cur:
                    sql = """
                        SELECT d.deal_id, d.product_id, p.product, p.brand, p.category,
                                d.source, d.base_price, d.discount, d.cashback, d.deal_price, d.description
                        FROM deals d
                        JOIN products p ON d.product_id = p.product_id
                        WHERE LOWER(p.brand) = LOWER(%s)
                        ORDER BY d.deal_price ASC;
                    """
                    cur.execute(sql, (brand,))
                    rows = cur.fetchall()

            deals = [
                {
                    "deal_id": row[0],
                    "product_id": row[1],
                    "product": row[2],
                    "category": row[4],
                    "source": row[5],
                    "base_price": float(row[6]),
                    "discount": float(row[7]),
                    "cashback": float(row[8]),
                    "deal_price": float(row[9]),
                    "description": row[10],
                }
                for row in rows
            ]

            span.set_attribute("deal_count", len(deals))

            return {
                "status": "success",
                "brand": brand,
                "count": len(deals),
                "deals": deals,
            }
        except Exception as e:
            logger.error("search_deals failed for brand=%r: %s", brand, e)
            span.record_exception(e)
            return {"status": "error", "message": str(e), "brand": brand, "deals": []}
