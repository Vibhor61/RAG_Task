"""
LangChain Tool wrappers for the deterministic tool layer.
Enforces strict schema typing and clear tool responsibilities.
"""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from tools.entity_grounding import entity_grounding
from tools.search_deals import search_deals
from tools.compare_prices import compare_prices
from tools.best_card import best_card
from tools.get_reward_rules import get_reward_rules
from tools.reward_math import calculate_effective_prices


@tool
def entity_grounding_tool(query: str) -> dict:
    """
    Grounds a raw user query (e.g., 'iPhone 16', 'noise cancelling headphones') to a database product entity.
    Returns product_id, product name, brand, category, and description.
    Use this when a natural language query needs to be mapped to a specific database product entity.
    """
    try:
        return entity_grounding(query)
    except Exception as e:
        return {"status": "ungrounded", "reason": f"no reliable deal found: {str(e)}"}


@tool
def search_deals_tool(brand: str) -> dict:
    """
    Searches for all active deals matching a brand name (e.g., 'Apple', 'Samsung', 'Nike').
    Use this directly for brand-level deal discovery without requiring prior product grounding.
    """
    try:
        res = search_deals(brand)
        if res.get("count", 0) == 0:
            return {"status": "no_deals_found", "message": f"No deals found for brand '{brand}'."}
        return res
    except Exception as e:
        return {"status": "error", "message": f"Error searching deals for brand '{brand}': {str(e)}"}


@tool
def compare_prices_tool(product_id: str) -> dict:
    """
    Compares all deals for a specific product by product_id (e.g., 'P001') or exact product name.
    Returns competing deals with deal_price, cashback, and source.
    """
    try:
        res = compare_prices(product_id)
        if res.get("status") == "no_deals_found" or len(res.get("deals", [])) == 0:
            return {"status": "no_deals_found", "message": f"No deals are found for product '{product_id}'."}
        return res
    except Exception as e:
        return {"status": "error", "message": f"Error comparing prices for product '{product_id}': {str(e)}"}


@tool
def best_card_tool(amount: float) -> dict:
    """
    Returns candidate credit cards for a purchase amount in INR (e.g., 75000.0).
    amount MUST strictly be a numeric float (e.g. 75000.0 or 79999.0), NOT a string placeholder.
    Call compare_prices_tool first to obtain the deal_price before calling best_card_tool.
    """
    try:
        return best_card(amount)
    except Exception as e:
        return {"status": "error", "message": f"Error selecting candidate cards for amount {amount}: {str(e)}"}


@tool
def get_reward_rules_tool(card: str) -> dict:
    """
    Fetches authoritative reward multipliers and caps for a credit card by card_id (e.g. 'C001') or card name.
    Returns the category multipliers and caps stored in the database.
    """
    try:
        res = get_reward_rules(card)
        if res.get("status") == "card_not_found" or not res.get("rules"):
            return {"status": "card_not_found", "message": f"No reward rules found for card '{card}'."}
        return res
    except Exception as e:
        return {"status": "error", "message": f"Error fetching reward rules for card '{card}': {str(e)}"}


from typing import Any, Union

class CalculateEffectivePriceInput(BaseModel):
    deals: Union[list[dict[str, Any]], str] = Field(description="List or JSON string of deal objects from compare_prices_tool")
    cards: Union[list[dict[str, Any]], str] = Field(description="List or JSON string of card objects from best_card_tool")
    reward_rules: Union[dict[str, Any], list[dict[str, Any]], str] = Field(description="Reward rules mapping or list from get_reward_rules_tool")
    category: str = Field(description="Product category string, e.g. 'electronics'")


@tool(args_schema=CalculateEffectivePriceInput)
def calculate_effective_price_tool(
    deals: Union[list[dict[str, Any]], str],
    cards: Union[list[dict[str, Any]], str],
    reward_rules: Union[dict[str, Any], list[dict[str, Any]], str],
    category: str,
) -> dict:
    """
    Calculates final effective price deterministically:
      effective_price = deal_price - cashback - min(deal_price * multiplier, cap).
    This is the ONLY tool where final effective price and card rewards are computed.
    Pass deals, cards, reward_rules, and category.
    """
    try:
        return calculate_effective_prices(deals, cards, reward_rules, category)
    except Exception as e:
        return {"status": "error", "message": f"Error calculating effective price: {str(e)}"}


all_tools = [
    entity_grounding_tool,
    search_deals_tool,
    compare_prices_tool,
    best_card_tool,
    get_reward_rules_tool,
    calculate_effective_price_tool,
]
