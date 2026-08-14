"""
LangGraph Planner Agent Builder using ChatGroq.

Constructs a multi-turn reactive agent graph using LangGraph StateGraph, ToolNode, and MemorySaver.
Caps maximum tool steps to prevent infinite execution loops.
"""

import os
import time
import logging
import ast
import json
from typing import Literal

from langchain_core.messages import AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from contracts import AgentState
from agent.prompt import SYSTEM_PROMPT
from agent.tools_wrapper import all_tools
from tools.compare_prices import compare_prices
from tools.best_card import best_card
from tools.get_reward_rules import get_reward_rules
from tools.reward_math import calculate_effective_prices

logger = logging.getLogger(__name__)

# Maximum allowed tool execution loops per turn to prevent infinite loops
MAX_RECURSION_LIMIT = 8


def _parse_payload(content):
    """Parse JSON or literal eval payload from string or data structures."""
    if isinstance(content, (dict, list)):
        return content
    if isinstance(content, str):
        try:
            return json.loads(content)
        except Exception:
            try:
                return ast.literal_eval(content)
            except Exception:
                return None
    return None


def _latest_tool_payload(messages, tool_name: str):
    for message in reversed(messages):
        if getattr(message, "type", None) == "tool" and getattr(message, "name", None) == tool_name:
            payload = _parse_payload(getattr(message, "content", None))
            if isinstance(payload, dict):
                return payload
    return None


def _all_tool_payloads(messages, tool_name: str) -> list[dict]:
    payloads = []
    for message in messages:
        if getattr(message, "type", None) == "tool" and getattr(message, "name", None) == tool_name:
            payload = _parse_payload(getattr(message, "content", None))
            if isinstance(payload, dict):
                payloads.append(payload)
    return payloads


def _latest_calculator_args(messages) -> dict:
    for message in reversed(messages):
        if getattr(message, "type", None) != "ai":
            continue
        for tool_call in reversed(getattr(message, "tool_calls", []) or []):
            if tool_call.get("name") == "calculate_effective_price_tool":
                return tool_call.get("args") or {}
    return {}


def _latest_tool_batch_names(messages) -> list[str]:
    last_ai_idx = None
    for idx in range(len(messages) - 1, -1, -1):
        message = messages[idx]
        if getattr(message, "type", None) == "ai" and getattr(message, "tool_calls", None):
            last_ai_idx = idx
            break
    if last_ai_idx is None:
        return []

    names = []
    for message in messages[last_ai_idx + 1:]:
        if getattr(message, "type", None) == "tool":
            name = getattr(message, "name", None)
            if name:
                names.append(name)
    return names


def _latest_user_text(messages) -> str:
    for message in reversed(messages):
        if getattr(message, "type", None) == "human":
            return str(getattr(message, "content", "") or "")
    return ""


def _is_optimization_intent(text: str) -> bool:
    lowered = text.lower()
    return any(
        token in lowered
        for token in [
            "cheapest",
            "best deal",
            "best offer",
            "best way",
            "way to buy",
            "way to pay",
            "effective price",
            "final price",
            "with card",
            "credit card",
            "cashback",
        ]
    )


def _is_compare_only_intent(text: str) -> bool:
    lowered = text.lower()
    compare_terms = ["compare", "prices", "price of", "offers for", "deals for"]
    return any(token in lowered for token in compare_terms) and not _is_optimization_intent(text)


def _format_deal_line(deal: dict, include_product: bool = False) -> str:
    product = f"{deal.get('product')} - " if include_product and deal.get("product") else ""
    return (
        f"- {product}[{deal.get('deal_id')}] - {deal.get('source', 'offer')}: "
        f"deal price INR {float(deal.get('deal_price', 0.0)):,.2f}, "
        f"cashback INR {float(deal.get('cashback', 0.0)):,.2f}"
    )


