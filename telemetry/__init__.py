"""
Telemetry and tracing package for Phoenix OpenTelemetry instrumentation.
"""

from telemetry.tracing import setup_phoenix_tracing, get_tracer

__all__ = [
    "setup_phoenix_tracing",
    "get_tracer",
]
