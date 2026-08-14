"""
Tool: get_reward_rules(card)

Fetches category multipliers and caps for a specific card.
100% deterministic Python/SQL — no LLM.
"""

import logging
from typing import Any

from telemetry.tracing import get_tracer
from tools.db import get_db_cursor

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.get_reward_rules")


def get_reward_rules(card: str) -> dict[str, Any]:
    """
    Fetch all category reward rules (multipliers and caps) for a specific card.
    """
    with tracer.start_as_current_span("tool.get_reward_rules") as span:
        span.set_attribute("card_query", card)
        try:
            with tracer.start_as_current_span("db.query_reward_rules"):
                with get_db_cursor() as cur:
                    sql = """
                        SELECT c.card_id, c.card_name, r.category, r.multiplier, r.cap
                        FROM cards c
                        JOIN reward_rules r ON c.card_id = r.card_id
                        WHERE c.card_id = %s OR LOWER(c.card_name) LIKE LOWER(%s);
                    """
                    card_param = f"%{card.strip()}%"
                    cur.execute(sql, (card, card_param))
                    rows = cur.fetchall()

            if not rows:
                return {
                    "status": "card_not_found",
                    "query": card,
                    "rules": [],
                }

            card_id, card_name = rows[0][0], rows[0][1]
            rules = [
                {
                    "category": row[2],
                    "multiplier": float(row[3]),
                    "multiplier_pct": f"{float(row[3]) * 100:.1f}%",
                    "cap": float(row[4]),
                }
                for row in rows
            ]

            span.set_attribute("card_id", card_id)
            span.set_attribute("card_name", card_name)
            span.set_attribute("rule_count", len(rules))

            return {
                "status": "success",
                "card_id": card_id,
                "card_name": card_name,
                "rules": rules,
            }
        except Exception as e:
            logger.error("get_reward_rules failed for card=%r: %s", card, e)
            span.record_exception(e)
            return {"status": "error", "message": str(e), "rules": []}
