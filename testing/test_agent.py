"""
Agent Query Test Suite.

Tests the agent on 5 key scenarios covering:
1. Basic grounded product deal query
2. Category-specific product query
3. Multi-turn conversation memory follow-up
4. Ungrounded product fallback (abstention guarantee)
5. High-value electronics deal query
"""

import os
import sys
import json
import pytest
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
load_dotenv()

from agent.builder import (
    _authoritative_effective_price_result,
    _format_effective_price_answer,
    build_graph,
)


@pytest.fixture(autouse=True)
def cooldown_after_test():
    """Wait 90 seconds after each test to allow Groq rolling TPM limit to fully reset."""
    yield
    print("\n[Cooldown] Sleeping 90s for Groq TPM limit reset...")
    time.sleep(90)


def _run_single_query(graph, query: str, thread_id: str):
    """Internal helper to execute a query against the graph and return messages and tool calls."""
    config = {"configurable": {"thread_id": thread_id}}
    events = list(
        graph.stream(
            {"messages": [HumanMessage(content=query)]},
            config,
            stream_mode="values",
        )
    )
    last_message = events[-1]["messages"][-1]
    
    tool_calls_made = []
    for event in events:
        for m in event.get("messages", []):
            if hasattr(m, "tool_calls") and m.tool_calls:
                for tc in m.tool_calls:
                    tool_calls_made.append(tc["name"])

    return {
        "final_message": getattr(last_message, "content", ""),
        "tool_calls": tool_calls_made,
    }


def test_deterministic_finalizer_recomputes_from_authoritative_tool_outputs():
    """Final answer should not trust malformed LLM-repacked calculator inputs."""
    compare_result = {
        "status": "success",
        "product_id": "P001",
        "product": "iPhone 16",
        "brand": "Apple",
        "category": "electronics",
        "count": 3,
        "deals": [
            {"deal_id": "D003", "source": "offer", "deal_price": 74999.0, "cashback": 0.0},
            {"deal_id": "D001", "source": "coupon", "deal_price": 77999.0, "cashback": 0.0},
            {"deal_id": "D002", "source": "cashback", "deal_price": 79999.0, "cashback": 3000.0},
        ],
    }
    best_card_result = {
        "status": "success",
        "amount": 74999.0,
        "candidate_cards": [
            {"card_id": "C001", "card_name": "HDFC Millennia"},
            {"card_id": "C002", "card_name": "SBI Cashback"},
        ],
    }
    malformed_calculator_result = {
        "status": "success",
        "best_option": {
            "deal_id": "D002",
            "source": "cashback",
            "deal_price": 74999.0,
            "cashback": 1500.0,
            "card_id": "C001",
            "card_name": "SBI Cashback",
            "category": "electronics",
            "multiplier_pct": 5.0,
            "cap": 5000.0,
            "card_reward": 3749.95,
            "effective_price": 69749.05,
        },
        "evaluations": [],
    }

    messages = [
        ToolMessage(
            content=json.dumps(compare_result),
            name="compare_prices_tool",
            tool_call_id="compare",
        ),
        ToolMessage(
            content=json.dumps(best_card_result),
            name="best_card_tool",
            tool_call_id="best_card",
        ),
        ToolMessage(
            content=json.dumps({
                "status": "success",
                "card_id": "C001",
                "card_name": "HDFC Millennia",
                "rules": [{"category": "electronics", "multiplier": 0.05, "cap": 1000.0}],
            }),
            name="get_reward_rules_tool",
            tool_call_id="rules_c001",
        ),
        ToolMessage(
            content=json.dumps({
                "status": "success",
                "card_id": "C002",
                "card_name": "SBI Cashback",
                "rules": [{"category": "electronics", "multiplier": 0.03, "cap": 2500.0}],
            }),
            name="get_reward_rules_tool",
            tool_call_id="rules_c002",
        ),
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "calculate_effective_price_tool",
                    "args": {
                        "deals": json.dumps([
                            {"deal_id": "D001", "deal_price": 74999.0, "cashback": 1000.0},
                            {"deal_id": "D002", "deal_price": 74999.0, "cashback": 1500.0},
                        ]),
                        "cards": json.dumps([
                            {"card_id": "C001", "card_name": "SBI Cashback"},
                            {"card_id": "C002", "card_name": "HDFC Diners"},
                        ]),
                        "reward_rules": json.dumps([
                            {"category": "electronics", "multiplier": 0.05, "cap": 5000.0},
                            {"category": "electronics", "multiplier": 0.03, "cap": 3000.0},
                        ]),
                        "category": "electronics",
                    },
                    "id": "calc",
                }
            ],
        ),
        ToolMessage(
            content=json.dumps(malformed_calculator_result),
            name="calculate_effective_price_tool",
            tool_call_id="calc",
        ),
    ]

    calc_result, authoritative_compare = _authoritative_effective_price_result(messages)
    best = calc_result["best_option"]

    assert authoritative_compare == compare_result
    assert best["deal_id"] == "D003"
    assert best["card_id"] == "C002"
    assert best["card_name"] == "SBI Cashback"
    assert best["effective_price"] == 72749.03

    answer = _format_effective_price_answer(calc_result, authoritative_compare)
    assert "SBI Cashback (C002)" in answer
    assert "INR 72,749.03" in answer
    assert "INR 69,749.05" not in answer