def _format_effective_price_answer(calc_result: dict, compare_result: dict | None) -> str:
    best = calc_result.get("best_option")
    if not best:
        return "no reliable deal found"

    product_name = (compare_result or {}).get("product") or "selected product"
    product_category = best.get("category") or (compare_result or {}).get("category") or "unknown"
    source = best.get("source", "offer")

    deal_price_fmt = f"INR {float(best['deal_price']):,.2f}"
    cashback_fmt = f"INR {float(best.get('cashback', 0.0)):,.2f}"
    card_reward_fmt = f"INR {float(best['card_reward']):,.2f}"
    effective_price_fmt = f"INR {float(best['effective_price']):,.2f}"
    cap_fmt = f"INR {float(best['cap']):,.2f}"

    lines = [
        "**Best Recommendation**",
        (
            f"The cheapest way to buy {product_name} is deal "
            f"[{best['deal_id']}] - {source} with {best['card_name']} "
            f"({best['card_id']}), for an effective price of "
            f"{effective_price_fmt}."
        ),
        "",
        "**Deal Details**",
        f"Product: {product_name} ({product_category})",
        f"Deal: [{best['deal_id']}] - {source}",
        f"Deal price: {deal_price_fmt}",
        f"Direct cashback: {cashback_fmt}",
        "",
        "**Card Reward Breakdown**",
        f"Card: {best['card_name']} ({best['card_id']})",
        f"Reward rule: {best['multiplier_pct']}% capped at {cap_fmt}",
        f"Card reward applied: {card_reward_fmt}",
        "",
        "**Calculation**",
        (
            f"{deal_price_fmt} - {cashback_fmt} cashback - {card_reward_fmt} card reward = "
            f"{effective_price_fmt}"
        ),
    ]

    alternatives = [
        item
        for item in calc_result.get("evaluations", [])[1:4]
        if item.get("deal_id") != best.get("deal_id") or item.get("card_id") != best.get("card_id")
    ]
    if alternatives:
        lines.extend(["", "**Next Best Options**"])
        for item in alternatives:
            alt_price = f"INR {float(item['effective_price']):,.2f}"
            lines.append(
                f"- [{item['deal_id']}] - {item.get('source', 'offer')} with "
                f"{item['card_name']} ({item['card_id']}): {alt_price}"
            )

    return "\n".join(lines)


def _format_search_deals_answer(result: dict) -> str:
    if result.get("status") != "success" or not result.get("deals"):
        return "no reliable deal found"

    brand = result.get("brand", "the selected brand")
    deals = sorted(result.get("deals", []), key=lambda d: float(d.get("deal_price", 0.0)))
    lowest_price = f"INR {float(deals[0]['deal_price']):,.2f}"
    lines = [
        f"**{brand} Deals**",
        f"Found {len(deals)} deal(s). Lowest listed deal price: {lowest_price}.",
        "",
        "**Deals**",
    ]
    lines.extend(_format_deal_line(deal, include_product=True) for deal in deals[:8])
    return "\n".join(lines)


def _format_compare_prices_answer(result: dict) -> str:
    if result.get("status") != "success" or not result.get("deals"):
        return "no reliable deal found"

    product = result.get("product", "selected product")
    category = result.get("category", "unknown")
    deals = sorted(result.get("deals", []), key=lambda d: float(d.get("deal_price", 0.0)))
    lowest_price = f"INR {float(deals[0]['deal_price']):,.2f}"
    lines = [
        f"**Price Comparison: {product}**",
        f"Category: {category}",
        f"Lowest listed deal price: {lowest_price} via [{deals[0]['deal_id']}] - {deals[0].get('source', 'offer')}.",
        "",
        "**Deals**",
    ]
    lines.extend(_format_deal_line(deal) for deal in deals)
    return "\n".join(lines)


def _format_best_card_answer(result: dict) -> str:
    if result.get("status") != "success" or not result.get("candidate_cards"):
        return "no reliable deal found"

    amt = f"INR {float(result.get('amount', 0.0)):,.2f}"
    lines = [
        "**Candidate Cards**",
        f"Transaction amount: {amt}",
        "",
        "**Cards**",
    ]
    for card in result.get("candidate_cards", []):
        lines.append(f"- {card.get('card_name')} ({card.get('card_id')})")
    lines.append("")
    lines.append("These are candidates only; exact winner depends on category reward rules and deal cashback.")
    return "\n".join(lines)


def _format_reward_rules_answer(result: dict) -> str:
    if result.get("status") != "success" or not result.get("rules"):
        return "no reliable deal found"

    lines = [
        f"**Reward Rules: {result.get('card_name')} ({result.get('card_id')})**",
        "",
        "**Categories**",
    ]
    for rule in result.get("rules", []):
        multiplier_pct = rule.get("multiplier_pct")
        if multiplier_pct is None:
            multiplier_pct = f"{float(rule.get('multiplier', 0.0)) * 100:.1f}%"
        cap_str = f"INR {float(rule.get('cap', 0.0)):,.2f}"
        lines.append(f"- {rule.get('category')}: {multiplier_pct}, cap {cap_str}")
    return "\n".join(lines)


def _format_grounding_answer(result: dict) -> str:
    if result.get("status") != "grounded" or not result.get("product"):
        return "no reliable deal found"

    product = result["product"]
    return "\n".join(
        [
            "**Grounded Product**",
            f"Product: {product.get('product')} ({product.get('product_id')})",
            f"Brand: {product.get('brand')}",
            f"Category: {product.get('category')}",
            f"Confidence: {result.get('confidence_score')}",
        ]
    )


