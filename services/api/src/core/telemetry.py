"""OpenTelemetry configuration."""

import structlog
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from src.core.config import settings

logger = structlog.get_logger()


def setup_telemetry(app: FastAPI, engine: AsyncEngine) -> None:
    """Configure OpenTelemetry tracing.

    Call this before the application starts. FastAPI builds its middleware when it
    starts, and instrumentation added after that has no effect.
    """
    if not settings.OTEL_ENABLED:
        logger.info("Telemetry disabled, skipping setup")
        return

    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
        from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
        from opentelemetry.instrumentation.redis import RedisInstrumentor

        resource = Resource.create({
            "service.name": "sentinelforge-api",
            "service.version": settings.VERSION,
            "deployment.environment": "homelab",
        })

        provider = TracerProvider(resource=resource)

        otlp_exporter = OTLPSpanExporter(
            endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT,
            insecure=True,
        )

        provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
        trace.set_tracer_provider(provider)

        FastAPIInstrumentor.instrument_app(app)
        # The engine already exists, so it has to be named here to be traced.
        SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)
        RedisInstrumentor().instrument()

        logger.info("Telemetry initialized", endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT)
    except Exception as e:
        logger.warning("Telemetry setup failed, continuing without it", error=str(e))
