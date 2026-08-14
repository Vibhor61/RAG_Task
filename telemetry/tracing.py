"""
Arize Phoenix & OpenTelemetry Instrumentation.

Configures:
  1. OpenTelemetry TracerProvider exporting OTLP to Phoenix via settings.phoenix_url.
  2. LangChain & LangGraph auto-instrumentation via OpenInference.
  3. Custom OpenTelemetry tracer for tool and database query latency tracking.
"""

import logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from openinference.instrumentation.langchain import LangChainInstrumentor

from config.settings import settings

logger = logging.getLogger(__name__)

_tracer_initialized = False
_span_processor: BatchSpanProcessor | None = None


def setup_phoenix_tracing():
    """Initialize Phoenix OpenTelemetry tracer provider and LangChain instrumentor."""
    global _tracer_initialized, _span_processor
    if _tracer_initialized:
        return

    otlp_endpoint = settings.phoenix_url

    try:
        provider = TracerProvider()
        _span_processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True))
        provider.add_span_processor(_span_processor)
        trace.set_tracer_provider(provider)

        LangChainInstrumentor().instrument(tracer_provider=provider)

        _tracer_initialized = True
        logger.info("Successfully initialized Phoenix OpenTelemetry tracing -> %s (UI: %s)", otlp_endpoint, settings.phoenix_ui_url)

    except Exception as e:
        logger.warning("Could not initialize Phoenix tracing (%s). Continuing without Phoenix exporter.", e)


def flush_phoenix_tracing():
    """Force flush all buffered OpenTelemetry spans to Phoenix before process exit."""
    global _span_processor
    if _span_processor:
        try:
            _span_processor.force_flush()
        except Exception as e:
            logger.warning("Error flushing Phoenix spans: %s", e)


def get_tracer(name: str):
    return trace.get_tracer(name)

