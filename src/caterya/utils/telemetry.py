"""OpenTelemetry integration for CATERYA."""
from __future__ import annotations
from typing import Any


def get_tracer(name: str) -> Any:
    """Get an OpenTelemetry tracer, with graceful fallback if not installed."""
    try:
        from opentelemetry import trace
        return trace.get_tracer(name)
    except ImportError:
        return _NoopTracer()


class _NoopTracer:
    """Noop tracer for when OpenTelemetry is not installed."""
    def start_as_current_span(self, name: str, **kwargs: Any) -> Any:
        from contextlib import contextmanager

        @contextmanager
        def _noop():  # type: ignore
            yield None

        return _noop()
