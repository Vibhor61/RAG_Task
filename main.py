"""
FastAPI application for Deal Assistant with Arize Phoenix Tracing, Security Guardrails, and Streaming Response.

Exposes endpoints:
  - GET /health
  - POST /chat (Standard JSON response)
  - POST /chat/stream (Streaming response for LLM tokens and tool execution events)
"""

import json
import logging
from typing import AsyncGenerator
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

from config.settings import settings
from telemetry.tracing import setup_phoenix_tracing, get_tracer

# Initialize OpenTelemetry + Arize Phoenix instrumentation BEFORE importing
# agent/tool modules, so their get_tracer() calls bind to the real TracerProvider.
setup_phoenix_tracing()

from agent.builder import build_graph, MAX_RECURSION_LIMIT
from contracts import ChatRequest, ChatResponse, HealthResponse
from security.guardrails import sanitize_input
from tools.entity_grounding import warmup_entity_grounding

from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

tracer = get_tracer("api.main")

_fallback_graph = None


def get_agent_graph():
    """Retrieve the LangGraph instance created during application startup."""
    if hasattr(app.state, "graph") and app.state.graph is not None:
        return app.state.graph
    global _fallback_graph
    if _fallback_graph is None:
        logger.info("Initializing fallback LangGraph singleton instance...")
        _fallback_graph = build_graph()
    return _fallback_graph


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """FastAPI Lifespan: initialize entity grounding components & LangGraph agent ONCE at application startup."""
    logger.info("FastAPI Startup: Warming up entity grounding model and DB connections...")
    warmup_entity_grounding()
    logger.info("FastAPI Startup: Initializing LangGraph agent graph...")
    app_instance.state.graph = build_graph()
    logger.info("FastAPI Startup: LangGraph agent graph successfully initialized and stored in app.state.graph.")
    yield
    logger.info("FastAPI Shutdown: Cleaning up application state.")


app = FastAPI(
    title="Deal Assistant API",
    description=f"Multi-turn RAG & Deal Optimization Planner Agent API with Phoenix Telemetry ({settings.phoenix_ui_url}), Security Guardrails, and Streaming Responses",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="healthy",
        service="Deal Assistant API",
        phoenix_tracing=f"enabled ({settings.phoenix_ui_url})",
        max_tool_recursion_limit=MAX_RECURSION_LIMIT,
    )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    with tracer.start_as_current_span("api.chat") as span:
        span.set_attribute("session.thread_id", request.thread_id)
        span.set_attribute("user.message", request.message)

        # ── 1. Security Check: Prompt Injection Defense ─────────────
        sec_check = sanitize_input(request.message)
        if not sec_check.is_safe:
            span.set_attribute("security.blocked", True)
            span.set_attribute("security.reason", sec_check.reason)
            return ChatResponse(
                thread_id=request.thread_id,
                response="Request blocked by security guardrails: prompt injection pattern detected.",
                tool_calls=[],
            )

        sanitized_message = sec_check.sanitized_input

        try:
            graph = get_agent_graph()
            config = {"configurable": {"thread_id": request.thread_id}}
            input_state = {"messages": [HumanMessage(content=sanitized_message)]}

            events = list(graph.stream(input_state, config, stream_mode="values"))
            if not events:
                raise HTTPException(status_code=500, detail="Agent produced no response events")

            last_message = events[-1]["messages"][-1]
            response_text = getattr(last_message, "content", "")

            executed_tools = []
            for evt in events:
                msg = evt["messages"][-1]
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    for tc in msg.tool_calls:
                        executed_tools.append({"name": tc["name"], "args": tc["args"]})

            span.set_attribute("response.length", len(response_text))
            span.set_attribute("response.tool_call_count", len(executed_tools))

            return ChatResponse(
                thread_id=request.thread_id,
                response=response_text,
                tool_calls=executed_tools,
            )

        except Exception as e:
            span.record_exception(e)
            logger.error("Chat endpoint error: %s", e)
            raise HTTPException(status_code=500, detail=str(e))


# ── Streaming Endpoint ───────────────────────────────────────


async def sse_event_generator(request: ChatRequest) -> AsyncGenerator[str, None]:
    sec_check = sanitize_input(request.message)
    if not sec_check.is_safe:
        err_payload = json.dumps({
            "type": "error",
            "content": "Request blocked by security guardrails: prompt injection pattern detected.",
        })
        yield f"data: {err_payload}\n\n"
        return

    graph = get_agent_graph()
    config = {"configurable": {"thread_id": request.thread_id}}
    input_state = {"messages": [HumanMessage(content=sec_check.sanitized_input)]}

    try:
        final_answer = ""
        async for event in graph.astream_events(input_state, config, version="v2"):
            kind = event["event"]

            # Stream real-time generated tokens
            if kind == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                content = getattr(chunk, "content", "")
                if content:
                    payload = json.dumps({"type": "token", "content": content})
                    yield f"data: {payload}\n\n"

            # Stream tool call execution start event
            elif kind == "on_tool_start":
                payload = json.dumps({
                    "type": "tool_start",
                    "name": event["name"],
                    "inputs": event["data"].get("input"),
                })
                yield f"data: {payload}\n\n"

            # Stream tool call execution completion event
            elif kind == "on_tool_end":
                payload = json.dumps({
                    "type": "tool_end",
                    "name": event["name"],
                    "output": str(event["data"].get("output")),
                })
                yield f"data: {payload}\n\n"

            # Capture output from finalize node or graph termination
            elif kind == "on_chain_end":
                output = event["data"].get("output")
                if isinstance(output, dict) and "messages" in output and output["messages"]:
                    last_msg = output["messages"][-1]
                    content = getattr(last_msg, "content", "")
                    if content and (event.get("name") in ("finalize", "agent") or not final_answer):
                        final_answer = content

        # If a final answer was generated by the graph, yield it to the stream
        if final_answer:
            yield f"data: {json.dumps({'type': 'answer', 'content': final_answer})}\n\n"

        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    except Exception as e:
        logger.error("Streaming error: %s", e)
        err_payload = json.dumps({"type": "error", "content": str(e)})
        yield f"data: {err_payload}\n\n"


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    return StreamingResponse(
        sse_event_generator(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

