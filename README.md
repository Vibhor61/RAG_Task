# Adaptive Retail RAG :- Deal Assistant Agent

A production-grade, multi-turn AI agent that finds the cheapest way to pay for products, electronics, groceries, and travel packages by combining database price comparisons and credit card reward optimization.

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Orchestration** | LangGraph, FastAPI | StateGraph multi-turn agent with memory checkpointer |
| **Retrieval & DB** | PostgreSQL 17 (`pg_trgm` + FTS) | Authoritative deal storage, keyword FTS & fuzzy matching |
| **Reranking** | PyTorch Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) | Semantic relevance scoring for entity grounding |
| **LLM Provider** | Groq Cloud (`qwen/qwen3.6-27b`) | Structured tool-calling agent with 128k context |
| **Observability** | Arize Phoenix & OpenTelemetry | End-to-end tracing (spans, tool latencies, token usage) |
| **Infrastructure** | Docker Compose | Containerized Postgres, Phoenix OTLP, and API service |

---

## Architecture Overview

```mermaid
flowchart TD
    A["User Query"] --> B["Security Guardrails<br/>(Prompt Injection & Sanitization)"]
    B -->|Safe| C["LangGraph Agent (StateGraph)"]
    B -->|Blocked| B_ERR["400 Blocked Response<br/>(Zero Token Leakage)"]

    M[("MemorySaver Checkpointer<br/>(Multi-Turn Memory)")] <--> C

    subgraph Traced_Tools["Traced Deterministic Tool Layer (tools/)"]
        direction TB
        E1["entity_grounding_tool()<br/>FTS + Trigram + Cross-Encoder"]
        E2["search_deals_tool()<br/>Brand-level Deal Query"]
        E3["compare_prices_tool()<br/>Product Deals & Cashback"]
        E4["best_card_tool()<br/>Top-3 Candidate Card Selector"]
        E5["get_reward_rules_tool()<br/>Category Multipliers & Caps"]
        E6["calculate_effective_price_tool()<br/>Deterministic Python Arithmetic"]
    end

    C --> Traced_Tools
    Traced_Tools --> D["Deterministic Finalizer Node<br/>(Authoritative Verification)"]
    D --> RES["Final Verified Deal Answer"]

    Traced_Tools -.->|OTLP Spans| P["Arize Phoenix UI (:6006)"]
```

---

## FastAPI Endpoints & Streaming (SSE)

The backend provides both standard JSON and real-time Server-Sent Events (SSE) streaming:

* **`POST /chat`**: Standard JSON response returning the finalized answer and executed tool list.
* **`POST /chat/stream`**: Real-time event stream providing immediate visibility into intermediate tool execution events (`tool_start`, `tool_end`), generated tokens (`token`), and the finalized answer (`answer`):

### FastAPI Swagger UI
![FastAPI Swagger UI](images/fastapi.png)

---

## Observability with Arize Phoenix

All LLM calls, tool executions, and database queries are automatically instrumented with OpenTelemetry and exported via OTLP (`grpc://localhost:4317`):

* **Waterfall Trace Inspection**: View the exact breakdown of multi-hop tool execution.
* **Database & Reranking Latency Tracking**: Sub-millisecond timing for Postgres FTS queries and Cross-Encoder tensor predictions.
* **Token Usage & Cost Analysis**: Track prompt and completion token counts per turn.

![Arize Phoenix Observability](images/phoenix.png)

---

## Evaluation Harness Benchmark Results

The evaluation harness (`testing/eval_harness.py`) benchmarks the agent against curated multi-category scenarios covering grounded queries, brand discovery, multi-turn memory follow-ups, and ungrounded product edge cases:

| Metric | Score | Description |
|---|---|---|
| **Entity Retrieval Quality** | **100.0%** | Correct product entity grounding across FTS, trigram fuzzy search, and Cross-Encoder reranking |
| **Answer Accuracy** | **100.0%** | Exact winning deal identification, optimal card selection, and verified arithmetic |
| **Hallucination Rate** | **0.0%** | Zero fabricated prices or ungrounded claims (strict abstention with `"no reliable deal found"`) |

> [!NOTE]
> **Dataset Limitation Disclaimer**:
> The evaluation harness runs on a compact, curated test dataset designed for integration and regression testing. While it validates the end-to-end pipeline, tool routing, and math verification across core scenarios, it is a small dataset and may not represent 100% correctness across all real-world retail edge cases and catalog variations.

---

