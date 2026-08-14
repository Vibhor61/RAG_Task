"""
Lean, Non-Redundant Central Contracts for Adaptive Retail RAG Deal Assistant.

Eliminates field duplication across parent wrappers and child list elements.
"""

from enum import Enum
from typing import Annotated, Sequence, Any, Optional
from dataclasses import dataclass
from pydantic import BaseModel, Field
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


# ============================================================
# 1. ENTITY GROUNDING CONTRACTS
# ============================================================


class GroundingStatus(str, Enum):
    GROUNDED = "grounded"
    UNGROUNDED = "ungrounded"


@dataclass
class CandidateProduct:
    product_id: str
    product: str
    brand: str
    category: str
    description: Optional[str] = None
    retrieval_score: float = 0.0


@dataclass
class GroundedProduct:
    product_id: str
    product: str
    brand: str
    category: str
    description: Optional[str] = None
    retrieval_score: float = 0.0
    confidence_score: float = 0.0


# ============================================================
# 2. LEAN DEAL & PRICE COMPARISON CONTRACTS
# ============================================================


class DealSource(str, Enum):
    OFFER = "offer"
    COUPON = "coupon"
    CASHBACK = "cashback"


class DealRecord(TypedDict):
    """Lean deal item (product details live in parent context)."""
    deal_id: str
    source: str
    base_price: float
    discount: float
    cashback: float
    deal_price: float
    description: str


class ComparePricesResult(TypedDict):
    """Parent result holding product context ONCE + list of lean deals."""
    status: str
    product_id: str
    product: Optional[str]
    brand: Optional[str]
    category: Optional[str]
    count: int
    deals: list[DealRecord]


class SearchDealsResult(TypedDict):
    """Parent result holding brand context ONCE + list of lean deals."""
    status: str
    brand: str
    count: int
    deals: list[DealRecord]


# ============================================================
# 3. LEAN CREDIT CARD & REWARD RULE CONTRACTS
# ============================================================


class CardCategory(str, Enum):
    ELECTRONICS = "electronics"
    FASHION = "fashion"
    GROCERIES = "groceries"
    TRAVEL = "travel"


class CandidateCard(TypedDict):
    """Lean candidate card entry."""
    card_id: str
    card_name: str


class BestCardResult(TypedDict):
    """Result from best_card(amount) candidate card selection."""
    status: str
    amount: float
    candidate_cards: list[CandidateCard]
    note: str


class CategoryRule(TypedDict):
    category: str
    multiplier: float
    multiplier_pct: str
    cap: float


class RewardRulesResult(TypedDict):
    status: str
    card_id: Optional[str]
    card_name: Optional[str]
    rules: list[CategoryRule]


# ============================================================
# 4. DETERMINISTIC REWARD MATH CONTRACT
# ============================================================


class EffectivePriceResult(TypedDict):
    deal_price: float
    cashback: float
    card_reward: float
    effective_price: float


# ============================================================
# 5. AGENT STATE CONTRACT (LANGGRAPH MEMORY)
# ============================================================


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    grounded_product: Optional[dict[str, Any]]
    user_budget: Optional[float]
    preferred_card: Optional[str]


# ============================================================
# 6. FASTAPI REQUEST / RESPONSE CONTRACTS
# ============================================================


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        description="User query message text",
        json_schema_extra={"examples": ["What is the cheapest way to buy an iPhone 16?"]},
    )
    thread_id: str = Field(
        default="default_session",
        description="Session / thread ID for multi-turn memory",
        json_schema_extra={"examples": ["user_session_123"]},
    )


class ChatResponse(BaseModel):
    thread_id: str
    response: str
    tool_calls: list[dict] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    service: str
    phoenix_tracing: str
    max_tool_recursion_limit: int