def test_agent_basic_product_query():
    """Test basic grounded product query: 'What is the cheapest way to buy an iPhone 16?'"""
    if not os.environ.get("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY not set")
    graph = build_graph()
    res = _run_single_query(graph, "What is the cheapest way to buy an iPhone 16?", "test_001")
    assert res["final_message"] != ""
    assert len(res["tool_calls"]) > 0
    assert "entity_grounding_tool" in res["tool_calls"] or "compare_prices_tool" in res["tool_calls"]


def test_agent_category_product_query():
    """Test product in a different category: 'Find the best deal for AirPods Pro 2'"""
    if not os.environ.get("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY not set")
    graph = build_graph()
    res = _run_single_query(graph, "Find the best deal for AirPods Pro 2", "test_002")
    assert res["final_message"] != ""
    assert len(res["tool_calls"]) > 0


def test_agent_conversation_memory_followup():
    """Test follow-up query using thread_id memory: 'What if I use my HDFC Millennia card instead?'"""
    if not os.environ.get("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY not set")
    graph = build_graph()
    # First turn to set context
    _run_single_query(graph, "What is the cheapest way to buy an iPhone 16?", "test_memory_thread")
    # Wait 90s cooldown before turn 2 to respect Groq free tier TPM
    print("\n[Cooldown] Sleeping 90s between multi-turn queries for Groq TPM limit reset...")
    time.sleep(90)
    # Second turn with follow-up
    res = _run_single_query(graph, "What if I use my HDFC Millennia card instead?", "test_memory_thread")
    assert res["final_message"] != ""


def test_agent_ungrounded_abstention():
    """Test ungrounded query: should abstain with appropriate message."""
    if not os.environ.get("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY not set")
    graph = build_graph()
    res = _run_single_query(graph, "Best deal on Quantum Hyper Speed Car 9000", "test_003")
    assert res["final_message"] != ""
    answer_lower = res["final_message"].lower()
    assert "no reliable deal" in answer_lower or "unable" in answer_lower or "not found" in answer_lower or "could not" in answer_lower


def test_agent_high_value_electronics_query():
    """Test high-value electronics query: 'Cheapest offer for MacBook Air M3'"""
    if not os.environ.get("GROQ_API_KEY"):
        pytest.skip("GROQ_API_KEY not set")
    graph = build_graph()
    res = _run_single_query(graph, "Cheapest offer for MacBook Air M3", "test_004")
    assert res["final_message"] != ""
    assert len(res["tool_calls"]) > 0


def main():
    print("\n" + "=" * 70)
    print("RAG DEAL ASSISTANT - AGENT QUERY TEST SUITE".center(70))
    print("=" * 70)

    if not os.environ.get("GROQ_API_KEY"):
        print("Skipping agent runtime tests: GROQ_API_KEY environment variable is not set.")
        return

    print("\nInitializing agent graph...")
    graph = build_graph()
    print("Agent initialized successfully.")

    test_cases = [
        {
            "query": "What is the cheapest way to buy an iPhone 16?",
            "thread_id": "cli_test_001",
            "description": "Basic grounded product query"
        },
        {
            "query": "Find the best deal for AirPods Pro 2",
            "thread_id": "cli_test_002",
            "description": "Different product category query"
        },
        {
            "query": "What if I use my HDFC Millennia card instead?",
            "thread_id": "cli_test_001",
            "description": "Follow-up query using conversation memory"
        },
        {
            "query": "Best deal on Quantum Hyper Speed Car 9000",
            "thread_id": "cli_test_003",
            "description": "Ungrounded product - should abstain"
        },
        {
            "query": "Cheapest offer for MacBook Air M3",
            "thread_id": "cli_test_004",
            "description": "High-value electronics query"
        }
    ]

    for i, tc in enumerate(test_cases, 1):
        print(f"\n[{i}/5] {tc['description']}")
        print(f"Query: {tc['query']}")
        res = _run_single_query(graph, tc["query"], tc["thread_id"])
        print(f"Tools Used: {', '.join(set(res['tool_calls'])) if res['tool_calls'] else 'None'}")
        print(f"Agent Response:\n{res['final_message']}\n")
        if i < len(test_cases):
            print("Waiting 90s cooldown before next test...")
            time.sleep(90)

    print("=" * 70)
    print("ALL AGENT TESTS COMPLETED".center(70))
    print("=" * 70)


if __name__ == "__main__":
    main()
