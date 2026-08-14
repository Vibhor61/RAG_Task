"""
Tool: best_card(amount)

Returns a small set of candidate credit cards for a given transaction amount.
Deterministic candidate selection tool — does NOT take category, does NOT calculate
final reward, and does NOT declare a global winning card.
"""

import logging
from typing import Any

from telemetry.tracing import get_tracer
from tools.db import get_db_cursor

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.best_card")


def best_card(amount: float) -> dict[str, Any]:
    """
    Selects top candidate credit cards for a transaction amount.
    """
    with tracer.start_as_current_span("tool.best_card") as span:
        span.set_attribute("amount", amount)
        try:
            with tracer.start_as_current_span("db.query_best_cards"):
                with get_db_cursor() as cur:
                    sql = """
                        SELECT c.card_id, c.card_name,
                                MAX(LEAST(%s * r.multiplier, r.cap)) as max_potential_reward
                        FROM cards c
                        JOIN reward_rules r ON c.card_id = r.card_id
                        GROUP BY c.card_id, c.card_name
                        ORDER BY max_potential_reward DESC, c.card_name ASC
                        LIMIT 3;
                    """
                    cur.execute(sql, (amount,))
                    rows = cur.fetchall()

            candidate_cards = [{"card_id": row[0], "card_name": row[1]} for row in rows]
            span.set_attribute("candidate_card_count", len(candidate_cards))

            return {
                "status": "success",
                "amount": amount,
                "candidate_cards": candidate_cards,
                "note": (
                    "These are top candidate cards based on potential reward capacity. "
                    "Use get_reward_rules(card) to fetch authoritative category rules "
                    "and calculate_effective_price to compute the exact winner."
                ),
            }
        except Exception as e:
            logger.error("best_card failed for amount=%r: %s", amount, e)
            span.record_exception(e)
            return {"status": "error", "message": str(e), "candidate_cards": []}
