"""
Test script to explicitly verify Groq tool call schema compatibility for all tools.
"""

import os
import sys
import json

# Ensure root directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from agent.tools_wrapper import all_tools, calculate_effective_price_tool
from config.settings import settings


def test_groq_tool_schemas():
    print("\n" + "=" * 60)
    print("TESTING GROQ TOOL SCHEMA VALIDATION & COMPATIBILITY")
    print("=" * 60)

    model_name = os.getenv("MODEL_NAME", "qwen/qwen3.6-27b")
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name=model_name,
        temperature=0.0,
        max_tokens=4096,
    )

    
    bound_llm = llm.bind_tools(all_tools, parallel_tool_calls=False)
    print(f"\nSuccessfully bound {len(all_tools)} tools to Groq ({model_name}).")
    
    # Test 1: Verify direct invocation asking for calculate_effective_price_tool
    sample_deals = [
        {"deal_id": "D003", "source": "offer", "deal_price": 74999.0, "cashback": 0.0},
        {"deal_id": "D001", "source": "coupon", "deal_price": 77999.0, "cashback": 0.0}
    ]
    sample_cards = [
        {"card_id": "C002", "card_name": "SBI Cashback"}
    ]
    sample_rules = {
        "C002": [{"category": "electronics", "multiplier": 0.03, "cap": 2500.0}]
    }

    messages = [
        SystemMessage(content="You are a deal calculation assistant. Call calculate_effective_price_tool with JSON string parameters."),
        HumanMessage(content=f"""Calculate effective price using these inputs:
deals: {json.dumps(sample_deals)}
cards: {json.dumps(sample_cards)}
reward_rules: {json.dumps(sample_rules)}
category: electronics
""")
    ]

    print("\n[1/2] Invoking Groq LLM to generate calculate_effective_price_tool call...")
    response = bound_llm.invoke(messages)
    
    assert response.tool_calls, "Expected Groq to output a tool call!"
    tool_call = response.tool_calls[0]
    print(f"  Groq Tool Call Generated Successfully:")
    print(f"  - Tool Name: {tool_call['name']}")
    print(f"  - Tool Arguments: {tool_call['args']}")

    # Test 2: Execute the tool call locally
    print("\n[2/2] Executing calculate_effective_price_tool locally with Groq's arguments...")
    tool_result = calculate_effective_price_tool.invoke(tool_call['args'])
    print(f"  Tool Output Result: {tool_result}")
    assert tool_result.get("status") == "success", "Expected tool execution to return status=success!"
    assert "best_option" in tool_result, "Expected tool output to contain best_option!"
    print(f"  Best Option Effective Price: INR {tool_result['best_option']['effective_price']}")


    print("\n" + "=" * 60)
    print("GROQ SCHEMA VALIDATION PASSED 100% CLEANLY!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    test_groq_tool_schemas()