def _authoritative_effective_price_result(messages) -> tuple[dict | None, dict | None]:
    """Recompute from previous tool outputs so the final answer never trusts LLM-repacked math."""
    grounding_result = _latest_tool_payload(messages, "entity_grounding_tool")
    compare_result = _latest_tool_payload(messages, "compare_prices_tool")
    best_card_result = _latest_tool_payload(messages, "best_card_tool")
    calculator_result = _latest_tool_payload(messages, "calculate_effective_price_tool")

    grounded_product = None
    if grounding_result and grounding_result.get("status") == "grounded":
        grounded_product = grounding_result.get("product") or {}

    if grounded_product:
        grounded_id = grounded_product.get("product_id")
        compared_id = (compare_result or {}).get("product_id")
        if grounded_id and compared_id != grounded_id:
            compare_result = compare_prices(grounded_id)

    if not compare_result:
        return calculator_result, compare_result

    deals = compare_result.get("deals") or []
    calc_args = _latest_calculator_args(messages)
    arg_cards = _parse_payload(calc_args.get("cards"))

    lowest_deal_price = min((float(deal["deal_price"]) for deal in deals), default=None)
    best_card_amount = (best_card_result or {}).get("amount")
    if lowest_deal_price is not None and (
        not best_card_result
        or best_card_amount is None
        or abs(float(best_card_amount) - lowest_deal_price) > 0.01
    ):
        best_card_result = best_card(lowest_deal_price)

    if not best_card_result:
        return calculator_result, compare_result

    cards = best_card_result.get("candidate_cards") or []
    if isinstance(arg_cards, list) and len(arg_cards) == 1:
        cards = arg_cards

    rules_by_card: dict[str, list[dict]] = {}
    card_names_by_id: dict[str, str] = {}
    for rules_result in _all_tool_payloads(messages, "get_reward_rules_tool"):
        if rules_result.get("status") != "success":
            continue
        card_id = rules_result.get("card_id")
        if not card_id:
            continue
        rules_by_card[card_id] = rules_result.get("rules") or []
        if rules_result.get("card_name"):
            card_names_by_id[card_id] = rules_result["card_name"]

    hydrated_cards = []
    for card in cards:
        card_id = card.get("card_id")
        if not card_id:
            continue
        hydrated_cards.append(
            {
                "card_id": card_id,
                "card_name": card_names_by_id.get(card_id, card.get("card_name", card_id)),
            }
        )

    for card in hydrated_cards:
        card_id = card["card_id"]
        if card_id in rules_by_card:
            continue

        rules_result = get_reward_rules(card_id)
        if rules_result.get("status") == "success":
            rules_by_card[card_id] = rules_result.get("rules") or []
            if rules_result.get("card_name"):
                card["card_name"] = rules_result["card_name"]

    if not deals or not hydrated_cards or not rules_by_card:
        return calculator_result, compare_result

    grounded_category = grounded_product.get("category") if grounded_product else None
    category = compare_result.get("category") or grounded_category or calc_args.get("category")
    recomputed = calculate_effective_prices(deals, hydrated_cards, rules_by_card, category)
    if recomputed.get("status") == "success":
        return recomputed, compare_result

    return calculator_result, compare_result


def _terminal_finalize_kind(messages) -> str | None:
    latest_tools = set(_latest_tool_batch_names(messages))
    user_text = _latest_user_text(messages)

    if "calculate_effective_price_tool" in latest_tools:
        return "effective_price"

    grounding_result = _latest_tool_payload(messages, "entity_grounding_tool")
    if "entity_grounding_tool" in latest_tools and (
        not grounding_result or grounding_result.get("status") != "grounded"
    ):
        return "grounding"

    if "search_deals_tool" in latest_tools:
        return "search_deals"

    if "compare_prices_tool" in latest_tools and _is_compare_only_intent(user_text):
        return "compare_prices"

    if "best_card_tool" in latest_tools and not _latest_tool_payload(messages, "compare_prices_tool"):
        return "best_card"

    if "get_reward_rules_tool" in latest_tools:
        has_compare_context = _latest_tool_payload(messages, "compare_prices_tool") is not None
        asks_for_rules = any(
            token in user_text.lower()
            for token in ["rule", "rules", "reward", "multiplier", "cap", "benefit"]
        )
        if asks_for_rules or not has_compare_context:
            return "reward_rules"

    if "entity_grounding_tool" in latest_tools and not (
        _is_optimization_intent(user_text) or _is_compare_only_intent(user_text)
    ):
        return "grounding"

    return None