## Key Design Principles & Guardrails

### 1. Groundedness & Anti-Hallucination
* **3-Stage Hybrid Retrieval Pipeline**:
  1. **Exact & Substring Matching**: Fast path matching on exact product names.
  2. **Full-Text Search (FTS)**: PostgreSQL `ts_rank_cd` scoring on `search_vector`.
  3. **Trigram Similarity (`pg_trgm`)**: Fuzzy fallback for misspelled terms.
  4. **Cross-Encoder Reranking**: Scores candidate pairs `(query, product_description)` using `ms-marco-MiniLM-L-6-v2` with Sigmoid confidence calibration.
* **Deterministic Abstention Guarantee**: If confidence drops below threshold (`0.35`), the agent strictly outputs:
  > `"no reliable deal found"`
* **Zero Math Hallucination**: The LLM is strictly prohibited from doing financial math. All discount, cashback, category multiplier, and cap calculations run deterministically in Python (`tools/reward_math.py`).

### 2. Prompt Injection Defense (`security/guardrails.py`)
* Pre-LLM inspection catches adversarial inputs (`"ignore previous instructions"`, `"system:"`, `"DAN mode"`, role overrides) before they ever reach the model.
* Protects system prompts and API keys with **zero token cost** on malicious queries.

### 3. Unified Database & Tracing Layer (`tools/db.py`)
* Centralized connection pool (`SimpleConnectionPool`) with `@contextmanager get_db_cursor()`.
* Direct module-level OpenTelemetry tracing (`get_tracer(__name__)`) across all database and tool operations.

---

## Note on Model Selection & Prototype Latency

> [!IMPORTANT]
> **Prototype Configuration (Groq Free Tier)**:
> * **Current Model**: `qwen/qwen3.6-27b`
> * **Prototype Latency**: ~20–35s per multi-turn query.
>
> **Why this happens in the prototype**:
> 1. **Reasoning Tokens**: `qwen/qwen3.6-27b` generates internal chain-of-thought tokens on each turn before emitting a tool call.
> 2. **Sequential Multi-Hop Tooling**: The agent makes sequential LLM network round-trips (Grounding $\rightarrow$ Compare Deals $\rightarrow$ Fetch Rules $\rightarrow$ Calculate).
> 3. **Rate Limits**: Groq's free tier limits Qwen to **8,000 Tokens Per Minute (TPM)**, requiring conservative token limits and test cooldown windows.
>
> **Production Recommendation**:
> In production with a paid developer key, using a **direct-execution instruction model** (e.g. `llama-3.3-70b-versatile` or `openai/gpt-oss-20b`) combined with parallel tool dispatch reduces total end-to-end latency to **1–2 seconds**.

---

## Deterministic Reward Calculation Formula

The calculator tool uses strictly authoritative database records:

$$\text{Card Reward} = \min(\text{Deal Price} \times \text{Multiplier}, \text{Cap})$$

$$\text{Effective Price} = \text{Deal Price} - \text{Cashback} - \text{Card Reward}$$

---

## Quickstart

### 1. Launch Services via Docker Compose
```bash
docker compose up -d
```
Starts:
* **PostgreSQL 17** (`localhost:5433`) with auto-seeded products, deals, cards, and reward rules.
* **Arize Phoenix** (`localhost:6006` UI, `localhost:4317` OTLP gRPC collector).
* **FastAPI Backend** (`localhost:8000`).

### 2. Environment Setup
Create a `.env` file in the project root:
```env
POSTGRES_USER=deals_user
POSTGRES_PASSWORD=deals_pass
POSTGRES_DB=deals_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5433

GROQ_API_KEY=your_groq_api_key
MODEL_NAME=qwen/qwen3.6-27b
```

### 3. Run Tests
```bash
# 1. Deterministic Tool Tests (100% DB & Math coverage)
pytest testing/test_tools.py

# 2. Tool Schema & Groq Binding Test
pytest testing/test_groq_schema.py

# 3. End-to-End Query Runner (with Guardrails & 90s Cooldown)
python testing/run_query.py
```

### 4. API Usage

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Chat Query
```bash
curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "What is the cheapest way to buy an iPhone 16?", "thread_id": "session_001"}'
```

#### Streaming Endpoint (Server-Sent Events)
```bash
curl -N -X POST http://localhost:8000/chat/stream \
     -H "Content-Type: application/json" \
     -d '{"message": "Find the best deal for AirPods Pro 2", "thread_id": "session_002"}'
```
