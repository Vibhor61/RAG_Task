"""
Deterministic batch evaluator for deal x card combinations.

Evaluates every retrieved deal against every candidate card
for which an applicable reward rule exists.
"""

import json
import logging
from typing import Any

from telemetry.tracing import get_tracer

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.reward_math")


def _decode_json(value, default):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            return default
    return value if value is not None else default


def calculate_effective_prices(
    deals: list[dict[str, Any]],
    cards: list[dict[str, Any]],
    reward_rules: dict[str, list[dict[str, Any]]],
    category: str,
) -> dict[str, Any]:
    """
    Exhaustively evaluate every deal x candidate-card combination.
    """
    deals = _decode_json(deals, [])
    cards = _decode_json(cards, [])
    reward_rules = _decode_json(reward_rules, {})

    with tracer.start_as_current_span("tool.calculate_effective_prices") as span:
        span.set_attribute("category", category)
        span.set_attribute("deal_count", len(deals))
        span.set_attribute("card_count", len(cards))

        evaluations: list[dict[str, Any]] = []
        normalized_category = category.strip().lower()

        for deal in deals:
            deal_price = float(deal["deal_price"])
            cashback = float(deal.get("cashback", 0.0))

            for card in cards:
                card_id = card["card_id"]
                card_name = card["card_name"]

                raw_rules = reward_rules.get(card_id, reward_rules) if isinstance(reward_rules, dict) else reward_rules
                rule_list: list[dict[str, Any]] = []

                if isinstance(raw_rules, list):
                    rule_list = raw_rules
                elif isinstance(raw_rules, dict):
                    for k, v in raw_rules.items():
                        if isinstance(v, dict):
                            rule_list.append({
                                "category": k,
                                "multiplier": float(v.get("multiplier", 0.0)),
                                "cap": float(v.get("cap", 0.0)),
                            })
                        elif k in ["multiplier", "cap"]:
                            rule_list.append({
                                "category": normalized_category,
                                "multiplier": float(raw_rules.get("multiplier", 0.0)),
                                "cap": float(raw_rules.get("cap", 0.0)),
                            })
                            break

                rule = next(
                    (
                        r
                        for r in rule_list
                        if str(r.get("category", "")).strip().lower() == normalized_category
                    ),
                    None,
                )
                if rule is None:
                    continue

                multiplier = float(rule["multiplier"])
                cap = float(rule["cap"])
                raw_reward = deal_price * multiplier
                card_reward = min(raw_reward, cap)
                effective_price = deal_price - cashback - card_reward

                evaluations.append(
                    {
                        "deal_id": deal.get("deal_id", "D001"),
                        "source": deal.get("source", "offer"),
                        "deal_price": round(deal_price, 2),
                        "cashback": round(cashback, 2),
                        "card_id": card_id,
                        "card_name": card_name,
                        "category": rule["category"],
                        "multiplier": multiplier,
                        "multiplier_pct": round(multiplier * 100, 2),
                        "cap": round(cap, 2),
                        "card_reward": round(card_reward, 2),
                        "effective_price": round(effective_price, 2),
                        "cap_reached": raw_reward >= cap,
                    }
                )

        evaluations.sort(key=lambda x: x["effective_price"])

        result = {
            "status": "success" if evaluations else "no_valid_combinations",
            "count": len(evaluations),
            "best_option": evaluations[0] if evaluations else None,
            "evaluations": evaluations,
        }

        with tracer.start_as_current_span("tool.calculate_effective_prices.summary") as summary_span:
            summary_span.set_attribute("evaluation_count", len(evaluations))
            summary_span.set_attribute("best_option_found", evaluations[0] is not None)
            if evaluations:
                summary_span.set_attribute("best_effective_price", evaluations[0]["effective_price"])

        return result