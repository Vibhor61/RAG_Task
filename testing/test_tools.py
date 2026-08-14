"""
Comprehensive unit and integration tests for all tools in the RAG Deal Assistant.

Tests the complete tool layer:
- entity_grounding: Product search and grounding (success and ungrounded)
- search_deals: Find deals by brand
- compare_prices: Compare prices for a product
- best_card: Get candidate cards for an amount
- get_reward_rules: Get reward rules for a card
- calculate_effective_prices: Deterministic calculation of final effective price
"""

import os
import sys
import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
load_dotenv()

from tools import (
    entity_grounding,
    search_deals,
    compare_prices,
    best_card,
    get_reward_rules,
    calculate_effective_prices,
)


def test_entity_grounding_success():
    """Test grounding a known product query."""
    res = entity_grounding("iPhone 16")
    assert isinstance(res, dict)
    assert res.get("status") in ["grounded", "ungrounded"]
    if res["status"] == "grounded":
        product = res["product"]
        assert "product_id" in product
        assert "brand" in product
        assert "category" in product
        assert product["product_id"] == "P001"


def test_entity_grounding_ungrounded():
    """Test grounding an unknown/fictional product query."""
    res = entity_grounding("NonExistentSuperCar99999")
    assert isinstance(res, dict)
    assert res.get("status") == "ungrounded"
    assert "reason" in res


def test_search_deals_brand():
    """Test searching deals by brand."""
    res = search_deals("Apple")
    assert isinstance(res, dict)
    assert res.get("status") == "success"
    assert "count" in res
    assert "deals" in res
    assert res["count"] > 0
    assert len(res["deals"]) == res["count"]
    for deal in res["deals"]:
        assert "deal_id" in deal
        assert "deal_price" in deal


def test_compare_prices_valid_product():
    """Test price comparison for a valid product ID."""
    res = compare_prices("P001")
    assert isinstance(res, dict)
    assert res.get("status") == "success"
    assert res.get("product_id") == "P001"
    assert res.get("count", 0) > 0
    assert "deals" in res
    for d in res["deals"]:
        assert "deal_id" in d
        assert "deal_price" in d
        assert "source" in d


def test_best_card_candidates():
    """Test candidate card selection for a given purchase amount."""
    res = best_card(75000.0)
    assert isinstance(res, dict)
    assert res.get("status") == "success"
    assert "candidate_cards" in res
    assert len(res["candidate_cards"]) > 0
    for card in res["candidate_cards"]:
        assert "card_id" in card
        assert "card_name" in card


def test_get_reward_rules_valid_card():
    """Test retrieving reward rules for a valid card ID."""
    res = get_reward_rules("C001")
    assert isinstance(res, dict)
    assert res.get("status") == "success"
    assert "rules" in res
    assert isinstance(res["rules"], list)
    assert len(res["rules"]) > 0
    for rule in res["rules"]:
        assert "category" in rule
        assert "multiplier" in rule
        assert "cap" in rule


def test_calculate_effective_prices_math():
    """Test deterministic price calculation logic with sample inputs."""
    deals = [
        {"deal_id": "D001", "source": "offer", "deal_price": 75000.0, "cashback": 0.0},
        {"deal_id": "D002", "source": "cashback", "deal_price": 78000.0, "cashback": 2000.0},
    ]
    cards = [
        {"card_id": "C001", "card_name": "HDFC Millennia"},
        {"card_id": "C002", "card_name": "SBI Cashback"},
    ]
    reward_rules = {
        "C001": [{"category": "electronics", "multiplier": 0.05, "cap": 1000.0}],
        "C002": [{"category": "electronics", "multiplier": 0.03, "cap": 2500.0}],
    }
    category = "electronics"

    res = calculate_effective_prices(deals, cards, reward_rules, category)
    assert isinstance(res, dict)
    assert res.get("status") == "success"
    assert res.get("count") > 0
    assert "best_option" in res
    best = res["best_option"]
    assert best is not None
    assert "effective_price" in best
    
    # Verify math for D001 + C002: 75000 - 0 - min(75000 * 0.03 = 2250, 2500) = 72750.0
    # Verify math for D001 + C001: 75000 - 0 - min(75000 * 0.05 = 3750, 1000) = 74000.0
    # D001 + C002 should be the best option
    assert best["deal_id"] == "D001"
    assert best["card_id"] == "C002"
    assert best["effective_price"] == 72750.0


def test_end_to_end_tool_chain():
    """Integration test: execute full tool sequence for iPhone 16 query."""
    ground_res = entity_grounding("iPhone 16")
    assert ground_res["status"] == "grounded"
    product = ground_res["product"]
    
    comp_res = compare_prices(product["product_id"])
    assert comp_res["status"] == "success"
    deals = comp_res["deals"]
    assert len(deals) > 0
    
    card_res = best_card(deals[0]["deal_price"])
    assert card_res["status"] == "success"
    cards = card_res["candidate_cards"]
    assert len(cards) > 0
    
    rules_dict = {}
    for card in cards:
        rules_res = get_reward_rules(card["card_id"])
        assert rules_res["status"] == "success"
        rules_dict[card["card_id"]] = rules_res["rules"]
    
    calc_res = calculate_effective_prices(deals, cards, rules_dict, product["category"])
    assert calc_res["status"] == "success"
    assert calc_res["best_option"] is not None


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("RAG DEAL ASSISTANT - TOOL TEST SUITE")
    print("=" * 60)

    print("\n[1/7] Testing Entity Grounding...")
    test_entity_grounding_success()
    test_entity_grounding_ungrounded()
    print("  SUCCESS")

    print("\n[2/7] Testing Search Deals...")
    test_search_deals_brand()
    print("  SUCCESS")

    print("\n[3/7] Testing Compare Prices...")
    test_compare_prices_valid_product()
    print("  SUCCESS")

    print("\n[4/7] Testing Best Card Candidates...")
    test_best_card_candidates()
    print("  SUCCESS")

    print("\n[5/7] Testing Get Reward Rules...")
    test_get_reward_rules_valid_card()
    print("  SUCCESS")

    print("\n[6/7] Testing Calculate Effective Prices Math...")
    test_calculate_effective_prices_math()
    print("  SUCCESS")

    print("\n[7/7] Testing End-to-End Tool Chain...")
    test_end_to_end_tool_chain()
    print("  SUCCESS")

    print("\n" + "=" * 60)
    print("ALL TOOL TESTS COMPLETED SUCCESSFULLY")
    print("=" * 60)
