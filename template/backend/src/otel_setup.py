"""OpenTelemetry tracing setup.

HTTP spans, metrics, and OTLP export are handled natively by FastAPI via
`FastAPI(telemetry=...)` with auto-configuration from `OTEL_*` environment
variables. Only SQLAlchemy still needs manual instrumentation.
"""

from collections.abc import MutableMapping
from typing import Any

from opentelemetry import trace
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from sqlalchemy import Engine

from src.config import Settings


def add_otel_context(
    logger: Any, method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """Structlog processor: inject trace_id/span_id from the active OTel span."""
    span = trace.get_current_span()
    if span.is_recording():
        ctx = span.get_span_context()
        event_dict["trace_id"] = format(ctx.trace_id, "032x")
        event_dict["span_id"] = format(ctx.span_id, "016x")
    return event_dict


def setup_otel_if_enabled(settings: Settings, engine: Engine) -> None:
    if settings.OTEL_ENABLED:
        SQLAlchemyInstrumentor().instrument(engine=engine)