def _format_terminal_answer(messages) -> str:
    kind = _terminal_finalize_kind(messages)

    if kind == "effective_price":
        calc_result, compare_result = _authoritative_effective_price_result(messages)
        if not calc_result or calc_result.get("status") != "success":
            return "no reliable deal found"
        return _format_effective_price_answer(calc_result, compare_result)

    if kind == "search_deals":
        return _format_search_deals_answer(_latest_tool_payload(messages, "search_deals_tool") or {})

    if kind == "compare_prices":
        return _format_compare_prices_answer(_latest_tool_payload(messages, "compare_prices_tool") or {})

    if kind == "best_card":
        return _format_best_card_answer(_latest_tool_payload(messages, "best_card_tool") or {})

    if kind == "reward_rules":
        rules = _all_tool_payloads(messages, "get_reward_rules_tool")
        successful_rules = [result for result in rules if result.get("status") == "success"]
        if len(successful_rules) == 1:
            return _format_reward_rules_answer(successful_rules[0])
        if successful_rules:
            return "\n\n".join(_format_reward_rules_answer(result) for result in successful_rules)
        return "no reliable deal found"

    if kind == "grounding":
        return _format_grounding_answer(_latest_tool_payload(messages, "entity_grounding_tool") or {})

    return "no reliable deal found"


def get_llm():
    """Instantiate ChatGroq LLM."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Missing GROQ_API_KEY. Set GROQ_API_KEY in environment or .env file.")

    model_name = os.environ.get("MODEL_NAME", "qwen/qwen3.6-27b")
    return ChatGroq(
        model_name=model_name,
        groq_api_key=api_key,
        temperature=0,
        max_tokens=1500,
    )


def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
    """Conditional edge router: if LLM returned tool calls, route to tools node, else end."""
    messages = state["messages"]
    last_message = messages[-1]

    tool_steps = sum(1 for m in messages if getattr(m, "type", None) == "tool")
    if tool_steps >= MAX_RECURSION_LIMIT:
        logger.warning("Reached maximum tool recursion limit (%d). Terminating loop.", MAX_RECURSION_LIMIT)
        return "__end__"

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return "__end__"


def after_tools(state: AgentState) -> Literal["finalize", "agent"]:
    """Route terminal tool paths to deterministic answer formatting."""
    if _terminal_finalize_kind(state["messages"]):
        return "finalize"
    return "agent"


def call_agent(state: AgentState):
    """LLM Agent node function with automatic 429 RateLimit retry handling."""
    messages = state["messages"]

    if not messages or not isinstance(messages[0], SystemMessage):
        full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
    else:
        full_messages = list(messages)

    llm = get_llm()
    llm_with_tools = llm.bind_tools(all_tools, parallel_tool_calls=False)

    max_retries = 4
    for attempt in range(max_retries):
        try:
            response = llm_with_tools.invoke(full_messages)
            return {"messages": [response]}
        except Exception as e:
            err_str = str(e)
            if ("429" in err_str or "413" in err_str or "rate limit" in err_str.lower() or "tpm" in err_str.lower()) and attempt < max_retries - 1:
                wait_time = 60
                logger.warning("Groq Rate Limit/TPM hit. Retrying in %ds (attempt %d/%d)...", wait_time, attempt + 1, max_retries)
                time.sleep(wait_time)
            elif (
                "tool_use_failed" in err_str
                or "failed to call a function" in err_str.lower()
                or "tool call validation failed" in err_str.lower()
                or "attempted to call tool" in err_str.lower()
                or "<|channel|>" in err_str
            ) and attempt < max_retries - 1:
                retry_messages = [
                    SystemMessage(
                        content=(
                            "Your previous tool-call generation failed validation. "
                            "Call exactly one valid tool now using concise arguments."
                        )
                    ),
                    *full_messages,
                ]
                response = llm_with_tools.invoke(retry_messages)
                return {"messages": [response]}
            else:
                raise e


def finalize_answer(state: AgentState):
    """Create final answers from deterministic tool outputs."""
    return {"messages": [AIMessage(content=_format_terminal_answer(state["messages"]))]}


def build_graph():
    """Build and compile the LangGraph agent graph with MemorySaver checkpointer."""
    builder = StateGraph(AgentState)

    builder.add_node("agent", call_agent)
    builder.add_node("tools", ToolNode(all_tools))
    builder.add_node("finalize", finalize_answer)

    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", should_continue, ["tools", END])
    builder.add_conditional_edges("tools", after_tools, ["finalize", "agent"])
    builder.add_edge("finalize", END)

    memory = MemorySaver()
    return builder.compile(checkpointer=memory)
