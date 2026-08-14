"""
Tool: compare_prices(product_id)

Compares all deals for a specific product.
100% deterministic Python/SQL — no LLM.
Returns product metadata once at top level, with lean deal records.
"""

import logging
from typing import Any

from telemetry.tracing import get_tracer
from tools.db import get_db_cursor

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.compare_prices")


def compare_prices(product_id: str) -> dict[str, Any]:
    """
    Compare all available deals for a specific product.
    """
    with tracer.start_as_current_span("tool.compare_prices") as span:
        span.set_attribute("product_id", product_id)
        try:
            with tracer.start_as_current_span("db.query_deals_by_product"):
                with get_db_cursor() as cur:
                    sql = """
                        SELECT d.deal_id, p.product_id, p.product, p.brand, p.category,
                                d.source, d.base_price, d.discount, d.cashback, d.deal_price, d.description
                        FROM deals d
                        JOIN products p ON d.product_id = p.product_id
                        WHERE p.product_id = %s OR LOWER(p.product) = LOWER(%s)
                        ORDER BY d.deal_price ASC;
                    """
                    cur.execute(sql, (product_id, product_id))
                    rows = cur.fetchall()

            if not rows:
                span.set_attribute("deal_count", 0)
                return {
                    "status": "no_deals_found",
                    "product_id": product_id,
                    "deals": [],
                }

            first = rows[0]
            deals = [
                {
                    "deal_id": row[0],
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
            span.set_attribute("product_name", first[2])
            span.set_attribute("brand", first[3])
            span.set_attribute("category", first[4])

            return {
                "status": "success",
                "product_id": first[1],
                "product": first[2],
                "brand": first[3],
                "category": first[4],
                "count": len(deals),
                "deals": deals,
            }
        except Exception as e:
            logger.error("compare_prices failed for product_id=%r: %s", product_id, e)
            span.record_exception(e)
            return {"status": "error", "message": str(e), "deals": []}
